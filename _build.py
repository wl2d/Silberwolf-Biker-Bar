#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Silberwolf Bikerbar — content regionalisation + SEO build.

1) Rewrites all Schwarzwald-themed copy to Schorfheide / Altenhof / Werbellinsee
   (real location of the bar: Altenhofer Dorfstrasse 13, 16244 Schorfheide).
2) Injects SEO meta tags, Open Graph, Twitter Card and JSON-LD structured data
   into every page <head>.
3) Generates sitemap.xml and robots.txt.

Run from anywhere:  python3 _build.py
"""
import os, re, glob, json
from pathlib import Path

D = Path(__file__).resolve().parent
SITE = "https://www.silberwolf-bikerbar.de"

# ============================================================
# 1) CONTENT REWRITES — Schwarzwald  ->  Schorfheide / Altenhof
# ============================================================
REPLACEMENTS = [
    # Brand naming
    ("Silberwolf Biker Bar Startseite", "Silberwolf Bikerbar Startseite"),
    ("Silberwolf Biker Bar — ",   "Silberwolf Bikerbar — "),
    ("— Silberwolf Biker Bar",    "— Silberwolf Bikerbar"),
    ("Silberwolf Biker Bar",           "Silberwolf Bikerbar"),

    # Address blocks
    ("Dorfplatz 7<br>79865 Grafenhausen<br>Deutschland",
     "Altenhofer Dorfstraße 13<br>16244 Schorfheide OT Altenhof<br>Deutschland"),
    ("<li>Dorfplatz 7</li><li>79865 Grafenhausen</li>",
     "<li>Altenhofer Dorfstraße 13</li><li>16244 Schorfheide</li>"),
    ("Seit 2008 · Dorfplatz 7 · 79865 Grafenhausen",
     "Seit 2008 · Altenhofer Dorfstraße 13 · 16244 Schorfheide"),

    # Phone — Silberwolf Bikerbar: 033363/523 980
    ('<a href="tel:+4977484411" class="btn btn--ghost btn--lg">+49 7748 4411</a>',
     '<a href="tel:+4933363523980" class="btn btn--ghost btn--lg">033363/523 980</a>'),
    ('tel:+4977484411', 'tel:+4933363523980'),
    ('+49 7748 4411', '033363/523 980'),
    # earlier builds shipped a placeholder — replace it with the real number
    ('<li><span class="text-muted">Telefon · folgt</span></li>',
     '<li><a href="tel:+4933363523980">033363/523 980</a></li>'),
    ('<span class="text-muted">Telefon · folgt</span>',
     '<a href="tel:+4933363523980">033363/523 980</a>'),

    # Email + social
    ('howl@silberwolf-bar.de',   'info@silberwolf-bikerbar.de'),
    ('events@silberwolf-bar.de', 'events@silberwolf-bikerbar.de'),
    ('instagram.com/silberwolfbar',  'instagram.com/silberwolfbikerbar'),
    ('facebook.com/silberwolfbar',   'facebook.com/silberwolfbikerbar'),
    ('@silberwolfbar',  '@silberwolfbikerbar'),
    ('#silberwolfbar',  '#silberwolfbikerbar'),

    # Google Maps link
    ('https://maps.google.com/?q=Dorfplatz+7+79865+Grafenhausen',
     'https://maps.google.com/?q=Silberwolf+Bikerbar+Altenhofer+Dorfstr+13+16244+Schorfheide'),

    # Hero headlines / directions
    ("Mitten im Schwarzwald —<br>direkt an der B500.",
     "Mitten in der Schorfheide —<br>am Werbellinsee."),
    ("Mitten im Schwarzwald", "Mitten in der Schorfheide"),

    # Footer tagline
    ("Biker-Bar, Restaurant, Eventscheune und Übernachtungen mitten im Schwarzwald. Seit 2008.",
     "Bikerbar, Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee mitten in der Schorfheide. Seit 2008."),
    ("Bikerbar, Restaurant, Eventscheune und Übernachtungen im Schorfheider Forst. Seit 2008.",
     "Bikerbar, Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee mitten in der Schorfheide. Seit 2008."),

    # Anfahrt paragraphs
    ("15 Minuten von der A5 (Ausfahrt Titisee-Neustadt), 35 Minuten von Freiburg, 50 Minuten von Basel. Direkter Anschluss an die schönsten Kurvenstraßen des Hochschwarzwalds.",
     "10 Minuten von der A11 (Ausfahrt Joachimsthal), 60 Minuten von Berlin, 20 Minuten von Eberswalde. Direkter Anschluss an die schönsten Touren rund um Werbellinsee, Schorfheide und Uckermark."),
    ("A5 Ausfahrt Titisee-Neustadt → B500 Richtung Grafenhausen. Vor dem Dorfplatz rechts. Eigene Parkplätze und Bike-Stellfläche direkt am Haus.",
     "A11 Ausfahrt Joachimsthal → B198 Richtung Altenhof am Werbellinsee. Im Ort die Altenhofer Dorfstraße bis Hausnummer 13. Eigene Parkplätze und überdachte Bike-Stellfläche direkt am Haus."),
    ("Bus 7270 ab Titisee-Neustadt, Haltestelle „Grafenhausen Dorfplatz“ — 3 Minuten zu Fuß. Verbindungen alle 2 Std., am Wochenende eingeschränkt.",
     "Regionalbahn RE3 bis Eberswalde Hauptbahnhof, dann Bus 917 Richtung Altenhof, Haltestelle „Altenhof Dorf“ — 2 Minuten zu Fuß. Werktags stündlich, am Wochenende alle 2 Std."),

    # Menu / regional flavour
    ("Original Schwarzwälder Tennenscheune", "Originale Märkische Tennenscheune"),
    ("Schwarzwälder Tennenscheune",          "Märkische Tennenscheune"),
    ("Schwarzwald T-Bone",                          "Werbellin T-Bone"),
    ("Vom Weiderind",                               "Vom Uckermärker Weiderind"),
    ("Schwarzwälder Klassiker",               "Märkische Klassiker"),
    ("Schwarzwald-Rind",                            "Uckermärker Rind"),
    ("Schwarzwälder Schnäpse",           "Brandenburger Schnäpse"),
    ("Schwarzwälder Kirschtorte",              "Hausgemachte Kirschtorte"),
    ("Selbstverständlich mit echtem Kirschwasser",
     "Klassiker mit echtem Brandenburger Kirschwasser"),
    ("Rothaus Pils, Alpirsbacher Spezial, Tannenzäpfle, Guinness und ein wechselndes Craft Beer aus der Region.",
     "Berliner Pilsner, Schwarzbier vom Neuzeller Klosterbräu, Werder Frucht, Guinness und ein wechselndes Craft Beer aus Brandenburg."),
    ("Kirschwasser, Williams, Zwetschge, Vogelbeere — alles aus regionalen Brennereien. Für danach. Oder davor.",
     "Werderaner Obstbrände, Spreewald-Korn, Kirschwasser, Williams, Zwetschge — alles aus Brandenburger Brennereien. Für danach. Oder davor."),
    ("Familienbetrieb in dritter Generation.",
     "Familienbetrieb am Werbellinsee."),
    ("die paar Biker aus dem Tal",
     "die paar Biker rund um den Werbellinsee"),

    # Events
    ("Schwarzwald Bike Meet", "Schorfheide Bike Meet"),

    # Zimmer
    ("Tourenkarten Schwarzwald, Schweiz, Elsass",
     "Tourenkarten Schorfheide, Uckermark, Oderbruch"),
    ("Schwarzwald, Schweiz, Elsass",
     "Schorfheide, Uckermark, Oderbruch"),
    ("misty Black Forest mountains",
     "misty Schorfheide forest"),
    ("Blick auf die Berge", "Blick auf den Werbellinsee"),
    ("Bergblick", "Seeblick"),

    # Gallery alt/captions
    ("Schwarzwaldlandschaft mit kurviger Straße",
     "Schorfheider Waldstraße zum Werbellinsee"),
    ("Reihe von Motorrädern vor dem Silberwolf bei Sonnenuntergang",
     "Reihe von Motorrädern vor der Silberwolf Bikerbar in Altenhof"),

    # Catch-alls (run last)
    ("Schwarzwald", "Schorfheide"),
    ("Grafenhausen", "Altenhof"),
    ("B500", "B198"),
]

# Map SVG labels (in kontakt.html)
MAP_SWAPS = [
    ('font-size="10" fill="#6A6F78" letter-spacing="1.5">B500</text>',
     'font-size="10" fill="#6A6F78" letter-spacing="1.5">B198</text>'),
    ('font-size="10" fill="#6A6F78" letter-spacing="1.5">A5</text>',
     'font-size="10" fill="#6A6F78" letter-spacing="1.5">A11</text>'),
    ('DORFPLATZ 7 · GRAFENHAUSEN', 'ALTENHOFER DORFSTR. 13 · ALTENHOF'),
]

# ============================================================
# 2) SEO META TAGS + JSON-LD per page
# ============================================================
LOGO_URL = f"{SITE}/logo.svg"
DEFAULT_OG = f"{SITE}/og-default.jpg"  # use hero of homepage as fallback

# Hero / share image URLs from Higgsfield CDN
HERO = {
    "index":      "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_130138_e29970c2-cda5-4159-855f-117726362888.png",
    "restaurant": "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_130154_273ecd8e-edfd-4a2f-85db-32fc3f7f6f0c.png",
    "events":     "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_130207_60da5f86-abff-4745-9f97-8b45c0a84607.png",
    "scheune":    "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_130219_4dcf52d7-5971-4c7e-ab14-c6d787f14b18.png",
    "zimmer":     "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_131422_2323ec31-eb2e-41c0-86cc-6fb1f2d4e35b.png",
    "kontakt":    "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_130243_f36e074c-27b8-49bb-b17e-348dda0d7504.png",
    "galerie":    "https://d8j0ntlcm91z4.cloudfront.net/user_37tHOHZFTpL6IwW3OupHRCmC2NI/hf_20260526_130516_51b5acf3-4290-4168-beee-cbbafdc7135a_min.webp",
}

# Per-page SEO metadata
PAGES = {
    "index.html": {
        "title": "Silberwolf Bikerbar Altenhof | Restaurant, Events & Zimmer am Werbellinsee",
        "desc":  "Bikerbar, Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee in Altenhof / Schorfheide. Steaks vom Holzkohlegrill, Live-Musik, Custom-Bike-Treffen. Seit 2008.",
        "keywords": "Bikerbar Werbellinsee, Restaurant Schorfheide, Altenhof Biker, Eventscheune Brandenburg, Hochzeit Werbellinsee, Live-Musik Schorfheide, Motorradtouren Uckermark, Biker Hotel Brandenburg",
        "og_type": "website",
        "hero": HERO["index"],
        "schema": "LocalBusiness",
    },
    "restaurant.html": {
        "title": "Restaurant & Bar in Altenhof | Steaks, Burger, Whiskey | Silberwolf Bikerbar",
        "desc":  "Deftige Küche am Werbellinsee: Steaks vom Holzkohlegrill, Burger, Märkische Klassiker. Berliner Pilsner vom Fass, 30+ Whiskeys, Brandenburger Schnäpse. Mi–So geöffnet.",
        "keywords": "Restaurant Altenhof, Steakhouse Schorfheide, Burger Werbellinsee, Whiskey Bar Brandenburg, Holzkohlegrill, Bikerbar Restaurant",
        "og_type": "restaurant.restaurant",
        "hero": HERO["restaurant"],
        "schema": "Restaurant",
    },
    "events.html": {
        "title": "Live-Musik & Events am Werbellinsee | Silberwolf Bikerbar",
        "desc":  "Jeden Samstag Live-Band, dazu Bike-Treffen, Whiskey-Tastings und Sommerfeste in Altenhof / Schorfheide. Rockabilly, Blues, Classic Rock direkt am Werbellinsee.",
        "keywords": "Live-Musik Schorfheide, Konzerte Werbellinsee, Bike-Treffen Brandenburg, Rockabilly Eberswalde, Blues Altenhof, Schorfheide Bike Meet",
        "og_type": "website",
        "hero": HERO["events"],
        "schema": "EventVenue",
    },
    "scheune.html": {
        "title": "Eventscheune am Werbellinsee | Hochzeit, Geburtstag, Firmenfeier | Silberwolf",
        "desc":  "250 m² historische Tennenscheune von 1898 in Altenhof / Schorfheide. Hochzeiten, Geburtstage, Firmenfeiern und Clubtreffen mit eigener Bar, Bühne und Catering. Bis 150 Gäste.",
        "keywords": "Eventscheune Werbellinsee, Hochzeitslocation Brandenburg, Hochzeit Schorfheide, Firmenfeier Altenhof, Scheunenhochzeit, Eventlocation Uckermark",
        "og_type": "website",
        "hero": HERO["scheune"],
        "schema": "EventVenue",
    },
    "zimmer.html": {
        "title": "Zimmer & Übernachtung am Werbellinsee | Biker-Hotel Silberwolf Altenhof",
        "desc":  "8 individuelle Zimmer ab 65 €/Nacht im Schorfheider Forst. Bike-Garage, Frühstück inklusive, Werkzeug-Ecke. Direkt am Werbellinsee, ideal für Motorradtouren durch Uckermark und Oderbruch.",
        "keywords": "Biker Hotel Werbellinsee, Pension Altenhof, Übernachtung Schorfheide, Motorradhotel Brandenburg, Zimmer Werbellinsee, Hotel Uckermark",
        "og_type": "website",
        "hero": HERO["zimmer"],
        "schema": "LodgingBusiness",
    },
    "galerie.html": {
        "title": "Galerie | Silberwolf Bikerbar Altenhof am Werbellinsee",
        "desc":  "Bilder aus der Silberwolf Bikerbar in Altenhof: Bikes, Gäste, Live-Konzerte, Hochzeiten in der Scheune und Zimmer am Werbellinsee.",
        "keywords": "Silberwolf Bilder, Bikerbar Galerie, Werbellinsee Bilder, Schorfheide Fotos",
        "og_type": "website",
        "hero": HERO["galerie"],
        "schema": "ImageGallery",
    },
    "kontakt.html": {
        "title": "Kontakt & Anfahrt | Silberwolf Bikerbar Altenhof am Werbellinsee",
        "desc":  "Reservierungen, Öffnungszeiten und Anfahrt zur Silberwolf Bikerbar in 16244 Schorfheide / Altenhof. Direkt am Werbellinsee, 10 Min ab A11 Joachimsthal.",
        "keywords": "Silberwolf Kontakt, Reservierung Altenhof, Anfahrt Werbellinsee, Öffnungszeiten Silberwolf, Bikerbar Schorfheide",
        "og_type": "website",
        "hero": HERO["kontakt"],
        "schema": "ContactPage",
    },
    "impressum.html": {
        "title": "Impressum | Silberwolf Bikerbar",
        "desc":  "Anbieterkennzeichnung gemäß § 5 TMG der Fontane Gastro GmbH.",
        "keywords": "",
        "og_type": "website", "hero": HERO["index"], "schema": "WebPage", "noindex": True,
    },
    "datenschutz.html": {
        "title": "Datenschutzerklärung | Silberwolf Bikerbar",
        "desc":  "Datenschutzhinweise gemäß DSGVO der Silberwolf Bikerbar / Fontane Gastro GmbH.",
        "keywords": "",
        "og_type": "website", "hero": HERO["index"], "schema": "WebPage", "noindex": True,
    },
    "agb.html": {
        "title": "AGB | Silberwolf Bikerbar",
        "desc":  "Allgemeine Geschäftsbedingungen für Reservierungen, Übernachtungen und Veranstaltungen.",
        "keywords": "",
        "og_type": "website", "hero": HERO["index"], "schema": "WebPage", "noindex": True,
    },
}

# Common JSON-LD body data (used in LocalBusiness/Restaurant/LodgingBusiness)
LOCAL_BUSINESS_BASE = {
    "@context": "https://schema.org",
    "name": "Silberwolf Bikerbar",
    "alternateName": "Silberwolf Bikerbar Altenhof",
    "url": SITE,
    "logo": LOGO_URL,
    "image": HERO["index"],
    "description": "Bikerbar, Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee in Altenhof / Schorfheide.",
    "telephone": "+49 33363 523980",
    "email": "info@silberwolf-bikerbar.de",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "Altenhofer Dorfstraße 13",
        "addressLocality": "Schorfheide",
        "addressRegion": "Brandenburg",
        "postalCode": "16244",
        "addressCountry": "DE",
    },
    "geo": {
        "@type": "GeoCoordinates",
        "latitude": 52.9636,
        "longitude": 13.7625,
    },
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Wednesday","Thursday"], "opens": "17:00", "closes": "24:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Friday",                  "opens": "17:00", "closes": "01:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday",                "opens": "12:00", "closes": "02:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday",                  "opens": "11:00", "closes": "22:00"},
    ],
    "sameAs": [
        "https://www.instagram.com/silberwolfbikerbar",
        "https://www.facebook.com/silberwolfbikerbar",
    ],
}

def jsonld_for(schema_type, slug):
    base = json.loads(json.dumps(LOCAL_BUSINESS_BASE))  # deep copy
    if schema_type == "Restaurant":
        base["@type"] = ["Restaurant", "BarOrPub"]
        base["servesCuisine"] = ["Steakhouse", "Märkische Küche", "Burger", "Bar"]
        base["acceptsReservations"] = True
        base["priceRange"] = "€€"
    elif schema_type == "EventVenue":
        base["@type"] = "EventVenue"
        base["maximumAttendeeCapacity"] = 200
    elif schema_type == "LodgingBusiness":
        base["@type"] = "LodgingBusiness"
        base["priceRange"] = "€€"
        base["amenityFeature"] = [
            {"@type": "LocationFeatureSpecification", "name": "Bike-Garage", "value": True},
            {"@type": "LocationFeatureSpecification", "name": "WLAN", "value": True},
            {"@type": "LocationFeatureSpecification", "name": "Frühstück inklusive", "value": True},
            {"@type": "LocationFeatureSpecification", "name": "Hund erlaubt", "value": True},
        ]
    elif schema_type == "ContactPage":
        return {"@context": "https://schema.org", "@type": "ContactPage", "url": f"{SITE}/{slug}",
                "name": PAGES[slug]["title"], "description": PAGES[slug]["desc"]}
    elif schema_type == "ImageGallery":
        return {"@context": "https://schema.org", "@type": "ImageGallery", "url": f"{SITE}/{slug}",
                "name": PAGES[slug]["title"], "description": PAGES[slug]["desc"]}
    elif schema_type == "WebPage":
        return {"@context": "https://schema.org", "@type": "WebPage", "url": f"{SITE}/{slug}",
                "name": PAGES[slug]["title"], "description": PAGES[slug]["desc"]}
    else:  # LocalBusiness default
        base["@type"] = ["LocalBusiness", "BarOrPub", "Restaurant"]
    return base


def seo_head_block(slug, meta):
    """Build the SEO meta block to inject into <head>."""
    canonical = f"{SITE}/{slug}" if slug != "index.html" else f"{SITE}/"
    robots = "noindex,follow" if meta.get("noindex") else "index,follow"
    keywords_tag = f'<meta name="keywords" content="{meta["keywords"]}">' if meta["keywords"] else ""
    schema_data = jsonld_for(meta["schema"], slug)
    jsonld = json.dumps(schema_data, ensure_ascii=False, indent=2)
    return f"""<meta name="description" content="{meta['desc']}">
{keywords_tag}
<meta name="robots" content="{robots}">
<meta name="author" content="Fontane Gastro GmbH">
<meta name="theme-color" content="#0A0A0B">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/svg+xml" href="logo.svg">
<link rel="apple-touch-icon" href="logo.svg">

