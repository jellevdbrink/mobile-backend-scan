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

Labels with `?` are candidates: the final first-party/hybrid split follows the paper's
Algorithm 1, based on the IP address and network (ASN) of each host.

## What is scanned

`classes*.dex` (app code), `resources.arsc` and `res/*.xml` (string resources) and `assets/`
(including Unity's `global-metadata.dat`, where a Unity game's own URLs live). Native `lib/*.so`
files are skipped unless `INCLUDE_NATIVE = True` in `config.py`.

## Limitations

Static extraction only finds URLs stored as complete strings. Hosts built at runtime, or
loaded from a remote config, are missed; a dynamic capture (e.g. PCAPdroid in an emulator)
of a subset of apps shows how many.
