"""
Settings and domain lists for extract_backends.py, label_backends.py and fingerprint.py.

This is the file you edit as you analyse more apps:
  * a domain shows up in unknown_domains.csv and belongs to an SDK -> add it to SDK_DOMAINS
  * it is documentation / a placeholder / a website link            -> add it to NOISE_DOMAINS or NOISE_HOSTS
Keys are matched as suffixes: "applovin.com" also matches "rt.applovin.com".
"""

# --- paths -----------------------------------------------------------------------------
APK_DIR = "apks"                      # folder with .apk / .xapk / .apkm files
OUTPUT_CSV = "backends.csv"           # one row per (app, host)
UNKNOWN_CSV = "unknown_domains.csv"   # domains without a label, most common first
INCLUDE_NATIVE = False                # also scan lib/*.so (gave only noise in the pilot)
LABELED_CSV = "labeled_backends.csv"  # backends.csv + DNS/ASN columns + final_label

# --- label_backends.py: lookups ------------------------------------------------------------
DNS_DELAY = 0.1     # seconds between hosts

# Owner of a registrable domain, checked by hand (WHOIS, website imprint, Play Store developer
# page). Replaces the paper's automatic WHOIS step: about half of the registrants are hidden,
# and the rest often use a legal name that differs from the brand.
# "third-party" -> third-party; "developer" -> labeled by network (documents the manual check).
DOMAIN_OWNERS = {
    # "supercent.net": "developer",
    # "someanalytics.io": "third-party",
}

# If the developer name can't be read from the package name, set it here.
# package name -> words that appear in the developer's own hostnames
DEV_TOKENS_OVERRIDE = {
    # "com.example.mygame": ["examplestudio"],
}

# --- fingerprint.py: snapshot --------------------------------------------------------------
SNAPSHOT_DIR = "snapshots"   # one CSV per run: snapshots/fingerprints_<date>.csv
REQUEST_DELAY = 2.0          # seconds between hosts (throttling)
REQUEST_TIMEOUT = 10         # seconds
# Identifiable User-Agent: say who we are and how to reach us / opt out (fill in before running).
USER_AGENT = ("mobile-backend-scan/1.0 (university research on PHP patching in mobile app "
              "backends; one request per host; contact/opt-out: j.h.vandenbrink@student.utwente.nl)")
# Hosts whose owners asked not to be scanned (suffix match, like SDK_DOMAINS).
OPT_OUT = {
    # "example-backend.com",
}

# --- known SDKs / vendors (-> third-party) ------------------------------------------------
SDK_DOMAINS = {
    # AppLovin
    "applovin.com": "AppLovin", "applvn.com": "AppLovin", "applov.in": "AppLovin",
    "appl.vn": "AppLovin", "safedk.com": "AppLovin (SafeDK)", "maxesads.com": "AppLovin MAX",
    # Unity
    "unity3d.com": "Unity",
    # ironSource
    "ssacdn.com": "ironSource", "supersonicads.com": "ironSource", "supersonic.com": "ironSource",
    "ironbeast.io": "ironSource", "ironsource.mobi": "ironSource",
    "iron-debug-controller.com": "ironSource",
    # other ad networks
    "inmobi.com": "InMobi", "inmobicdn.net": "InMobi",
    "inner-active.mobi": "Fyber/DT", "fyber.com": "Fyber/DT",
    "vungle.com": "Vungle/Liftoff",
    "moloco.com": "Moloco", "adsmoloco.com": "Moloco",
    "pangle.io": "Pangle", "pangleglobal.com": "Pangle", "tiktokpangle.us": "Pangle",
    "tiktokpangle-cdn-us.com": "Pangle", "i18n-pglstatp.com": "Pangle",
    "bigo.sg": "Bigo Ads", "adsbigo.com": "Bigo Ads",
    "pubmatic.com": "PubMatic", "bidmachine.io": "BidMachine",
    "mintegral.com": "Mintegral", "rayjump.com": "Mintegral",
    "chartboost.com": "Chartboost", "adcolony.com": "AdColony", "tapjoy.com": "Tapjoy",
    "spadsync.com": "spadsync",
    # Google / Firebase
    "doubleclick.net": "Google Ads", "googlesyndication.com": "Google Ads",
    "googleadservices.com": "Google Ads", "mediation.goog": "Google Ads",
    "google.com": "Google", "googletagmanager.com": "Google", "gstatic.com": "Google",
    "googleapis.com": "Google APIs",
    "app-measurement.com": "Firebase Analytics", "crashlytics.com": "Firebase Crashlytics",
    # analytics / attribution
    "yandex.ru": "Yandex", "yandex.com": "Yandex", "yandex.net": "Yandex",
    "appmetrica.io": "Yandex AppMetrica", "bytebrew.io": "ByteBrew",
    "appsflyer.com": "AppsFlyer", "adjust.com": "Adjust", "adjust.io": "Adjust",
    "flurry.com": "Flurry", "onesignal.com": "OneSignal", "gameanalytics.com": "GameAnalytics",
    # social / misc
    "facebook.com": "Facebook", "facebook.net": "Facebook",
    "ipinfo.io": "ipinfo.io", "cloudflare.com": "Cloudflare",
}

