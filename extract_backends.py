"""
Extract backend hostnames from Android apps and give them a preliminary ownership label.

Lightweight version of SkyWalker's phase 1 (Alrawi et al., "The Betrayal At Cloud City",
USENIX Security 2019). Reads the APKs directly, no jadx needed.

Run:  python extract_backends.py      (settings and domain lists live in config.py)
"""

import csv
import json
import re
import zipfile
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path

import tldextract

import config

URL_BYTES = re.compile(rb"https?://([A-Za-z0-9.-]{3,253})")
URL_TEXT = re.compile(r"https?://([A-Za-z0-9.-]{3,253})")
VALID_LABEL = re.compile(r"^(?!-)[a-z0-9-]{1,63}(?<!-)$")

SKIP_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ttf", ".otf", ".mp3", ".ogg",
                   ".wav", ".mp4", ".webm", ".m4a", ".ktx", ".astc", ".bank"}
UTF16_EXTENSIONS = {".arsc", ".xml"}  # compiled resources often store strings as UTF-16


# ---------------------------------------------------------------- reading the apps

def open_apks(path):
    """Yield (package, split_name, zip) for an .apk, or for every split inside an .xapk/.apkm."""
    outer = zipfile.ZipFile(path)
    names = outer.namelist()
    if not any(n.endswith(".apk") for n in names):
        yield path.stem, None, outer
        return
    package = path.stem
    if "manifest.json" in names:
        package = json.loads(outer.read("manifest.json")).get("package_name", package)
    for name in names:
        if name.endswith(".apk"):
            yield package, name, zipfile.ZipFile(BytesIO(outer.read(name)))


def find_urls(filename, data):
    hosts = Counter(m.group(1).decode("ascii", "ignore") for m in URL_BYTES.finditer(data))
    if Path(filename).suffix in UTF16_EXTENSIONS:
        for offset in (0, 1):
            text = data[offset:].decode("utf-16-le", errors="ignore")
            hosts.update(m.group(1) for m in URL_TEXT.finditer(text))
    return hosts


def scan_app(path):
    """Return (package, {host: {"count": n, "sources": set_of_files}})."""
    found = defaultdict(lambda: {"count": 0, "sources": set()})
    package = path.stem
    for package, split, apk in open_apks(path):
        for info in apk.infolist():
            name = info.filename
            if info.is_dir() or name.startswith("META-INF/"):
                continue
            if Path(name).suffix.lower() in SKIP_EXTENSIONS:
                continue
            if name.startswith("lib/") and not config.INCLUDE_NATIVE:
                continue
            for raw, n in find_urls(name, apk.read(name)).items():
                host = clean_host(raw)
                if host:
                    found[host]["count"] += n
                    found[host]["sources"].add(f"{split}:{name}" if split else name)
    return package, found


# ---------------------------------------------------------------- cleaning and labeling

def clean_host(raw):
    host = raw.lower().strip(".-")
    host = re.sub(r"(https?)+$", "", host).strip(".")   # glued strings: "x.comhttps"
    host = re.sub(r"(?<=[a-z])\d+$", "", host)          # trailing junk: "unity.com4"
    labels = host.split(".")
    if len(labels) < 2 or not all(VALID_LABEL.match(label) for label in labels):
        return None
    return host


def registrable_domain(host):
    ext = tldextract.extract(host)
    if not ext.suffix or not ext.domain:
        return None
    return f"{ext.domain}.{ext.suffix}"


def match_suffix(table, host):
    """Longest-suffix lookup: 'rt.applovin.com' matches the key 'applovin.com'."""
    labels = host.split(".")
    for i in range(len(labels) - 1):
        key = ".".join(labels[i:])
        if key in table:
            return table[key]
    return None


def is_noise(host, domain):
    return (domain in config.NOISE_DOMAINS
            or host in config.NOISE_HOSTS
            or host.startswith(config.NOISE_HOST_PREFIXES))


def developer_tokens(package):
    if package in config.DEV_TOKENS_OVERRIDE:
        return set(config.DEV_TOKENS_OVERRIDE[package])
    return {part for part in package.lower().split(".")
            if part not in config.GENERIC_PKG_PARTS and len(part) >= 4}


def label(host, tokens, in_game_code):
    """Preliminary label. '?' = candidate; Algorithm 1 (IP/ASN lookup) makes the final call."""
    # SDK first: a known SDK host stays third-party, even if it contains the developer's name
    sdk = match_suffix(config.SDK_DOMAINS, host)
    if sdk:
        return "third-party", sdk
    cloud = match_suffix(config.CLOUD_SUFFIXES, host)
    owned = any(token in host for token in tokens)
    if cloud:
        # a cloud resource is the developer's if it carries their name or sits in the game's own code
        return ("hybrid?" if owned or in_game_code else "cloud-unknown"), cloud
    if owned:
        return "first-party?", ""
    return "unknown", ""


# ---------------------------------------------------------------- main

def main():
    apk_files = sorted(p for p in Path(config.APK_DIR).iterdir()
                       if p.suffix.lower() in {".apk", ".xapk", ".apkm"})
    rows = []
    unknown = defaultdict(set)   # domain -> packages that contain it

    for path in apk_files:
        package, found = scan_app(path)
        tokens = developer_tokens(package)
        for host, info in sorted(found.items()):
            domain = registrable_domain(host)
            if not domain or is_noise(host, domain):
                continue
            in_game_code = any(s.endswith("global-metadata.dat") for s in info["sources"])
            host_label, sdk = label(host, tokens, in_game_code)
            if host_label == "unknown":
                unknown[domain].add(package)
            rows.append({
                "package": package,
                "host": host,
                "domain": domain,
                "label": host_label,
                "sdk_or_platform": sdk,
                "occurrences": info["count"],
                "sources": ";".join(sorted(info["sources"])),
            })
        print(f"{package}: {sum(r['package'] == package for r in rows)} hosts")

    with open(config.OUTPUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    # domains to sort into SDK_DOMAINS / NOISE_DOMAINS in config.py, most widespread first
    with open(config.UNKNOWN_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["domain", "apps"])
        for domain, packages in sorted(unknown.items(), key=lambda kv: -len(kv[1])):
            writer.writerow([domain, len(packages)])

    print(f"\n{len(rows)} rows -> {config.OUTPUT_CSV}")
    for name, n in Counter(r["label"] for r in rows).most_common():
        print(f"  {name:14s} {n}")
    print(f"{len(unknown)} unknown domains -> {config.UNKNOWN_CSV}")


if __name__ == "__main__":
    main()
