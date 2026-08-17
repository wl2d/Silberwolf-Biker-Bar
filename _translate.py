#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bilingual build for Silberwolf Biker Bar.

- Adds DE/EN language switcher to all German pages.
- Creates en/<page>.html for every German page, with translated content.
- Adds hreflang link tags to both versions for SEO.
- Rebuilds sitemap.xml with both German and English URLs.

Place names (Schorfheide, Werbellinsee, Altenhof) stay German — proper nouns.
Postal address stays German.
Dish names stay German (Wolfssteak, Käsespätzle, etc.) but descriptions are translated.
"""
import os, re, glob, json
from pathlib import Path

D    = Path(__file__).resolve().parent
EN   = D / "en"
EN.mkdir(exist_ok=True)
SITE = "https://www.silberwolf-bikerbar.de"

# ============================================================
# Lang switcher snippets
# ============================================================
LANG_SWITCH_DE = lambda page: (
    f'<div class="lang-switch" aria-label="Sprache wählen">'
    f'<span class="current">DE</span>'
    f'<span class="sep">/</span>'
    f'<a href="en/{page}" hreflang="en" aria-label="English version">EN</a>'
    f'</div>'
)
LANG_SWITCH_EN = lambda page: (
    f'<div class="lang-switch" aria-label="Select language">'
    f'<a href="../{page}" hreflang="de" aria-label="Deutsche Version">DE</a>'
    f'<span class="sep">/</span>'
    f'<span class="current">EN</span>'
    f'</div>'
)

# ============================================================
# Comprehensive German -> English replacements
# Longest phrases first to avoid partial matches.
# ============================================================
TRANSLATE = [
    # === META & SEO ===
    ("Silberwolf Biker Bar Altenhof | Weltweit einmalig am Werbellinsee — Restaurant, Events & Zimmer",
     "Silberwolf Biker Bar Altenhof | One of a kind at Lake Werbellin — Restaurant, Events & Rooms"),
    ("Biker Bar, Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee in Altenhof / Schorfheide. Steaks vom Holzkohlegrill, Live-Musik, Custom-Bike-Treffen. Eröffnung 2026 — weltweit einmalig.",
     "Biker bar, restaurant, event barn and rooms right on Lake Werbellin in Altenhof / Schorfheide, Brandenburg. Charcoal-grilled steaks, live music, custom bike meets. Opening 2026 — one of a kind worldwide."),
    ("Weltweit einmalige Werwolf-Biker Bar mit Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee in Altenhof / Schorfheide. Eröffnung 2026.",
     "One-of-a-kind werewolf-themed biker bar with restaurant, event barn and rooms right on Lake Werbellin in Altenhof / Schorfheide. Opening 2026."),
    ("Restaurant & Bar in Altenhof | Steaks, Burger, Whiskey | Silberwolf Biker Bar",
     "Restaurant & Bar in Altenhof | Steaks, Burgers, Whiskey | Silberwolf Biker Bar"),
    ("Deftige Küche am Werbellinsee: Steaks vom Holzkohlegrill, Burger, Märkische Klassiker. Berliner Pilsner vom Fass, 30+ Whiskeys, Brandenburger Schnäpse. Mi–So geöffnet.",
     "Hearty food at Lake Werbellin: charcoal-grilled steaks, burgers, regional classics. Berliner Pilsner on tap, 30+ whiskies, Brandenburg schnapps. Open Wed–Sun."),
    ("Live-Musik & Events am Werbellinsee | Silberwolf Biker Bar",
     "Live Music & Events at Lake Werbellin | Silberwolf Biker Bar"),
    ("Jeden Samstag Live-Band, dazu Bike-Treffen, Whiskey-Tastings und Sommerfeste in Altenhof / Schorfheide. Rockabilly, Blues, Classic Rock direkt am Werbellinsee.",
     "Every Saturday live music, plus bike meets, whiskey tastings and summer parties in Altenhof / Schorfheide. Rockabilly, blues, classic rock right by Lake Werbellin."),
    ("Eventscheune am Werbellinsee | Hochzeit, Geburtstag, Firmenfeier | Silberwolf",
     "Event Barn at Lake Werbellin | Weddings, Birthdays, Corporate | Silberwolf"),
    ("250 m² historische Tennenscheune von 1898 in Altenhof / Schorfheide. Hochzeiten, Geburtstage, Firmenfeiern und Clubtreffen mit eigener Bar, Bühne und Catering. Bis 150 Gäste.",
     "2,690 sq ft historic threshing barn from 1898 in Altenhof / Schorfheide. Weddings, birthdays, corporate events and club meets with on-site bar, stage and catering. Up to 150 guests."),
    ("Zimmer & Übernachtung am Werbellinsee | Biker-Hotel Silberwolf Altenhof",
     "Rooms & Stays at Lake Werbellin | Biker Hotel Silberwolf Altenhof"),
    ("8 individuelle Zimmer ab 65 €/Nacht im Schorfheider Forst. Bike-Garage, Frühstück inklusive, Werkzeug-Ecke. Direkt am Werbellinsee, ideal für Motorradtouren durch Uckermark und Oderbruch.",
     "8 individual rooms from €65/night in the Schorfheide forest. Secure bike garage, breakfast included, tool corner. Right by Lake Werbellin, perfect for motorcycle tours through Uckermark and Oderbruch."),
    ("Galerie | Silberwolf Biker Bar Altenhof am Werbellinsee",
     "Gallery | Silberwolf Biker Bar Altenhof at Lake Werbellin"),
    ("Bilder aus der Silberwolf Biker Bar in Altenhof: Bikes, Gäste, Live-Konzerte, Hochzeiten in der Scheune und Zimmer am Werbellinsee.",
     "Photos from Silberwolf Biker Bar in Altenhof: bikes, guests, live concerts, barn weddings and rooms by Lake Werbellin."),
    ("Kontakt & Anfahrt | Silberwolf Biker Bar Altenhof am Werbellinsee",
     "Contact & Directions | Silberwolf Biker Bar Altenhof at Lake Werbellin"),
    ("Reservierungen, Öffnungszeiten und Anfahrt zur Silberwolf Biker Bar in 16244 Schorfheide / Altenhof. Direkt am Werbellinsee, 10 Min ab A11 Joachimsthal.",
     "Reservations, opening hours and directions to Silberwolf Biker Bar in 16244 Schorfheide / Altenhof. Right by Lake Werbellin, 10 min from A11 Joachimsthal exit."),
    ("Impressum | Silberwolf Biker Bar",                 "Imprint | Silberwolf Biker Bar"),
    ("Anbieterkennzeichnung gemäß § 5 TMG der Fontane Gastro GmbH.",
     "Provider information under § 5 TMG (German Telemedia Act), Fontane Gastro GmbH."),
    ("Datenschutzerklärung | Silberwolf Biker Bar",     "Privacy Policy | Silberwolf Biker Bar"),
    ("Datenschutzhinweise gemäß DSGVO der Silberwolf Biker Bar / Fontane Gastro GmbH.",
     "Privacy information under EU GDPR for Silberwolf Biker Bar / Fontane Gastro GmbH."),
    ("AGB | Silberwolf Biker Bar",                       "Terms & Conditions | Silberwolf Biker Bar"),
    ("Allgemeine Geschäftsbedingungen für Reservierungen, Übernachtungen und Veranstaltungen.",
     "General Terms and Conditions for reservations, stays and events."),

    # === NAV LABELS & CTAs ===
    ("Silberwolf Biker Bar Startseite", "Silberwolf Biker Bar Home"),
    ("Silberwolf Biker Bar Logo",       "Silberwolf Biker Bar Logo"),  # same
    ("aria-label=\"Hauptnavigation\"",  "aria-label=\"Main navigation\""),
    ("aria-label=\"Menü öffnen\"",      "aria-label=\"Open menu\""),
    ("Zum Inhalt",                       "Skip to content"),
    (">Home<",          ">Home<"),
    (">Restaurant<",    ">Restaurant<"),
    (">Events<",        ">Events<"),
    (">Scheune<",       ">Barn<"),
    (">Zimmer<",        ">Rooms<"),
    (">Galerie<",       ">Gallery<"),
    (">Kontakt<",       ">Contact<"),
    (">Reservieren<",   ">Book<"),

    # === FOOTER ===
    ("Biker Bar, Restaurant, Eventscheune und Übernachtungen direkt am Werbellinsee mitten in der Schorfheide. Eröffnet 2026 — weltweit einmalig.",
     "Biker bar, restaurant, event barn and rooms right by Lake Werbellin in the heart of the Schorfheide forest. Opened 2026 — one of a kind worldwide."),
    ("<h5>Besuchen</h5>",  "<h5>Visit</h5>"),
    ("<h5>Kontakt</h5>",   "<h5>Contact</h5>"),
    ("<h5>Geöffnet</h5>",  "<h5>Open</h5>"),
    ("<li><a href=\"restaurant.html\">Restaurant &amp; Bar</a></li>",
     "<li><a href=\"restaurant.html\">Restaurant &amp; Bar</a></li>"),
    ("<li><a href=\"events.html\">Events</a></li>",
     "<li><a href=\"events.html\">Events</a></li>"),
    ("<li><a href=\"scheune.html\">Scheune</a></li>",
     "<li><a href=\"scheune.html\">Barn</a></li>"),
    ("<li><a href=\"zimmer.html\">Zimmer</a></li>",
     "<li><a href=\"zimmer.html\">Rooms</a></li>"),
    ("<li><a href=\"galerie.html\">Galerie</a></li>",
     "<li><a href=\"galerie.html\">Gallery</a></li>"),
    ("Mi – Fr · 17 – 24",  "Wed – Fri · 5 PM – 12 AM"),
    ("Sa · 12 – 02",        "Sat · 12 PM – 2 AM"),
    ("So · 11 – 22",        "Sun · 11 AM – 10 PM"),
    ("Mo &amp; Di · Ruhetag", "Mon &amp; Tue · Closed"),
    ("© 2026 Silberwolf Biker Bar · Fontane Gastro GmbH",
     "© 2026 Silberwolf Biker Bar · Fontane Gastro GmbH"),
    (">Impressum<",   ">Imprint<"),
    (">Datenschutz<", ">Privacy<"),
    (">AGB<",         ">Terms<"),

    # === HERO (Index) ===
    ("Neu eröffnet 2026 · Altenhofer Dorfstraße 13 · 16244 Schorfheide",
     "Newly opened 2026 · Altenhofer Dorfstraße 13 · 16244 Schorfheide"),
    ("Wo der<br>Silberwolf<br><span class=\"accent\">heult.</span>",
     "Where the<br>Silberwolf<br><span class=\"accent\">howls.</span>"),
    ("Biker-Bar, Restaurant, Eventscheune und Übernachtungen — alles unter einem Dach. Deftige Küche, kaltes Bier, ehrliche Musik und ein Stellplatz für dein Bike.",
     "Biker bar, restaurant, event barn and rooms — all under one roof. Hearty food, cold beer, honest music and a parking spot for your bike."),
    ("Tisch reservieren",  "Book a table"),
    ("Events ansehen",     "See events"),

    # === MARQUEE STRIPE ===
    ("<span>Weltweit einmalig</span>",       "<span>One of a kind worldwide</span>"),
    ("<span>Live-Musik jeden Samstag</span>","<span>Live music every Saturday</span>"),
    ("<span>Steaks vom Holzkohlegrill</span>","<span>Charcoal-grilled steaks</span>"),
    ("<span>30+ Whiskeys</span>",            "<span>30+ whiskies</span>"),
    ("<span>Übernachtung ab €65</span>",     "<span>Rooms from €65</span>"),

    # === FOUR PILLARS section ===
    ("Vier Welten, ein Haus",  "Four worlds, one place"),
    ("Mehr als nur<br>eine Bar.", "More than just<br>a bar."),
    ("Ob auf einen Burger und ein Bier, für die ganze Hochzeitsgesellschaft oder zur Übernachtung auf der Tour — der Silberwolf hat Platz für alles.",
     "Whether for a burger and a beer, the whole wedding party or an overnight stop on tour — Silberwolf has room for everything."),
    ("01 · Restaurant &amp; Bar",   "01 · Restaurant &amp; Bar"),
    ("Holz, Stahl &amp; Holzkohle", "Wood, steel &amp; charcoal"),
    ("Steaks, Burger, Schnitzel — dazu Bier vom Fass, Whiskey vom Brett und ein Tresen, an dem niemand alleine sitzt.",
     "Steaks, burgers, schnitzel — plus beer on tap, whiskey from the board and a counter where no one sits alone."),
    ("02 · Events &amp; Live-Musik", "02 · Events &amp; Live Music"),
    ("Laut. Ehrlich. Live.",         "Loud. Honest. Live."),
    ("Rockabilly, Blues, Classic Rock — jeden Samstag eine andere Band. Plus Bike-Treffen und Themenabende.",
     "Rockabilly, blues, classic rock — a different band every Saturday. Plus bike meets and themed nights."),
    ("03 · Die Scheune", "03 · The Barn"),
    ("250 m² für deine Feier", "2,690 sq ft for your event"),
    ("Hochzeiten, Geburtstage, Firmenfeste, Clubtreffen. Rustikal, urig und mit eigener Bar.",
     "Weddings, birthdays, corporate events, club meets. Rustic, characterful, with on-site bar."),
    ("04 · Zimmer", "04 · Rooms"),
    ("Schlaf, wo du gefeiert hast", "Sleep where you partied"),
    ("Acht Zimmer für 1–4 Personen. Sichere Bike-Garage. Frühstück inklusive.",
     "Eight rooms for 1–4 guests. Secure bike garage. Breakfast included."),

    # === EVENTS TEASER (Index) ===
    ("Was als Nächstes los ist", "What's coming up"),
    ("Kommende Events",          "Upcoming events"),
    ("Alle Events",              "All events"),
    ("Samstag · 21:00 · Rockabilly · Eintritt frei",
     "Saturday · 9 PM · Rockabilly · Free admission"),
    ("Samstag · ab 11:00 · Treffen · Live-DJ ab 19:00",
     "Saturday · from 11 AM · Meet · Live DJ from 7 PM"),
    ("Samstag · 21:00 · Blues / Roots · €8",
     "Saturday · 9 PM · Blues / Roots · €8"),
    ("Details", "Details"),

    # === ABOUT (Index) ===
    ("Unsere Geschichte", "Our story"),
    ("Weltweit einmalig.<br>Frisch eröffnet 2026.",
     "One of a kind.<br>Newly opened 2026."),
    ("Eine Werwolf-Biker-Bar mitten in der Schorfheide — so etwas gibt es weltweit kein zweites Mal. Eröffnung 2026, direkt am Werbellinsee. Wir kochen, was satt macht. Wir spielen, was bewegt. Und wir öffnen das Tor für jeden, der mit Respekt durchfährt.",
     "A werewolf-themed biker bar in the heart of the Schorfheide forest — there is no second one like it worldwide. Opening 2026, right by Lake Werbellin. We cook what fills you up. We play what moves you. And our gates open to anyone who rides in with respect."),
    ("Konzept, das es so weltweit nur einmal gibt. Holzkohle statt Gas. Rock statt Hintergrundmusik. Und immer ein Auge auf die Bikes draußen.",
     "A concept that exists nowhere else in the world. Charcoal not gas. Rock not background music. And always an eye on the bikes outside."),
    ("Eröffnung",   "Opening"),
    ("m² Scheune",  "sq m barn"),
    ("Bands / Jahr","Bands / year"),

    # === CTA (Index footer-CTA) ===
    ("Komm vorbei",                "Come visit"),
    ("Reserviere einen Tisch.<br>Oder gleich ein Zimmer.",
     "Book a table.<br>Or just book a room."),
    ("Egal ob Solo-Tour, Gruppenausfahrt oder gemütliches Abendessen — am besten kurz Bescheid geben, dann steht alles bereit.",
     "Whether a solo ride, a group tour or a relaxed dinner — let us know in advance and we'll have everything ready."),
    ("Zimmer buchen", "Book a room"),

    # === SECTION HEADS / EYEBROWS used across pages ===
    ("Restaurant &amp; Bar",  "Restaurant &amp; Bar"),
    ("Essen &amp; Trinken<br><span class=\"accent\">ohne Schnickschnack.</span>",
     "Food &amp; drink<br><span class=\"accent\">no frills.</span>"),
    ("Aus der Küche kommt, was man sich verdient hat: Steaks vom Holzkohlegrill, fette Burger, Schnitzel größer als der Teller. Vom Tresen kommt, was man wirklich braucht.",
     "From the kitchen comes what you've earned: charcoal-grilled steaks, fat burgers, schnitzel bigger than the plate. From the bar comes what you really need."),
    ("Aus der Küche",       "From the kitchen"),
    ("Speisekarte",          "Menu"),
    ("Geöffnet Mi–So. Küche bis 22:00 (Sa bis 23:00). Reservierung empfohlen, besonders am Wochenende.",
     "Open Wed–Sun. Kitchen until 10 PM (Sat until 11 PM). Reservation recommended, especially on weekends."),
    ("Vom Holzkohlegrill", "From the charcoal grill"),
    ("Mit Pfefferbutter, Steakhouse-Pommes und Salat der Saison",
     "With pepper butter, steakhouse fries and seasonal salad"),
    ("Vom Uckermärker Weiderind, dazu Ofenkartoffel mit Sour Cream und Wildkräutersalat",
     "From Uckermark grass-fed beef, with baked potato, sour cream and wild herb salad"),
    ("800 g BBQ-Ribs in Bourbon-Glasur, Maiskolben, Coleslaw, Pommes",
     "800 g BBQ ribs with bourbon glaze, corn on the cob, coleslaw, fries"),
    ("Steak, Bratwurst, Hähnchen, Speckspieß — für die Hungrigen",
     "Steak, bratwurst, chicken, bacon skewer — for the truly hungry"),
    ("Burger &amp; Sandwiches", "Burgers &amp; Sandwiches"),
    ("220 g Beef, Cheddar, Bacon, Röstzwiebeln, BBQ-Sauce, Pommes",
     "220 g beef, cheddar, bacon, fried onions, BBQ sauce, fries"),
    ("8 h geschmortes Pulled Pork, Coleslaw, Jalapeños, Brioche",
     "8 h slow-cooked pulled pork, coleslaw, jalapeños, brioche bun"),
    ("Hausgemachtes Pilz-Patty, Avocado, Caramel-Zwiebeln",
     "Homemade mushroom patty, avocado, caramelised onions"),
    ("Pastrami, Sauerkraut, Schmelzkäse, Russian Dressing, Roggentoast",
     "Pastrami, sauerkraut, melted cheese, Russian dressing, rye toast"),
    ("Märkische Klassiker", "Regional Classics"),
    ("Vom Kalb, mit Bratkartoffeln, Preiselbeeren, Salat",
     "Veal cutlet with fried potatoes, lingonberries, salad"),
    ("Klassisch geschmort, mit Spätzle und Apfel-Rotkohl",
     "Classic braised, with spätzle and apple red cabbage"),
    ("Hausgemacht, mit Bergkäse und Röstzwiebeln",
     "Homemade, with alpine cheese and fried onions"),
    ("Süßes &amp; Kleines", "Sweet &amp; Sides"),
    ("Hausgemacht, mit Vanillesoße oder Eis", "Homemade, with vanilla sauce or ice cream"),
    ("Klassiker mit echtem Brandenburger Kirschwasser",
     "Classic with real Brandenburg cherry brandy"),
    ("Mit Kräuterbutter, frisch aus dem Ofen",
     "With herb butter, fresh from the oven"),
    ("Steakhouse-Cut, hand-cut",  "Steakhouse-cut, hand-cut"),
    ("Hinter dem Tresen",         "Behind the bar"),
    ("Die Bar",                    "The Bar"),
    ("Bier vom Fass, 30+ Whiskeys, regionale Schnäpse und ein Barkeeper, der zuhört, wenn's drauf ankommt.",
     "Beer on tap, 30+ whiskies, regional schnapps and a bartender who listens when it matters."),
    ("Bier vom Fass", "Beer on tap"),
    ("Berliner Pilsner, Schwarzbier vom Neuzeller Klosterbräu, Werder Frucht, Guinness und ein wechselndes Craft Beer aus Brandenburg.",
     "Berliner Pilsner, Schwarzbier from Neuzelle Monastery Brewery, Werder fruit beer, Guinness and a rotating craft beer from Brandenburg."),
    ("Whiskey-Bibliothek", "Whiskey Library"),
    ("Über 30 Whiskeys aus Schottland, Irland, Tennessee und Japan. Frag den Barkeeper — er hat zu jedem eine Geschichte.",
     "Over 30 whiskies from Scotland, Ireland, Tennessee and Japan. Ask the bartender — he has a story for each one."),
    ("Brandenburger Schnäpse", "Brandenburg Schnapps"),
    ("Werderaner Obstbrände, Spreewald-Korn, Kirschwasser, Williams, Zwetschge — alles aus Brandenburger Brennereien. Für danach. Oder davor.",
     "Werder fruit brandies, Spreewald grain, Kirsch, Williams pear, plum — all from Brandenburg distilleries. For after. Or before."),
    ("Hungrig?",                  "Hungry?"),
    ("Sichere dir<br>einen Tisch.","Grab a<br>table."),
    ("Am Wochenende ist der Laden voll. Reservierung lohnt sich — telefonisch, per Mail oder direkt online.",
     "We're packed on weekends. Reservations are worth it — by phone, email or directly online."),

    # === EVENTS PAGE ===
    ("Events &amp; Live-Musik",   "Events &amp; Live Music"),
    ("Laut, ehrlich,<br><span class=\"accent\">live.</span>",
     "Loud, honest,<br><span class=\"accent\">live.</span>"),
    ("Jeden Samstag eine andere Band auf der Bühne. Dazu Bike-Treffen, Themenabende und Sessions, die manchmal erst um vier zu Ende sind.",
     "A different band on stage every Saturday. Plus bike meets, themed nights and sessions that sometimes end at four in the morning."),
    ("Juni · Juli 2026",       "June · July 2026"),
    ("Einlass meistens ab 20:00, Bands ab 21:00. Reservierung wird am Wochenende dringend empfohlen.",
     "Doors usually open at 8 PM, bands from 9 PM. Reservations strongly recommended on weekends."),
    ("Live-Shows",   "Live shows"),
    ("Bike-Treffen", "Bike meets"),
    ("Themenabende", "Themed nights"),
    ("Festivals / Jahr", "Festivals / year"),
    ("Samstag · 21:00 · Rockabilly &amp; Surf · Eintritt frei",
     "Saturday · 9 PM · Rockabilly &amp; Surf · Free admission"),
    ("Samstag · ab 11:00 · Treffen mit BBQ · Live-DJ ab 19:00 · Eintritt frei",
     "Saturday · from 11 AM · Meet with BBQ · Live DJ from 7 PM · Free admission"),
    ("Samstag · 21:00 · Blues / Roots · €8 an der Abendkasse",
     "Saturday · 9 PM · Blues / Roots · €8 at the door"),
    ("Samstag · 21:30 · AC/DC, ZZ Top, Lynyrd Skynyrd Covers · Eintritt frei",
     "Saturday · 9:30 PM · AC/DC, ZZ Top, Lynyrd Skynyrd covers · Free admission"),
    ("Samstag · 19:00 · 6 Whiskeys + Verkostung &amp; Imbiss · €45 · Begrenzte Plätze",
     "Saturday · 7 PM · 6 whiskies + tasting &amp; snacks · €45 · Limited seats"),
    ("Samstag · 20:00 · Bühne frei — Anmeldung vor Ort · Eintritt frei",
     "Saturday · 8 PM · Open stage — sign up on site · Free admission"),
    ("Samstag · ab 14:00 · 3 Bands, Spanferkel, Custom-Bike-Show · €15 inkl. erstes Getränk",
     "Saturday · from 2 PM · 3 bands, hog roast, custom bike show · €15 incl. first drink"),
    ("Samstag · 21:00 · Aus Mannheim, neue Platte · Eintritt frei",
     "Saturday · 9 PM · From Mannheim, new album · Free admission"),
    ("Tisch sichern",   "Book a table"),
    ("Anmelden",        "Sign up"),
    ("Reservieren",      "Book"),
    ("Ticket",           "Ticket"),
    ("Mitmachen",        "Join in"),
    ("Jede Woche",       "Every week"),
    ("Was immer läuft", "What's always on"),
    ("Samstag · Live-Night", "Saturday · Live Night"),
    ("Jeden Samstag eine Band auf der Bühne. Wechselndes Genre, immer ehrlich. Einlass 20:00, los geht's um 21:00.",
     "A band on stage every Saturday. Genre rotates, always honest. Doors at 8 PM, show starts at 9 PM."),
    ("Mittwoch · Stammtisch", "Wednesday · Regulars' Table"),
    ("Bikertreff für die Region. Ab 19:00 an der langen Tafel. Karten, Würfel, Geschichten von letzter Saison.",
     "Biker meet for the region. From 7 PM at the long table. Cards, dice, stories from last season."),
    ("Sonntag · Burger-Tag", "Sunday · Burger Day"),
    ("Alle Burger −20%. Familienfreundlich bis 17:00, danach Sonntagsausklang mit Vinyl-DJ.",
     "All burgers −20%. Family-friendly until 5 PM, then Sunday wind-down with vinyl DJ."),
    ("Verpass nichts", "Don't miss out"),
    ("Bands, Treffen, Specials —<br>einmal pro Monat per Mail.",
     "Bands, meets, specials —<br>once a month by email."),
    ("Newsletter abonnieren", "Subscribe to newsletter"),
    ("Kein Spam. Jederzeit kündbar.", "No spam. Unsubscribe anytime."),

    # === SCHEUNE PAGE ===
    ("Die Scheune · 250 m²", "The Barn · 2,690 sq ft"),
    ("Deine Feier.<br><span class=\"accent\">Unser Holz.</span>",
     "Your event.<br><span class=\"accent\">Our wood.</span>"),
    ("Hochzeit, runder Geburtstag, Firmenevent oder Clubtreffen. Die Silberwolf-Scheune ist 250 m² rustikaler Eventraum mit eigener Bar, Bühne und Catering aus eigener Küche.",
     "Wedding, milestone birthday, corporate event or club meet. The Silberwolf Barn is 2,690 sq ft of rustic event space with on-site bar, stage and in-house catering."),
    ("Was die Scheune kann", "What the barn can do"),
    ("Bis zu 150 Gäste.<br>Garantiert keine Hotelhalle.",
     "Up to 150 guests.<br>Guaranteed not a hotel ballroom."),
    ("Originale Märkische Tennenscheune von 1898, saniert und herausgeputzt — aber nicht totgestylt. Holzbalken, Klinkerwand, dimmbares Licht, professionelle PA. Du bringst die Gäste, wir bringen den Rest.",
     "Original Brandenburg threshing barn from 1898, restored and polished — but not over-styled. Wooden beams, brick wall, dimmable lighting, professional PA. You bring the guests, we bring the rest."),
    ("m² Fläche",   "sq m floor"),
    ("Sitzplätze",  "Seats"),
    ("Stehend",     "Standing"),
    ("Baujahr",     "Built"),
    ("Wofür sie sich eignet", "What it's perfect for"),
    ("Für die großen Anlässe.", "For the big occasions."),
    ("Hochzeiten",  "Weddings"),
    ("Freie Trauung im Garten, Sektempfang auf dem Hof, Hochzeitsessen und Tanz in der Scheune. Bis spät in die Nacht. Auf Wunsch mit Übernachtung für die Gäste.",
     "Outdoor ceremony in the garden, sparkling wine reception in the courtyard, wedding dinner and dancing in the barn. Late into the night. Optional accommodation for guests."),
    ("Geburtstage &amp; Jubiläen", "Birthdays &amp; Anniversaries"),
    ("30er, 40er, 50er, runde Hochzeitstage — egal welche Zahl, wir liefern den Rahmen. Auch als Brunch oder mit Live-Band.",
     "30th, 40th, 50th, milestone anniversaries — whatever the number, we provide the setting. Brunch or live band optional."),
    ("Firmenfeste",   "Corporate Events"),
    ("Weihnachtsfeier, Jubiläum oder Sommerfest. Mit Beamer, Bühne und der Option auf ein „nicht zu steifes“ Format. Auf Wunsch komplette Eventplanung.",
     "Christmas parties, anniversaries or summer events. With projector, stage and the option of a \"not too stiff\" format. Full event planning on request."),
    ("Konzerte &amp; Clubtreffen", "Concerts &amp; Club Meets"),
    ("Motorradclub-Treffen, Vereinsabend, Custom-Bike-Show. Wir sind Biker — wir wissen, was läuft.",
     "Motorcycle club meets, association nights, custom bike shows. We're bikers — we know how it works."),
    ("Tagungen &amp; Workshops", "Meetings &amp; Workshops"),
    ("Ja, auch tagsüber. Tageslicht, WLAN, Whiteboard, Kaffee &amp; Snacks. Bis 60 Personen in U-Form, 120 in Reihen.",
     "Yes, daytime too. Daylight, WiFi, whiteboard, coffee &amp; snacks. Up to 60 people in U-shape, 120 in rows."),
    ("Trauerfeiern", "Memorial Services"),
    ("Würdiger Rahmen für die Trauerkaffee oder die Feier eines Lebens. Auf Wunsch mit Beamer, Musik, Imbiss oder vollem Essen.",
     "A dignified setting for a wake or a celebration of life. Optional projector, music, snacks or full meal."),
    ("Was alles dabei ist", "What's included"),
    ("Ausstattung",         "Facilities"),
    ("Raum &amp; Technik",  "Space &amp; Tech"),
    ("Bar &amp; Service",   "Bar &amp; Service"),
    ("Was es kostet",       "What it costs"),
    ("Pakete",              "Packages"),
    ("Alle Preise als Richtwerte. Wir machen dir nach einem kurzen Gespräch ein klares Festpreis-Angebot.",
     "All prices as guidelines. After a short call we'll send a clear fixed-price quote."),
    ("Halbtags",            "Half-day"),
    ("bis 5 Std.",          "up to 5 hrs"),
    ("Raum inkl. Mobiliar, PA-Anlage, Reinigung. Catering separat. Für Tagungen, Workshops, kleine Feiern.",
     "Space incl. furniture, PA system, cleaning. Catering separate. For meetings, workshops, small parties."),
    ("Abend &amp; Nacht",   "Evening &amp; Night"),
    ("bis 02:00",            "until 2 AM"),
    ("Raum, Bar mit Personal, Bühne, Licht, Beamer. Catering nach Wahl. Für Geburtstage, Firmenfeiern, Konzerte.",
     "Space, staffed bar, stage, lighting, projector. Catering on request. For birthdays, corporate events, concerts."),
    ("Hochzeitspaket",      "Wedding Package"),
    ("gesamter Tag",         "whole day"),
    ("Hof &amp; Scheune, Trauungsplatz, Sektempfang, Menü, Bar bis 03:00. Auf Wunsch mit Zimmern.",
     "Courtyard &amp; barn, ceremony space, sparkling reception, menu, bar until 3 AM. Optional rooms."),
    ("Termin sichern",      "Book a date"),
    ("Schau dir die Scheune<br>einfach an.",
     "Just<br>come see the barn."),
    ("Eine Besichtigung dauert 30 Minuten und kostet nichts. Wir zeigen dir den Raum, hören uns deine Idee an und schicken dir danach ein Angebot.",
     "A site visit takes 30 minutes and costs nothing. We'll show you the space, listen to your idea and send a quote afterwards."),
    ("Besichtigung vereinbaren", "Schedule a visit"),
    ("Bilder ansehen",            "See photos"),

    # === ZIMMER PAGE ===
    ("Zimmer · ab €65 / Nacht", "Rooms · from €65 / night"),
    ("Schlaf, wo du<br><span class=\"accent\">gefeiert hast.</span>",
     "Sleep where you<br><span class=\"accent\">partied.</span>"),
    ("Acht individuelle Zimmer im Haupthaus und im umgebauten Stall. Für 1–4 Personen, alle mit eigenem Bad. Frühstück inklusive. Bike-Garage. Werkzeug, falls's mal klemmt.",
     "Eight individual rooms in the main house and the converted stable. For 1–4 guests, all with private bath. Breakfast included. Bike garage. Tools, just in case."),
    ("Bike-Garage",                   "Bike Garage"),
    ("Abschließbar, videoüberwacht",  "Lockable, CCTV monitored"),
    ("Frühstück",                     "Breakfast"),
    ("Inklusive, ab 7:00",            "Included, from 7 AM"),
    ("Werkzeug-Ecke",                  "Tool Corner"),
    ("Bühne, Drehmoment, Öl",         "Stand, torque wrench, oil"),
    ("Tourenkarten",                   "Tour Maps"),
    ("Schorfheide, Uckermark, Oderbruch", "Schorfheide, Uckermark, Oderbruch"),
    ("8 Zimmer · Eines wird passen",  "8 rooms · One will fit"),
    ("Unsere Zimmer",                  "Our Rooms"),
    ("Alle Zimmer mit eigenem Bad, freiem WLAN, Frühstück inklusive. Stornierung kostenlos bis 48 Stunden vor Anreise.",
     "All rooms with private bath, free WiFi, breakfast included. Free cancellation up to 48 hours before arrival."),
    ("Einzelzimmer · 14 m²",          "Single Room · 150 sq ft"),
    ("/ Nacht inkl. Frühstück",       "/ night incl. breakfast"),
    ("Kompakt, ehrlich, alles drin. Französisches Bett, Dusche, Schreibtisch, kleiner Balkon zum Hof. Perfekt für die Solo-Tour.",
     "Compact, honest, everything you need. French bed, shower, desk, small courtyard balcony. Perfect for a solo ride."),
    ("1 Person",     "1 guest"),
    ("Dusche / WC",  "Shower / WC"),
    ("Balkon",       "Balcony"),
    ("Smart-TV",     "Smart TV"),
    ("Verfügbarkeit prüfen", "Check availability"),
    ("Doppelzimmer · 22 m²",          "Double Room · 237 sq ft"),
    ("/ Nacht für 2 Personen, inkl. Frühstück", "/ night for 2 guests, incl. breakfast"),
    ("Großzügiges Doppelbett (180 × 200), Sitzecke, Bad mit Wanne. Im Obergeschoss des Haupthauses mit Blick auf den Werbellinsee.",
     "Spacious king bed (180 × 200 cm), sitting area, bathroom with tub. Upper floor of the main house with view of Lake Werbellin."),
    ("2 Personen",    "2 guests"),
    ("Bad mit Wanne", "Bath with tub"),
    ("Seeblick",      "Lake view"),
    ("Föhn",          "Hairdryer"),
    ("Minibar",       "Minibar"),
    ("Themenzimmer · 28 m²", "Themed Room · 301 sq ft"),
    ("Unsere Hommage an Amerika. Backsteinwand, Vintage-Plakate, Holzboden, freistehende Wanne. Dazu ein Boxenset von Marshall.",
     "Our homage to America. Brick wall, vintage posters, wooden floor, freestanding bathtub. Plus a Marshall speaker set."),
    ("Freistehende Wanne", "Freestanding tub"),
    ("Marshall Soundbar", "Marshall soundbar"),
    ("Nespresso", "Nespresso"),
    ("Air&nbsp;Cond.", "Air&nbsp;Cond."),
    ("Familienzimmer · 38 m²", "Family Room · 409 sq ft"),
    ("/ Nacht für 4 Personen, inkl. Frühstück", "/ night for 4 guests, incl. breakfast"),
    ("Zwei verbundene Räume mit Doppelbett und zwei Einzelbetten. Großes Bad, eigener Eingang vom Hof, Kühlschrank im Zimmer.",
     "Two connected rooms with double bed and two singles. Large bath, private courtyard entrance, mini-fridge in the room."),
    ("4 Personen", "4 guests"),
    ("2 Räume",     "2 rooms"),
    ("Eigener Eingang", "Private entrance"),
    ("Kühlschrank", "Mini-fridge"),
    ("Babybett auf Anfrage", "Cot on request"),
    ("Suite · 45 m² · 1. Stock Scheune", "Suite · 484 sq ft · 1st floor of the barn"),
    ("Unsere Suite. Loftartig, mit offener Holzdecke, Kaminofen, freistehender Badewanne und einem Whiskyschrank, der bei Anreise gefüllt ist. Frühstück aufs Zimmer auf Wunsch.",
     "Our suite. Loft-style with open timber ceiling, wood-burning stove, freestanding tub and a whiskey cabinet that's stocked on arrival. Breakfast in the room on request."),
    ("Kaminofen", "Wood stove"),
    ("Whisky-Bar im Zimmer", "In-room whiskey bar"),
    ("Frühstück im Zimmer", "Breakfast in room"),
    ("Late Check-Out", "Late check-out"),
    ("Plus 3 weitere Zimmer im umgebauten Stall", "Plus 3 more rooms in the converted stable"),
    ("Für Reisegruppen, Hochzeitsgesellschaften und Bike-Touren. 2er- und 4er-Belegung, Preise auf Anfrage. Bei Bedarf vermieten wir das gesamte Haus exklusiv.",
     "For tour groups, wedding parties and bike tours. Double and quad occupancy, prices on request. Whole-house exclusive rental available."),
    ("Anfrage senden", "Send enquiry"),
    ("Hinweise",        "Notes"),
    ("Gut zu wissen",   "Good to know"),
    ("Check-In / Check-Out", "Check-in / Check-out"),
    ("Check-In ab 15:00, Check-Out bis 11:00. Späte Anreise nach Absprache jederzeit möglich. Schlüssel kann im Safe hinterlegt werden.",
     "Check-in from 3 PM, check-out by 11 AM. Late arrival possible by arrangement. Key can be left in the safe."),
    ("Abschließbare Halle für bis zu 14 Maschinen, videoüberwacht. Schlüssel gegen Pfand. Werkzeug, Öl und Lappen frei zur Verfügung.",
     "Lockable hall for up to 14 bikes, CCTV monitored. Key against deposit. Tools, oil and rags free of charge."),
    ("Hunde",  "Dogs"),
    ("Hunde willkommen, €15 / Nacht. Wassernapf, Decke und ein paar Leckerli stehen bereit. Bitte bei Buchung angeben.",
     "Dogs welcome, €15 / night. Water bowl, blanket and a few treats provided. Please mention at booking."),
    ("Stornierung", "Cancellation"),
    ("Kostenlos bis 48 Stunden vor Anreise. Bei späterer Stornierung berechnen wir 50 % des Übernachtungspreises. Faire Sache.",
     "Free up to 48 hours before arrival. Later cancellations charged at 50% of the room price. Fair deal."),
    ("Anfrage",     "Enquiry"),
    ("Wann kommst du<br>vorbei?",   "When will you<br>come by?"),
    ("Schreib uns einfach Wunschtermin und Personenzahl. Wir melden uns innerhalb von 24 Stunden mit Verfügbarkeit und Festpreis.",
     "Just send us your preferred dates and number of guests. We'll get back to you within 24 hours with availability and fixed price."),
    ("Zimmer anfragen",  "Enquire about a room"),
    ("Direkt anrufen",   "Call directly"),

    # === GALERIE PAGE ===
    ("Galerie",   "Gallery"),
    ("Einblicke.","Inside."),
    ("Bikes, Gäste, Konzerte, Scheune, Zimmer und die langen Nächte dazwischen. Hier ist alles, was vor die Linse passt — und vieles, was eigentlich nicht hätte gefilmt werden sollen.",
     "Bikes, guests, concerts, the barn, rooms and the long nights in between. Everything that fit in front of the lens — and plenty that probably shouldn't have."),
    ("Folge uns",         "Follow us"),
    ("Mehr auf<br>Instagram.", "More on<br>Instagram."),
    ("Frische Bilder von jedem Wochenende, jeden Konzert, jeder Hochzeit. Tag uns mit #silberwolfbikerbar und wir teilen die besten Aufnahmen.",
     "Fresh photos from every weekend, every concert, every wedding. Tag us with #silberwolfbikerbar and we'll share the best shots."),
    # Captions
    ("Samstag Abend · Hof",            "Saturday night · Courtyard"),
    ("Reihe von Motorrädern vor der Silberwolf Biker Bar in Altenhof",
     "Row of motorcycles in front of Silberwolf Biker Bar in Altenhof"),
    ("The Hellrunners · Live",         "The Hellrunners · Live"),
    ("Live-Band auf der Bühne der Scheune", "Live band on the barn stage"),
    ("Custom Show",                     "Custom Show"),
    ("Detailaufnahme eines Custom-Motorrads", "Close-up of a custom motorcycle"),
    ("Silberwolf Burger",               "Silberwolf Burger"),
    ("Burger auf Holzbrett in dunkler Bar", "Burger on a wooden board in a dim bar"),
    ("Whiskey-Bibliothek",              "Whiskey Library"),
    ("Bar mit Whiskey-Flaschen und warmem Licht", "Bar with whiskey bottles and warm lighting"),
    ("Konzertnacht",                    "Concert Night"),
    ("Publikum bei einem Konzert mit Bühnenlicht", "Audience at a concert with stage lights"),
    ("Die Scheune · Hochzeit",          "The Barn · Wedding"),
    ("Innenansicht einer urigen Scheune mit Holzbalken", "Inside view of a rustic barn with wooden beams"),
    ("Zimmer Lone Wolf",                "Lone Wolf Room"),
    ("Gemütliches Zimmer mit Holzbalken und Bett", "Cosy room with wooden beams and bed"),
    ("Wolfssteak",                      "Wolfssteak"),
    ("Steak und Pommes auf dunklem Holzbrett", "Steak and fries on a dark wooden board"),
    ("Hausstrecke",                     "Home Route"),
    ("Schorfheider Waldstraße zum Werbellinsee", "Schorfheide forest road to Lake Werbellin"),
    ("Bier vom Fass im dunklen Glas",   "Beer on tap in a dark glass"),
    ("Suite Alpha",                     "Suite Alpha"),
    ("Suite mit Kaminofen und Holzwand","Suite with wood stove and timber wall"),
    ("Sommerfest · Hof",                "Summer Party · Courtyard"),
    ("Lagerfeuer im Hof mit Gästen",    "Bonfire in the courtyard with guests"),
    ("Sonntag · Vinyl-DJ",              "Sunday · Vinyl DJ"),
    ("Schallplattenspieler mit Vinyl",  "Record player with vinyl"),
    ("Detail · Triumph",                "Detail · Triumph"),
    ("Motorrad-Detail mit Chrom und Leder", "Motorcycle detail with chrome and leather"),

    # === KONTAKT PAGE ===
    ("Kontakt &amp; Anfahrt",  "Contact &amp; Directions"),
    ("Komm vorbei.",            "Come visit."),
    ("Wir sind keine Anlaufstation für E-Mail-Schlachten. Ruf an, wenn's schnell gehen soll. Schreib uns, wenn du Details brauchst. Oder fahr einfach raus — wir sind da.",
     "We're not the place for email marathons. Call if it's urgent. Write if you need details. Or just ride out — we're here."),
    ("Adresse",                 "Address"),
    ("Silberwolf Biker Bar<br>Altenhofer Dorfstraße 13<br>16244 Schorfheide<br>Deutschland",
     "Silberwolf Biker Bar<br>Altenhofer Dorfstraße 13<br>16244 Schorfheide<br>Germany"),
    ("Telefon &amp; Mail",      "Phone &amp; Email"),
    ("Telefon · folgt",          "Phone · coming soon"),
    ('<a href="tel:+4933363523980" style="color:inherit; text-decoration:none;">033363/523 980</a>',
     '<a href="tel:+4933363523980" style="color:inherit; text-decoration:none;">+49 33363 523 980</a>'),
    ('<a href="tel:+4933363523980">033363/523 980</a>',
     '<a href="tel:+4933363523980">+49 33363 523 980</a>'),
    ('<a href="tel:+4933363523980" class="btn btn--ghost btn--lg">033363/523 980</a>',
     '<a href="tel:+4933363523980" class="btn btn--ghost btn--lg">+49 33363 523 980</a>'),
    ("Telefon: <a href=\"tel:+4933363523980\" style=\"color:var(--accent);\">033363/523 980</a>",
     "Phone: <a href=\"tel:+4933363523980\" style=\"color:var(--accent);\">+49 33363 523 980</a>"),
    ("· für Scheune",            "· for barn enquiries"),
    ("Geöffnet",                 "Open"),
    # Day-name codes — ONLY match the exact span pattern in the hours table
    ('>Mo</span>', '>Mon</span>'),
    ('>Di</span>', '>Tue</span>'),
    ('>Mi</span>', '>Wed</span>'),
    ('>Do</span>', '>Thu</span>'),
    ('>Fr</span>', '>Fri</span>'),
    ('>Sa</span>', '>Sat</span>'),
    ('>So</span>', '>Sun</span>'),
    ("Ruhetag",                  "Closed"),
    ("Folge uns",                "Follow us"),
    ("So findest du uns",        "How to find us"),
    ("Mitten in der Schorfheide —<br>am Werbellinsee.",
     "In the Schorfheide forest —<br>by Lake Werbellin."),
    ("10 Minuten von der A11 (Ausfahrt Joachimsthal), 60 Minuten von Berlin, 20 Minuten von Eberswalde. Direkter Anschluss an die schönsten Touren rund um Werbellinsee, Schorfheide und Uckermark.",
     "10 minutes from the A11 (Joachimsthal exit), 60 minutes from Berlin, 20 minutes from Eberswalde. Direct access to the best tours around Lake Werbellin, the Schorfheide and Uckermark."),
    ("Mit dem Bike / Auto",     "By Bike / Car"),
    ("A11 Ausfahrt Joachimsthal → B198 Richtung Altenhof am Werbellinsee. Im Ort die Altenhofer Dorfstraße bis Hausnummer 13. Eigene Parkplätze und überdachte Bike-Stellfläche direkt am Haus.",
     "A11 Joachimsthal exit → B198 toward Altenhof on Lake Werbellin. In the village, take Altenhofer Dorfstraße to number 13. Own parking and covered bike area right at the house."),
    ("Öffentlich",               "Public Transport"),
    ("Regionalbahn RE3 bis Eberswalde Hauptbahnhof, dann Bus 917 Richtung Altenhof, Haltestelle „Altenhof Dorf“ — 2 Minuten zu Fuß. Werktags stündlich, am Wochenende alle 2 Std.",
     "Regional train RE3 to Eberswalde main station, then bus 917 toward Altenhof, stop \"Altenhof Dorf\" — 2 minutes on foot. Hourly on weekdays, every 2 hours on weekends."),
    ("Per Taxi",                 "By Taxi"),
    ("Wir rufen dir gerne ein Taxi nach dem Abend. Lokales Taxi-Unternehmen direkt vor Ort, auch nachts erreichbar.",
     "We're happy to call a taxi for you at the end of the evening. Local company, reachable at night too."),
    ("In Google Maps öffnen",    "Open in Google Maps"),
    ("Reservierungen",           "Reservations"),  # plural first
    ("Reservierung",             "Reservation"),
    ("Tisch, Scheune<br>oder Zimmer?", "Table, barn<br>or room?"),
    ("Schreib uns kurz, worum es geht. Wir melden uns innerhalb von 24 Stunden zurück — bei dringenden Anfragen bitte direkt anrufen.",
     "Send us a short note about what you need. We'll get back to you within 24 hours — for urgent requests please call directly."),
    ("Direkt erreichbar",        "Reach us directly"),
    ("Mi–So ab 11:00. Außerhalb gerne Mailbox — wir hören sie ab.",
     "Wed–Sun from 11 AM. Outside those hours, voicemail — we listen to it."),
    ("Worum geht's?",            "What's it about?"),
    ("Bitte wählen",             "Please choose"),
    ("Tisch im Restaurant",      "Restaurant table"),
    ("Event-Anfrage (Scheune)",  "Event enquiry (barn)"),
    ("Zimmer-Anfrage",           "Room enquiry"),
    ("Bike-Gruppe / Tour",       "Bike group / tour"),
    ("Sonstige Anfrage",         "Other enquiry"),
    ("Name",                      "Name"),
    ("Telefon",                   "Phone"),
    ("E-Mail",                    "Email"),
    ("Wunschtermin",              "Preferred date"),
    ("Personen",                  "Guests"),
    ("Nachricht",                 "Message"),
    ("Sonderwünsche, Allergien, Uhrzeit, Bike-Stellplatz nötig …",
     "Special requests, allergies, time, bike parking needed …"),
    ("Anfrage senden",            "Send enquiry"),
    ("Wir melden uns innerhalb 24 Std. zurück.", "We'll get back to you within 24 hours."),
    ("Schnelle Antworten",        "Quick answers"),
    ("Häufige Fragen",            "FAQ"),
    ("Muss ich reservieren?",      "Do I need to reserve?"),
    ("Unter der Woche selten nötig. Am Wochenende und an Konzertabenden dringend empfohlen — sonst kann's gerne mal voll werden.",
     "Rarely needed during the week. Strongly recommended on weekends and concert nights — otherwise it can get packed."),
    ("Sind Hunde erlaubt?",        "Are dogs allowed?"),
    ("Im Restaurant ja, in der Scheune nach Absprache, in den Zimmern €15 / Nacht extra. Wassernapf steht bereit.",
     "Yes in the restaurant, by arrangement in the barn, €15 / night extra in rooms. Water bowl provided."),
    ("Kann ich mein Bike sicher abstellen?", "Can I park my bike safely?"),
    ("Auf dem Hof ist Platz für 30 Bikes mit Sicht zum Tresen. Für Übernachtungsgäste gibt's zusätzlich eine abschließbare, videoüberwachte Garage.",
     "The courtyard has room for 30 bikes within sight of the bar. Overnight guests also get a lockable CCTV-monitored garage."),
    ("Kosten Konzerte Eintritt?",  "Do concerts cost admission?"),
    ("Die meisten Bands spielen ohne Eintritt. Bei größeren Acts oder Themenabenden 5 – 15 €. Steht jeweils im Event-Detail.",
     "Most bands play with no admission. For bigger acts or themed nights 5 – 15 €. Stated in each event's details."),
    ("Gibt es vegetarische / vegane Optionen?", "Vegetarian / vegan options?"),
    ("Ja. Vegetarisch immer auf der Karte (Burger, Käsespätzle, Salate). Vegan auf Anfrage — die Küche freut sich, wenn sie's vorher weiß.",
     "Yes. Vegetarian always on the menu (burgers, Käsespätzle, salads). Vegan on request — the kitchen appreciates a heads-up."),
    ("Familien willkommen?",       "Families welcome?"),
    ("Tagsüber und früh am Abend absolut. Spätabends wird's für die Kleinen vielleicht zu laut. Familienzimmer und Kinderkarte vorhanden.",
     "Absolutely, daytime and early evening. Late at night it may get too loud for kids. Family room and kids' menu available."),

    # === MISC ===
    ("Eyebrow"," eyebrow"),   # placeholder, no-op
]

# Legal pages: simplified English summary at top, then keep German text
LEGAL_EN_NOTICE_IMPRINT = """      <div class="info-block" style="margin-bottom:32px; border-left-color: var(--chrome);">
        <h4>English summary</h4>
        <p>Below is the legally required imprint under German telemedia law (§ 5 TMG). The information is provided in German, the binding legal language of the company.</p>
      </div>
