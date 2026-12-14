"""
Settings and domain lists for extract_backends.py.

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

# If the developer name can't be read from the package name, set it here.
# package name -> words that appear in the developer's own hostnames
DEV_TOKENS_OVERRIDE = {
    # "com.example.mygame": ["examplestudio"],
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
