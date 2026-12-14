"""
Turn the preliminary labels in backends.csv into final labels (SkyWalker's Algorithm 1,
lightweight version).

For every host:
  1. DNS: follow the CNAME chain and resolve the IPv4 addresses
  2. ASN and network owner of the first IP (Team Cymru IP-to-ASN service, over DNS)
  3. network type: cloud / cdn / colo / other (CNAME chain + ASN lists in config.py)

The paper uses the WHOIS owner only to catch third-party domains that are not in the SDK list.
WHOIS often hides the owner or gives a legal name that differs from the brand, so we set
these owners by hand in config.DOMAIN_OWNERS instead (at least for every PHP-exposing host).

Only DNS lookups are made; the backends themselves are not contacted.

Run:  python label_backends.py      (after extract_backends.py)
"""

import csv
import functools
import time
from collections import Counter

import dns.exception
import dns.resolver

import config
from extract_backends import developer_tokens, match_suffix

resolver = dns.resolver.Resolver()
resolver.lifetime = 5


# ---------------------------------------------------------------- lookups

def query(name, rtype):
    """Records of one type as text, or [] if the name doesn't exist or the lookup keeps failing."""
    for _ in range(3):   # Team Cymru answers can take several seconds: retry timeouts
        try:
            return [r.to_text() for r in resolver.resolve(name, rtype)]
        except dns.exception.Timeout:
            continue
        except dns.exception.DNSException:   # no such name / no record of this type
            return []
    print(f"  timeout: {name} {rtype}")
    return []


def resolve(host):
    """Return (CNAME chain, IPv4 addresses)."""
    chain, name = [], host
    for _ in range(10):   # guard against CNAME loops
        cname = query(name, "CNAME")
        if not cname:
            break
        name = cname[0].rstrip(".")
        chain.append(name)
    return chain, query(host, "A")


def cymru(name):
    """Fields of a Team Cymru TXT answer, e.g. '15169 | 8.8.8.0/24 | US | arin | 2000-03-30'."""
    txt = query(name, "TXT")
    return [field.strip() for field in txt[0].strip('"').split("|")] if txt else []


@functools.cache
def asn_of(ip):
    """Return (asn, as_name) of an IPv4 address."""
    fields = cymru(".".join(reversed(ip.split("."))) + ".origin.asn.cymru.com")
    if not fields:
        return "", ""
    asn = fields[0].split()[0]   # an IP announced by several ASes lists them all; take the first
    return asn, as_name(asn)


@functools.cache
def as_name(asn):
    fields = cymru(f"AS{asn}.asn.cymru.com")
    return fields[-1] if fields else ""


def network_type(chain, asn):
    """cloud / cdn / colo / other, or '' if the host doesn't resolve."""
    if any(match_suffix(config.CLOUD_SUFFIXES, name) for name in chain):
        return "cloud"   # e.g. api.game.com -> xyz.cloudfront.net
    if not asn:
        return ""
    for kind, table in (("cloud", config.CLOUD_ASNS), ("cdn", config.CDN_ASNS),
                        ("colo", config.COLO_ASNS)):
        if int(asn) in table:
            return kind
    return "other"


# ---------------------------------------------------------------- Algorithm 1

def final_label(prelim, owner, network, as_name, tokens):
    """Algorithm 1 of the paper, in the same order."""
    # 1. host of a known SDK -> third-party
    if prelim == "third-party":
        return "third-party"
    # 2. owned by someone other than the developer or a cloud provider -> third-party
    #    (the paper uses WHOIS here; we use owners checked by hand in DOMAIN_OWNERS)
    if owner == "third-party":
        return "third-party"
    # 3. IP at a cloud / hosting provider -> hybrid (CDNs count too, as in the paper's
    #    Akamai case study). Like the paper, this needs no proof that the developer owns it.
    if network in ("cloud", "cdn"):
        return "hybrid"
    # 4. IP at a colocation provider -> first-party
    if network == "colo":
        return "first-party"
    # 4b. our addition: the network itself belongs to the developer (owner() in the paper
    #     also reads ASN records) -> first-party
    if any(token in as_name.lower() for token in tokens):
        return "first-party"
    # 5. anything else, including hosts that don't resolve -> unknown
    return "unknown"


# ---------------------------------------------------------------- main

def main():
    with open(config.OUTPUT_CSV, newline="") as f:
        rows = list(csv.DictReader(f))

    hosts = sorted({row["host"] for row in rows})
    print(f"resolving {len(hosts)} hosts ...")
    lookups = {}
    for i, host in enumerate(hosts, 1):
        chain, ips = resolve(host)
        asn, name = asn_of(ips[0]) if ips else ("", "")
        lookups[host] = {
            "resolves": "yes" if ips else "no",
            "cname_chain": ";".join(chain),
            "ips": ";".join(ips),
            "asn": asn,
            "as_name": name,
            "network": network_type(chain, asn),
        }
        time.sleep(config.DNS_DELAY)
        if i % 100 == 0:
            print(f"  {i}/{len(hosts)}")

    for row in rows:
        row.update(lookups[row["host"]])
        owner = config.DOMAIN_OWNERS.get(row["domain"], "")
        row["final_label"] = final_label(row["label"], owner, row["network"], row["as_name"],
                                         developer_tokens(row["package"]))

    with open(config.LABELED_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n{len(rows)} rows -> {config.LABELED_CSV}")
    for name, n in Counter(row["final_label"] for row in rows).most_common():
        print(f"  {name:12s} {n}")

    # Hosts that resolve but land on a network missing from the lists end up "unknown".
    # Sort these ASes into CLOUD_ASNS / CDN_ASNS / COLO_ASNS in config.py and run again.
    missing = Counter((row["asn"], row["as_name"]) for row in rows
                      if row["final_label"] == "unknown" and row["network"] == "other")
    if missing:
        print("\nASes not in config.py (sort into CLOUD_ASNS / CDN_ASNS / COLO_ASNS):")
        for (asn, name), n in missing.most_common():
            print(f"  AS{asn:8s} {n:4d}  {name}")


if __name__ == "__main__":
    main()