"""
LEGAL_EN_NOTICE_PRIVACY = """      <div class="info-block" style="margin-bottom:32px; border-left-color: var(--chrome);">
        <h4>English summary</h4>
        <p>This privacy policy is provided in German to comply with EU GDPR requirements applicable to a German-based company. Key points: We only collect data you actively submit (contact form, reservation enquiries). We do not share data with third parties without your consent. You have the right to access, correct, delete or restrict the processing of your data — contact <a href="mailto:info@silberwolf-bikerbar.de" style="color:var(--accent);">info@silberwolf-bikerbar.de</a>.</p>
      </div>
"""
LEGAL_EN_NOTICE_TERMS = """      <div class="info-block" style="margin-bottom:32px; border-left-color: var(--chrome);">
        <h4>English summary</h4>
        <p>These terms apply to all restaurant reservations, room bookings and event-barn rentals. Key points: free cancellation of restaurant tables up to 24 hours in advance, of room bookings up to 48 hours, of barn events up to 90 days (graduated fees beyond that). House rules: no smoking indoors, no outside food or drinks, motorcycles only in designated areas, full venue use at own risk. The German version is the binding legal text.</p>
      </div>
"""

# ============================================================
# HELPERS
# ============================================================
def inject_lang_switch_de(html, slug):
    """Insert DE/EN switcher before .nav__cta in German pages."""
    switcher = LANG_SWITCH_DE(slug)
    if 'class="lang-switch"' in html:
        return html
    # Insert just before <a ... class="nav__cta">
    html = re.sub(
        r'(\s*<a [^>]*class="nav__cta"[^>]*>)',
        lambda m: f'\n    {switcher}{m.group(1)}',
        html, count=1
    )
    return html

def inject_lang_switch_en(html, slug):
    switcher = LANG_SWITCH_EN(slug)
    if 'class="lang-switch"' in html:
        return html
    html = re.sub(
        r'(\s*<a [^>]*class="nav__cta"[^>]*>)',
        lambda m: f'\n    {switcher}{m.group(1)}',
        html, count=1
    )
    return html

def add_hreflang_de(html, slug):
    """Add hreflang link to German version pointing at /en/<slug>."""
    canonical_de = f"{SITE}/" if slug == "index.html" else f"{SITE}/{slug}"
    canonical_en = f"{SITE}/en/{slug}"
    if 'hreflang="en"' in html and 'rel="alternate"' in html:
        return html
    tags = (
        f'<link rel="alternate" hreflang="de" href="{canonical_de}">\n'
        f'<link rel="alternate" hreflang="en" href="{canonical_en}">\n'
        f'<link rel="alternate" hreflang="x-default" href="{canonical_de}">\n'
    )
    return html.replace('<link rel="canonical"', tags + '<link rel="canonical"', 1)

def translate_for_en(html, slug):
    """Apply all German -> English text replacements and structural updates for EN page."""
    # 1) lang attribute
    html = html.replace('<html lang="de">', '<html lang="en">', 1)
    # 2) canonical + og:url + base path → /en/<slug>
    canonical_en = f"{SITE}/en/{slug}"
    canonical_de = f"{SITE}/" if slug == "index.html" else f"{SITE}/{slug}"
    html = re.sub(r'<link rel="canonical" href="[^"]*">',
                  f'<link rel="canonical" href="{canonical_en}">', html, count=1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">',
                  f'<meta property="og:url" content="{canonical_en}">', html, count=1)
    html = html.replace('"og:locale" content="de_DE"', '"og:locale" content="en_GB"')

    # JSON-LD URL stays as root site URL — that's fine
    # Add hreflang to EN page too
    if 'rel="alternate" hreflang' not in html:
        tags = (
            f'<link rel="alternate" hreflang="de" href="{canonical_de}">\n'
            f'<link rel="alternate" hreflang="en" href="{canonical_en}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{canonical_de}">\n'
        )
        html = html.replace('<link rel="canonical"', tags + '<link rel="canonical"', 1)

    # Logo + CSS path: ../<file>
    html = html.replace('href="styles.css"', 'href="../styles.css"')
    html = html.replace('src="nav.js"', 'src="../nav.js"')
    html = html.replace('src="logo.svg"', 'src="../logo.svg"')
    html = html.replace('href="logo.svg"', 'href="../logo.svg"')

    # 3) Internal links: keep relative (events.html points to ./events.html within /en/)
    #    But ALL "index.html" in <a> need to stay relative — they already are.

    # 4) Inject EN lang switcher
    html = inject_lang_switch_en(html, slug)

    # 5) Translation pass
    for old, new in TRANSLATE:
        html = html.replace(old, new)

    # 6) Insert English notices on legal pages (after h1 / lead section)
    if slug == "impressum.html":
        html = html.replace(
            '<div class="container" style="max-width:780px;">\n\n      <div class="info-block"',
            '<div class="container" style="max-width:780px;">\n\n' + LEGAL_EN_NOTICE_IMPRINT + '\n      <div class="info-block"',
            1)
    elif slug == "datenschutz.html":
        html = html.replace(
            '<div class="container" style="max-width:780px;">\n\n      <div class="info-block"',
            '<div class="container" style="max-width:780px;">\n\n' + LEGAL_EN_NOTICE_PRIVACY + '\n      <div class="info-block"',
            1)
    elif slug == "agb.html":
        html = html.replace(
            '<div class="container" style="max-width:780px;">\n\n      <div class="info-block"',
            '<div class="container" style="max-width:780px;">\n\n' + LEGAL_EN_NOTICE_TERMS + '\n      <div class="info-block"',
            1)
    return html

# ============================================================
# MAIN
# ============================================================
def main():
    pages = sorted([p.name for p in D.glob("*.html")])
    print(f"Pages to process: {len(pages)}")

    # --- A. Update all German pages: add lang switcher + hreflang ---
    print("\n=== Updating German pages ===")
    for slug in pages:
        path = D / slug
        html = path.read_text(encoding='utf-8')
        orig = html
        html = inject_lang_switch_de(html, slug)
        html = add_hreflang_de(html, slug)
        if html != orig:
            path.write_text(html, encoding='utf-8')
            print(f"  ✓ {slug}")

    # --- B. Build English pages in /en/ ---
    print("\n=== Building English pages ===")
    for slug in pages:
        de_html = (D / slug).read_text(encoding='utf-8')
        en_html = translate_for_en(de_html, slug)
        (EN / slug).write_text(en_html, encoding='utf-8')
        print(f"  ✓ en/{slug}")

    # --- C. Rebuild sitemap.xml with both languages and hreflang ---
    print("\n=== Rebuilding sitemap.xml ===")
    NOINDEX = {"impressum.html", "datenschutz.html", "agb.html"}
    today = "2026-05-26"
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for slug in pages:
        if slug in NOINDEX:
            continue
        de_url = f"{SITE}/" if slug == "index.html" else f"{SITE}/{slug}"
        en_url = f"{SITE}/en/{slug}"
        pr = "1.0" if slug == "index.html" else "0.8"
        cf = "weekly" if slug in ("events.html", "galerie.html") else "monthly"
        for loc, lang in [(de_url, "de"), (en_url, "en")]:
            sm.append(f'  <url>')
            sm.append(f'    <loc>{loc}</loc>')
            sm.append(f'    <lastmod>{today}</lastmod>')
            sm.append(f'    <changefreq>{cf}</changefreq>')
            sm.append(f'    <priority>{pr}</priority>')
            sm.append(f'    <xhtml:link rel="alternate" hreflang="de" href="{de_url}"/>')
            sm.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{en_url}"/>')
            sm.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{de_url}"/>')
            sm.append(f'  </url>')
    sm.append('</urlset>')
    (D / "sitemap.xml").write_text('\n'.join(sm), encoding='utf-8')
    print(f"  ✓ sitemap.xml: {len(pages)-len(NOINDEX)} pages × 2 languages = {(len(pages)-len(NOINDEX))*2} URLs")

    print("\nDONE.")

if __name__ == "__main__":
    main()
