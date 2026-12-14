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

Differences from the paper: WHOIS is replaced by owners checked by hand in `DOMAIN_OWNERS`
(WHOIS hides about half of the owners now), and the AS-name match for first-party is our
addition. The script prints the ASes of `unknown` hosts so they can be sorted into the lists.