# --- cloud platforms: a subdomain is a customer's resource (-> hybrid in the paper) ------
CLOUD_SUFFIXES = {
    "firebaseio.com": "Firebase RTDB", "firebaseapp.com": "Firebase Hosting",
    "web.app": "Firebase Hosting", "run.app": "Google Cloud Run",
    "cloudfunctions.net": "Google Cloud Functions", "appspot.com": "Google App Engine",
    "amazonaws.com": "AWS", "cloudfront.net": "AWS CloudFront",
    "azurewebsites.net": "Azure", "blob.core.windows.net": "Azure Blob",
    "aliyuncs.com": "Alibaba Cloud", "herokuapp.com": "Heroku",
    "vercel.app": "Vercel", "netlify.app": "Netlify",
    "supabase.co": "Supabase", "playfabapi.com": "PlayFab",
}

# --- networks (ASNs) for Algorithm 1: cloud/CDN -> hybrid, colocation -> first-party ----------
# Hosts on any other network become "unknown"; label_backends.py prints those ASes to sort here.
CLOUD_ASNS = {
    16509: "Amazon AWS", 14618: "Amazon AWS", 8987: "Amazon AWS",
    15169: "Google", 396982: "Google Cloud", 19527: "Google",
    8075: "Microsoft Azure", 8068: "Microsoft",
    45102: "Alibaba Cloud", 37963: "Alibaba Cloud",
    132203: "Tencent Cloud", 45090: "Tencent Cloud",
    55990: "Huawei Cloud", 136907: "Huawei Cloud",
    31898: "Oracle Cloud",
    14061: "DigitalOcean", 63949: "Linode/Akamai", 20473: "Vultr",
    16276: "OVH", 24940: "Hetzner", 51167: "Contabo",
    8560: "IONOS", 26496: "GoDaddy",
}
# A CDN hides where the origin runs, but the developer still manages the software behind it.
CDN_ASNS = {
    13335: "Cloudflare", 20940: "Akamai", 16625: "Akamai", 54113: "Fastly",
    19551: "Imperva/Incapsula", 60068: "CDN77",
}
COLO_ASNS = {
    # fill in from the printed list, e.g. Equinix, Digital Realty, ...
}

# --- noise: never real backends -----------------------------------------------------------
NOISE_DOMAINS = {
    # XML namespaces, standards, docs
    "android.com", "w3.org", "xmlpull.org", "xml.org", "xmlsoap.org", "whatwg.org", "ietf.org",
    "apache.org", "slf4j.org", "github.com", "jetbrains.com", "kotlinlang.org", "ktor.io",
    "exoplayer.dev", "dashif.org", "aomedia.org", "tizen.org", "adobe.com", "microsoft.com",
    "mozilla.org", "python.org", "vuejs.org", "semver.org", "publicsuffix.org", "joda.org",
    "sourceforge.net", "newtonking.com", "newtonsoft.com", "nuget.org", "uniwebview.com",
    "unsplash.com", "website-files.com", "atlassian.net", "iabtechlab.com",
    "iabtechnologylab.com", "hippogames.dev",
    # placeholders, short links, debugging
    "example.com", "123.com", "goo.gl", "goo.gle", "g.co", "fb.gg", "pipedream.net",
    # social media / store links in the UI
    "apple.com", "youtube.com", "twitter.com", "instagram.com", "tiktok.com", "discord.com",
    "line.me", "amazon.com", "samsungapps.com",
}
NOISE_HOSTS = {
    "play.google.com", "www.google.com", "google.com", "wwww.google.com", "www.googleapis.com",
    "cloud.google.com", "firebase.google.com", "drive.google.com", "default.url", "invalid.url",
    "localhost", "click.com", "obplaceholder.click.com", "appassets.androidplatform.net",
    "play-lh.googleusercontent.com", "someone.is.screwing.with.the.headers.com",
}
# Remove "stage-" / "staging." / "qa-" if you want to keep developers' staging servers.
NOISE_HOST_PREFIXES = (
    "developer.", "developers.", "docs.", "support.", "schemas.", "issuetracker.", "console.",
    "dashboard.", "stage-", "staging.", "qa-", "qa.",
)

# Words in package names that are not the developer's name.
GENERIC_PKG_PARTS = {
    "com", "io", "net", "org", "co", "app", "apps", "game", "games", "android", "mobile",
    "free", "studio", "studios", "inc", "ltd", "dev", "gp", "and",
}
