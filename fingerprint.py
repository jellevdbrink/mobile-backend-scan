"""
Snapshot fingerprint of the backends in labeled_backends.csv (phase 3 of SkyWalker, much lighter).

For every host, one ordinary HTTPS GET request for "/":
  * no redirects are followed and the response body is not downloaded (only the headers)
  * identifiable User-Agent with contact / opt-out info (config.USER_AGENT)
  * throttled: config.REQUEST_DELAY seconds between hosts
It records the Server and X-Powered-By headers and the PHP version in them, if any.
No exploit payloads, no PHP2Shell probes, no other paths, no data is read.

Banners are unreliable, so:
  * only a value containing "PHP/" counts as a PHP version; hidden -> php_version stays empty
  * a distro suffix (e.g. "8.2.20-1+deb12u1") is kept separately in php_suffix, because
    distros backport fixes without changing the upstream version number

Run:  python fingerprint.py      (after label_backends.py)
Writes snapshots/fingerprints_<date>.csv; join it with labeled_backends.csv on "host".
"""

import csv
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
import urllib3

import config

# Certificates are not verified: a broken certificate should not hide the banner.
# Nothing is sent that needs protecting (no cookies, no credentials).
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

PHP_VERSION = re.compile(r"PHP/(\d+\.\d+\.\d+)(\S*)", re.IGNORECASE)


def php_version(*values):
    """Return (version, suffix) from the first header value containing 'PHP/x.y.z', or ('', '')."""
    for value in values:
        match = PHP_VERSION.search(value)
        if match:
            return match.group(1), match.group(2).rstrip(",;")
    return "", ""


def fingerprint(host):
    """One GET request for https://<host>/; return the fields for the CSV."""
    result = {"status": "", "server": "", "x_powered_by": "", "php_version": "",
              "php_suffix": "", "error": ""}
    try:
        response = requests.get(f"https://{host}/", headers={"User-Agent": config.USER_AGENT},
                                timeout=config.REQUEST_TIMEOUT, allow_redirects=False,
                                verify=False, stream=True)   # stream: don't download the body
        response.close()
    except requests.exceptions.SSLError:
        result["error"] = "tls"   # e.g. no HTTPS on port 443 or an old TLS version
        return result
    except requests.exceptions.ConnectionError as e:
        if "NameResolutionError" in repr(e):
            result["error"] = "dns"
        elif "Connection refused" in repr(e):
            result["error"] = "refused"
        else:
            result["error"] = "connection"
        return result
    except requests.exceptions.Timeout:
        result["error"] = "timeout"
        return result
    except requests.exceptions.RequestException as e:
        result["error"] = type(e).__name__
        return result

    result["status"] = str(response.status_code)
    result["server"] = response.headers.get("Server", "")
    result["x_powered_by"] = response.headers.get("X-Powered-By", "")
    result["php_version"], result["php_suffix"] = php_version(result["server"],
                                                              result["x_powered_by"])
    return result


def main():
    if "FILL-IN" in config.USER_AGENT:
        raise SystemExit("Put your contact / opt-out info in config.USER_AGENT first.")

    with open(config.LABELED_CSV, newline="") as f:
        hosts = sorted({row["host"] for row in csv.DictReader(f)})
    hosts = [h for h in hosts
             if not any(h == d or h.endswith("." + d) for d in config.OPT_OUT)]

    now = datetime.now(timezone.utc)
    out = Path(config.SNAPSHOT_DIR) / f"fingerprints_{now:%Y-%m-%d}.csv"
    out.parent.mkdir(exist_ok=True)
    print(f"fingerprinting {len(hosts)} hosts -> {out} "
          f"(about {len(hosts) * config.REQUEST_DELAY / 60:.0f} min)")

    rows = []
    for i, host in enumerate(hosts, 1):
        row = {"snapshot": f"{now:%Y-%m-%d}", "host": host,
               "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        row.update(fingerprint(host))
        rows.append(row)
        if row["php_version"]:
            print(f"  {host}: PHP {row['php_version']}{row['php_suffix']}")
        if i % 50 == 0:
            print(f"  {i}/{len(hosts)}")
        time.sleep(config.REQUEST_DELAY)

    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    answered = sum(1 for r in rows if r["status"] != "")
    with_php = sum(1 for r in rows if r["php_version"])
    print(f"\n{len(rows)} hosts: {answered} answered, {with_php} show a PHP version")


if __name__ == "__main__":
    main()