<!-- Open Graph -->
<meta property="og:type" content="{meta['og_type']}">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="Silberwolf Bikerbar">
<meta property="og:title" content="{meta['title']}">
<meta property="og:description" content="{meta['desc']}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{meta['hero']}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">

<!-- Twitter Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{meta['title']}">
<meta name="twitter:description" content="{meta['desc']}">
<meta name="twitter:image" content="{meta['hero']}">

<!-- JSON-LD structured data -->
<script type="application/ld+json">
{jsonld}
</script>
""".strip()


# ============================================================
# 3) RUN
# ============================================================
def main():
    # ---- A. Content rewrites + map SVG ----
    print("=== Content rewrites ===")
    for path in sorted(D.glob("*.html")):
        src = path.read_text(encoding="utf-8")
        orig = src
        changed = 0
        for old, new in REPLACEMENTS:
            if old in src:
                changed += src.count(old)
                src = src.replace(old, new)
        if path.name == "kontakt.html":
            for old, new in MAP_SWAPS:
                if old in src:
                    src = src.replace(old, new)
                    changed += 1
        if src != orig:
            path.write_text(src, encoding="utf-8")
            print(f"  {path.name:20} {changed:3} replacements")

    # ---- B. SEO head injection ----
    print("\n=== SEO head injection ===")
    # Remove any old <meta name="description">, <meta name="robots">, <link rel="canonical">,
    # <meta property="og:*">, <meta name="twitter:*">, JSON-LD script, theme-color, keywords
    # to allow re-runs to be idempotent.
    CLEAN_PATTERNS = [
        r'<meta name="description"[^>]*>\s*\n?',
        r'<meta name="keywords"[^>]*>\s*\n?',
        r'<meta name="robots"[^>]*>\s*\n?',
        r'<meta name="author"[^>]*>\s*\n?',
        r'<meta name="theme-color"[^>]*>\s*\n?',
        r'<link rel="canonical"[^>]*>\s*\n?',
        r'<link rel="icon"[^>]*>\s*\n?',
        r'<link rel="apple-touch-icon"[^>]*>\s*\n?',
        r'<meta property="og:[^"]*"[^>]*>\s*\n?',
        r'<meta name="twitter:[^"]*"[^>]*>\s*\n?',
        r'<script type="application/ld\+json">[\s\S]*?</script>\s*\n?',
        r'<!--\s*Open Graph\s*-->\s*\n?',
        r'<!--\s*Twitter Card\s*-->\s*\n?',
        r'<!--\s*JSON-LD structured data\s*-->\s*\n?',
    ]

    for slug, meta in PAGES.items():
        path = D / slug
        if not path.exists():
            print(f"  SKIP (not found): {slug}")
            continue
        src = path.read_text(encoding="utf-8")
        # Clean old SEO tags
        for pat in CLEAN_PATTERNS:
            src = re.sub(pat, "", src)
        # Update <title>
        src = re.sub(r"<title>[^<]*</title>", f"<title>{meta['title']}</title>", src, count=1)
        # Inject new block before </head>
        seo = seo_head_block(slug, meta)
        src = src.replace("</head>", seo + "\n</head>", 1)
        path.write_text(src, encoding="utf-8")
        print(f"  {slug:20} title + {seo.count(chr(10))+1} lines of SEO")

    # ---- C. sitemap.xml ----
    print("\n=== sitemap.xml ===")
    today = "2026-05-26"
    sm_urls = []
    for slug, meta in PAGES.items():
        if meta.get("noindex"):
            continue
        loc = f"{SITE}/" if slug == "index.html" else f"{SITE}/{slug}"
        priority = "1.0" if slug == "index.html" else "0.8"
        changefreq = "weekly" if slug in ("events.html", "galerie.html") else "monthly"
        sm_urls.append(f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{today}</lastmod>
    <changefreq>{changefreq}</changefreq>
    <priority>{priority}</priority>
  </url>""")
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{chr(10).join(sm_urls)}
</urlset>
"""
    (D / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"  sitemap.xml created ({len(sm_urls)} URLs)")

    # ---- D. robots.txt ----
    print("\n=== robots.txt ===")
    robots = f"""User-agent: *
Allow: /
Disallow: /uploads/
Disallow: /_build.py
Disallow: /nav.js

Sitemap: {SITE}/sitemap.xml
"""
    (D / "robots.txt").write_text(robots, encoding="utf-8")
    print("  robots.txt created")

    print("\nDONE.")

if __name__ == "__main__":
    main()
