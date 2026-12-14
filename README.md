# mobile-backend-scan

Extracts the backend hostnames that Android apps contact and labels them by owner
(first-party, hybrid, third-party). A lightweight version of phase 1 of SkyWalker from
*The Betrayal At Cloud City* (Alrawi et al., USENIX Security 2019), built for a
Cloud Networking course project on PHP patch adoption in mobile app backends.

## Setup

```
pip install -r requirements.txt
mkdir apks          # put .apk / .xapk / .apkm files here
python extract_backends.py
python label_backends.py   # final labels: DNS -> IP -> ASN (Algorithm 1)
```

## Output

- `backends.csv` – one row per app and host: registrable domain, preliminary label,
  SDK or cloud platform, number of occurrences, and the files it was found in.
- `unknown_domains.csv` – domains the script couldn't label, sorted by how many apps
  contain them. Sort these into `config.py`.

## Labels

| Label | Meaning |
|---|---|
| `third-party` | host of a known SDK or ad network (`SDK_DOMAINS`) |
| `first-party?` | hostname contains the developer's name, taken from the package name |
| `hybrid?` | developer resource on a cloud platform (named after the developer, or found in Unity game code) |
| `cloud-unknown` | cloud-platform host with no clear owner |
| `unknown` | everything else, listed in `unknown_domains.csv` |

Labels with `?` are candidates. `label_backends.py` makes the final call with the paper's
Algorithm 1 and writes `labeled_backends.csv`: for each host the CNAME chain, IPv4 addresses,
ASN and AS name (Team Cymru, over DNS) and network type (`cloud` / `cdn` / `colo` / `other`,
from the CNAME chain and the ASN lists in `config.py`). Only DNS lookups are made.

| Final label | Rule (checked in this order) |
|---|---|
| `third-party` | known SDK host, or domain marked `third-party` in `DOMAIN_OWNERS` |
| `hybrid` | IP at a cloud / hosting provider or CDN |
| `first-party` | IP at a colocation provider, or in an AS whose name matches the developer |
| `unknown` | anything else, including hosts that don't resolve |

## Differences from the paper

What we do differently from SkyWalker (Alrawi et al. 2019, sections 4.1–4.2), and why.

**Extracting backends**
- *Static string search instead of program analysis.* SkyWalker follows network API calls in
  the Java code (static analysis, then instrumented dynamic analysis) to find the URLs an app
  actually requests. We search every file in the APK for `http(s)://` strings. That gives
  hosts the app may never contact (links, leftover code), and it misses URLs built at runtime.
  It does find hosts in Unity games' `global-metadata.dat`, which Java-only analysis can't see.
- *Noise filters.* We drop documentation, placeholder, store/social and staging hosts
  (`NOISE_*` in `config.py`). The paper doesn't describe a step like this.

**Labeling (Algorithm 1)**
- *SDK list instead of the `lib` flag.* The paper marks a backend third-party when it was
  extracted from SDK code found with LibScout (`lib`), or when its domain is on the SDK list.
  We only have the domain check, against a list we keep by hand (`SDK_DOMAINS`).
- *No same-vendor exception.* The paper doesn't count an SDK as third-party if the
  developer made it themselves (e.g. a Google app calling Google services). We don't check
  this. It should be rare among games; fix such cases by hand in `DEV_TOKENS_OVERRIDE` /
  `DOMAIN_OWNERS`.
- *Owners checked by hand instead of WHOIS.* The paper's `owner()` reads WHOIS, MaxMind and
  ASN records. We set owners by hand in `DOMAIN_OWNERS`: WHOIS now hides about half of the
  owners, and the rest often give a legal name that differs from the brand. At least every
  host that shows a PHP version gets checked by hand.
- *Our own provider lists.* The paper builds its cloud/CDN (CP) and colocation (Colo) lists
  from the ipcat datacenter dataset (domains, network prefixes and ASNs). We use ASN lists
  we maintain ourselves, plus a check of the CNAME chain against `CLOUD_SUFFIXES`. Like the
  paper, we use Team Cymru for IP → ASN.
- *One IPv4 address per host.* Only the ASN of the first A record is used. IPv6 and hosts
  spread across several networks are not looked at separately.
- *No proof of ownership for hybrid.* As in the paper, any host on a cloud/CDN network
  becomes `hybrid`, so hosts that aren't the developer's (e.g. a university website on
  CloudFront) can end up there too. We handle this by checking PHP-exposing hosts by hand
  and, if needed, repeating the analysis on hosts with developer evidence only (`first-party?`
  / `hybrid?` in `backends.csv`).
- *AS-name match (our addition).* A host in an AS whose name contains the developer's name
  is `first-party`. The paper only uses the Colo list for this.

The script prints the ASes of `unknown` hosts so they can be sorted into the lists.
