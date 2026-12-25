"""Write the landing pages (play/site/index.html, sv.html, en.html) from one template.

    python scripts/build-site.py

Edit the facts here, in all three languages at once, and update CHECKED. Every
test fact must have an official source (Migri or a ministry) in SOURCES. Run build-site-assets.py first
if the Play graphics changed.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "play" / "site"
BASE = "https://kansalaistreeni.vercel.app"
PLAY = "https://play.google.com/store/apps/details?id=fi.kansalaistreeni"
GITHUB = "https://github.com/Dimmu141/kansalaistreeni"
EMAIL = "dmitry.gurbanov@protonmail.com"
CHECKED = {"fi": "25.12.2026", "sv": "25.12.2026", "en": "25 December 2026"}
PAGES = {"fi": ("index.html", "/"), "sv": ("sv.html", "/sv"), "en": ("en.html", "/en")}
LANG_NAMES = {"fi": "Suomi", "sv": "Svenska", "en": "English"}
SUPPORT_LANGUAGES = ["English", "Русский", "العربية", "فارسی", "Soomaali", "Українська", "Türkçe", "ไทย", "Eesti"]

MIGRI_FI = "https://migri.fi/tietoa-suomen-kansalaisuudesta"
MIGRI_SV = "https://migri.fi/sv/information-om-finskt-medborgarskap"
MIGRI_EN = "https://migri.fi/en/information-on-finnish-citizenship"
# The fee is set for 2027 only (SM/2026/107, in force 1 Jan - 31 Dec 2027). The question count is from
# the draft decree out for comment until January 2027; reword it when the final decree is issued.
FEE = "https://valtioneuvosto.fi/%s-/1410869/%s"
DRAFT = "https://uusi.lausuntopalvelu.fi/%s/proposals/2b5ad5e0-2294-4d42-a62d-a88f4f579313"
# Migri relaunched its website in December 2026; the old FAQ URLs (ukk-suomen-kansalaisuus,
# en/faq-finnish-citizenship) now return 404. Only the Finnish page states the 70 % pass mark.
SOURCES = {
    "fi": [("Maahanmuuttovirasto: Tietoa Suomen kansalaisuudesta", MIGRI_FI),
           ("Maahanmuuttovirasto: asiakastiedote 9.10.2026", "https://migri.fi/-/ajankohtaista-tietoa-kansalaisuuslain-muutoksesta-kansalaisuuskokeen-oppimateriaalit-julkaistaan-vuodenvaihteessa"),
           ("Sisäministeriö: Maahanmuuttoviraston maksut 2027 (21.12.2026)", FEE % ("", "maahanmuuttoviraston-maksuihin-muutoksia-vuonna-2027")),
           ("Sisäministeriö: asetusluonnos kansalaisuuskokeesta, lausuntopyyntö", DRAFT % "fi")],
    "sv": [("Migrationsverket: Information om finskt medborgarskap", MIGRI_SV),
           ("Migrationsverket: Medborgarskapslagen ändras 1.1.2027 (17.6.2026)", "https://migri.fi/sv/-/medborgarskapslagen-andras-1.1.2027-finland-infor-ett-medborgarskapsprov"),
           ("Gränsen 70 %: Migrationsverkets sida på finska", MIGRI_FI),
           ("Inrikesministeriet: Migrationsverkets avgifter 2027 (21.12.2026)", FEE % ("sv/", "migrationsverkets-avgifter-andras-2027")),
           ("Inrikesministeriet: utkast till förordning om medborgarskapsprov, begäran om utlåtande", DRAFT % "sv")],
    "en": [("Finnish Immigration Service: Information on Finnish citizenship", MIGRI_EN),
           ("Finnish Immigration Service: customer bulletin, 9 October 2026", "https://migri.fi/en/-/up-to-date-information-on-amendments-to-citizenship-act-learning-material-for-citizenship-test-to-be-published-at-turn-of-the-year"),
           ("The 70 % pass mark: Migri's page in Finnish", MIGRI_FI),
           ("Ministry of the Interior: Finnish Immigration Service fees in 2027 (21 December 2026)", FEE % ("en/", "fees-charged-by-the-finnish-immigration-service-to-change-in-2027")),
           ("Ministry of the Interior: draft decree on the citizenship test, request for comments (in Finnish)", DRAFT % "en")],
}

T = {
    "fi": {
        "title": "Kansalaisuuskoe – harjoittele suomeksi tai ruotsiksi | Kansalaistreeni",
        "description": "Harjoittele Suomen kansalaisuuskoetta varten: 200 kysymystä suomeksi ja ruotsiksi, oppitunnit, harjoituskoe ja selitykset yhdeksällä tukikielellä. Maksuton, ei mainoksia.",
        "skip": "Siirry sisältöön",
        "eyebrow": "Kansalaisuuskoe 2027",
        "h1": "Harjoittele kansalaisuuskoetta varten",
        "lead": "Kansalaistreeni on Android-sovellus, jolla opit suomalaisen yhteiskunnan perustiedot: demokratian, perusoikeudet, lait, historian ja kulttuurin. Harjoittelet suomeksi tai ruotsiksi, kuten kokeessa.",
        "pills": ["Maksuton", "Ei mainoksia", "Toimii ilman verkkoa"],
        "cta": "Lataa Google Playsta",
        "cta_note": "Android 8 tai uudempi. Sovellusta ei ole iPhonelle.",
        "hero_alt": "Sovelluksen aloitusnäkymä: aiheet ja edistyminen",
        "disclaimer_title": "Epävirallinen sovellus",
        "disclaimer": "Kansalaistreeni on yksityisen kehittäjän tekemä harjoitussovellus. Se ei ole Maahanmuuttoviraston palvelu, eivätkä sen kysymykset ole kansalaisuuskokeen oikeita kysymyksiä.",
        "features_h": "Mitä sovelluksessa on",
        "features": [
            ("200 kysymystä kahdella kielellä", "Samat 200 kysymystä suomeksi ja ruotsiksi, 25 kuhunkin kahdeksaan aiheeseen."),
            ("Lyhyet oppitunnit", "Jokaisessa aiheessa on lyhyt luettava osio ennen kysymyksiä."),
            ("Selitys joka vastaukseen", "Näet, miksi vastaus on oikein, tarvittaessa selkosuomeksi, ja tärkeimmät sanat."),
            ("Harjoituskoe", "20, 30 tai 40 monivalintakysymystä sekaisin kaikista aiheista, halutessasi aikarajalla."),
            ("Kertaus oikeaan aikaan", "Sovellus muistaa virheesi ja kysyy ne uudelleen. Päivittäinen muistutus ja ääneen luku, jos haluat."),
            ("Yksityinen", "Ei kirjautumista, ei mainoksia eikä seurantaa. Kaikki tiedot pysyvät puhelimessasi."),
        ],
        "shots_h": "Kuvia sovelluksesta",
        "shots": ["Oppimispolku aiheittain", "Selitys vastauksen jälkeen", "Harjoituskoe", "Tulokset"],
        "langs_h": "Selitykset omalla kielelläsi",
        "langs_p": "Kysymykset ovat aina suomeksi tai ruotsiksi, kuten kokeessa. Selitykset, sanat ja valikot voit lukea myös näillä kielillä:",
        "langs_note": "Englanninkieliset selitykset on kirjoitettu sovellusta varten ja venäjänkieliset on tarkistanut ihminen. Muut ovat konekäännöksiä, ja sovellus kertoo sen.",
        "facts_h": "Mitä kansalaisuuskokeesta tiedetään",
        "checked": "Maahanmuuttoviraston ja sisäministeriön mukaan, tarkistettu {date}. Tarkista ajantasainen tieto aina Maahanmuuttovirastolta.",
        "facts": [
            ("Kenen pitää tehdä koe", "18–64-vuotiaiden, jotka hakevat Suomen kansalaisuutta hakemuksella 1.3.2027 tai myöhemmin. Suomessa suoritettu suomen- tai ruotsinkielinen ylioppilastutkinto tai korkeakoulututkinto käy kokeen sijaan."),
            ("Millainen koe on", "Monivalintakoe tietokoneella koetilaisuudessa, suomeksi tai ruotsiksi. Hyväksyttyyn suoritukseen tarvitaan 70 % oikeita vastauksia. Hyväksytty tulos ei vanhene."),
            ("Missä ja milloin", "Kokeita järjestetään 6–10 kertaa vuodessa, ensimmäiset keväällä 2027. Vuonna 2027 koepaikkakunnat ovat pääkaupunkiseutu, Tampere, Turku, Oulu, Kuopio, Vaasa ja Rovaniemi."),
            ("Oppimateriaali", "Helsingin yliopisto laatii kokeen oppimateriaalin ja kysymykset. Maahanmuuttovirasto julkaisee materiaalin, koepäivät ja ilmoittautumisohjeet viimeistään vuodenvaihteessa 2026/2027.|Ei vielä julkaistu"),
            ("Hinta ja kysymysmäärä", "Koe maksaa 310 euroa vuonna 2027, ja jokainen suorituskerta on maksullinen. Asetusluonnoksen mukaan kokeessa on 20–40 kysymystä. Määrä vahvistuu, kun lopullinen asetus annetaan."),
        ],
        "update": "Sovellus päivitetään virallisen oppimateriaalin mukaiseksi, kun materiaali julkaistaan.",
        "sources": "Lähteet",
        "privacy": "Tietosuoja",
        "feedback": "Palaute",
        "code": "Lähdekoodi (GitHub)",
        "footer": "Kansalaistreeni on epävirallinen, eikä se ole Maahanmuuttoviraston palvelu.",
        "play_hl": "fi",
    },
    "sv": {
        "title": "Medborgarskapsprov – öva på finska eller svenska | Kansalaistreeni",
        "description": "Öva inför det finländska medborgarskapsprovet: 200 frågor på svenska och finska, lektioner, övningsprov och förklaringar på nio stödspråk. Gratis och utan reklam.",
        "skip": "Hoppa till innehållet",
        "eyebrow": "Medborgarskapsprovet 2027",
        "h1": "Öva inför medborgarskapsprovet",
        "lead": "Kansalaistreeni är en Android-app där du lär dig grunderna om det finländska samhället: demokrati, grundläggande rättigheter, lagar, historia och kultur. Du övar på svenska eller finska, precis som i provet.",
        "pills": ["Gratis", "Ingen reklam", "Fungerar utan nätet"],
        "cta": "Hämta på Google Play",
        "cta_note": "Android 8 eller nyare. Appen finns inte för iPhone.",
        "hero_alt": "Appens startvy: ämnen och framsteg",
        "disclaimer_title": "Inofficiell app",
        "disclaimer": "Kansalaistreeni är en övningsapp gjord av en privat utvecklare. Den är inte en tjänst från Migrationsverket, och frågorna är inte medborgarskapsprovets riktiga frågor.",
        "features_h": "Det här finns i appen",
        "features": [
            ("200 frågor på två språk", "Samma 200 frågor på svenska och finska, 25 för vart och ett av åtta ämnen."),
            ("Korta lektioner", "Varje ämne har en kort text att läsa innan frågorna."),
            ("Förklaring till varje svar", "Du ser varför svaret är rätt och de viktigaste orden."),
            ("Övningsprov", "20, 30 eller 40 flervalsfrågor från alla ämnen, med tidsgräns om du vill."),
            ("Repetition i rätt tid", "Appen minns dina fel och frågar dem igen. Daglig påminnelse och uppläsning om du vill."),
            ("Privat", "Ingen inloggning, ingen reklam och ingen spårning. Allt stannar i din telefon."),
        ],
        "shots_h": "Bilder från appen",
        "shots": ["Lärstig ämne för ämne", "Förklaring efter svaret", "Övningsprov", "Resultat"],
        "langs_h": "Förklaringar på ditt språk",
        "langs_p": "Frågorna är alltid på svenska eller finska, precis som i provet. Förklaringar, ord och menyer kan du läsa även på de här språken:",
        "langs_note": "De engelska förklaringarna är skrivna för appen och de ryska är granskade av en människa. De andra är maskinöversättningar, och appen säger det.",
        "facts_h": "Det här vet man om medborgarskapsprovet",
        "checked": "Enligt Migrationsverket och inrikesministeriet, kontrollerat {date}. Kontrollera alltid aktuell information hos Migrationsverket.",
        "facts": [
            ("Vem ska göra provet", "Personer i åldern 18–64 som ansöker om finskt medborgarskap genom ansökan 1.3.2027 eller senare. En finsk- eller svenskspråkig studentexamen eller högskoleexamen som avlagts i Finland räcker i stället för provet."),
            ("Hur provet ser ut", "Ett flervalsprov på dator vid ett provtillfälle, på finska eller svenska. För godkänt krävs 70 % rätta svar. Ett godkänt resultat gäller utan tidsgräns."),
            ("Var och när", "Prov ordnas 6–10 gånger om året, de första våren 2027. År 2027 ordnas prov i huvudstadsregionen, Tammerfors, Åbo, Uleåborg, Kuopio, Vasa och Rovaniemi."),
            ("Läromedel", "Helsingfors universitet skriver provets läromedel och frågor. Migrationsverket publicerar läromedlet, provdagarna och anvisningar om anmälan senast vid årsskiftet 2026/2027.|Inte publicerat än"),
            ("Avgift och antal frågor", "Provet kostar 310 euro år 2027, och varje försök är avgiftsbelagt. Enligt ett utkast till förordning har provet 20–40 frågor. Antalet bekräftas när den slutliga förordningen utfärdas."),
        ],
        "update": "Appen uppdateras enligt det officiella läromedlet när det har publicerats.",
        "sources": "Källor",
        "privacy": "Integritetspolicy",
        "feedback": "Respons",
        "code": "Källkod (GitHub)",
        "footer": "Kansalaistreeni är inofficiell och inte en tjänst från Migrationsverket.",
        "play_hl": "sv",
    },
    "en": {
        "title": "Finnish Citizenship Test Practice (kansalaisuuskoe) | Kansalaistreeni",
        "description": "Practise for the Finnish citizenship test: 200 questions in Finnish and Swedish, short lessons, a mock exam and explanations in nine support languages. Free, no ads.",
        "skip": "Skip to content",
        "eyebrow": "Finnish citizenship test 2027",
        "h1": "Practise for the Finnish citizenship test",
        "lead": "Kansalaistreeni is an Android app for learning the basics of Finnish society: democracy, fundamental rights, laws, history and culture. You practise in Finnish or Swedish, as in the test, with explanations in your own language.",
        "pills": ["Free", "No ads", "Works offline"],
        "cta": "Get it on Google Play",
        "cta_note": "Android 8 or newer. There is no iPhone version.",
        "hero_alt": "The app's home screen: topics and progress",
        "disclaimer_title": "Unofficial app",
        "disclaimer": "Kansalaistreeni is a practice app made by a private developer. It is not a service of the Finnish Immigration Service (Migri), and its questions are not the real test questions.",
        "features_h": "What's in the app",
        "features": [
            ("200 questions in two languages", "The same 200 questions in Finnish and Swedish, 25 for each of eight topics."),
            ("Short lessons", "Each topic starts with a short text to read before the questions."),
            ("An explanation for every answer", "See why the answer is right, in easy Finnish if you like, with the key words."),
            ("Mock exam", "20, 30 or 40 multiple-choice questions from all topics, with an optional time limit."),
            ("Review at the right time", "The app remembers your mistakes and asks them again. Daily reminder and read-aloud if you want them."),
            ("Private", "No sign-in, no ads and no tracking. Everything stays on your phone."),
        ],
        "shots_h": "Screenshots",
        "shots": ["Learning path by topic", "Explanation after answering", "Mock exam", "Results"],
        "langs_h": "Explanations in your language",
        "langs_p": "Questions are always in Finnish or Swedish, as in the test. You can read the explanations, key words and menus in these languages too:",
        "langs_note": "The English explanations are written for the app and the Russian ones are checked by a person. The others are machine translations, and the app says so.",
        "facts_h": "What is known about the citizenship test",
        "checked": "According to the Finnish Immigration Service (Migri) and the Ministry of the Interior, checked {date}. Always check the current information with Migri.",
        "facts": [
            ("Who must take it", "People aged 18–64 who apply for Finnish citizenship by application on or after 1 March 2027. A Finnish- or Swedish-language matriculation examination or higher education degree completed in Finland counts instead of the test."),
            ("What the test is like", "A multiple-choice test on a computer at a test session, in Finnish or Swedish. You need 70 % correct answers to pass. A pass does not expire."),
            ("Where and when", "Tests are held 6–10 times a year, the first in spring 2027. In 2027 they are held in the Helsinki capital region, Tampere, Turku, Oulu, Kuopio, Vaasa and Rovaniemi."),
            ("Study material", "The University of Helsinki writes the study material and the questions. Migri will publish the material, the test dates and how to register by the turn of the year 2026/2027 at the latest.|Not published yet"),
            ("Fee and number of questions", "The test costs €310 in 2027, and you pay for each attempt. Under a draft decree, the test has 20–40 questions. The number will be confirmed when the final decree is issued."),
        ],
        "update": "The app will be updated to match the official study material once it is published.",
        "sources": "Sources",
        "privacy": "Privacy policy",
        "feedback": "Feedback",
        "code": "Source code (GitHub)",
        "footer": "Kansalaistreeni is unofficial and not a service of the Finnish Immigration Service.",
        "play_hl": "en",
    },
}

PLAY_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 2.8v18.4c0 .5.5.8.9.6l16-9.2c.4-.3.4-.9 0-1.2l-16-9.2C4.5 2 4 2.3 4 2.8z"/></svg>'
SHOT_FILES = ["2-path-fi", "3-explain-fi", "5-exam-fi", "4-results-fi"]


def e(text):
    return html.escape(text, quote=True)


def page(lang):
    t = T[lang]
    path = PAGES[lang][1]
    play = f"{PLAY}&hl={t['play_hl']}"
    alternates = "\n".join(f'<link rel="alternate" hreflang="{code}" href="{BASE}{PAGES[code][1]}">' for code in PAGES)
    nav = "".join(f'<a href="{PAGES[code][1]}" hreflang="{code}" lang="{code}"' + (' aria-current="page"' if code == lang else "") + f">{LANG_NAMES[code]}</a>" for code in PAGES)
    pills = "".join(f"<li>{e(p)}</li>" for p in t["pills"])
    features = "".join(f"<li><h3>{e(h)}</h3><p>{e(p)}</p></li>" for h, p in t["features"])
    shots = "".join(f'<li><figure><img src="/assets/{f}.webp" width="540" height="1080" loading="lazy" alt="{e(c)}"><figcaption>{e(c)}</figcaption></figure></li>'
                    for f, c in zip(SHOT_FILES, t["shots"]))
    langs = "".join(f"<li>{e(name)}</li>" for name in SUPPORT_LANGUAGES)
    facts = ""
    for term, value in t["facts"]:
        text, _, tag = value.partition("|")
        facts += f"<dt>{e(term)}</dt><dd>{e(text)}" + (f' <span class="todo">{e(tag)}</span>' if tag else "") + "</dd>"
    sources = "".join(f'<li><a href="{e(url)}" rel="noopener">{e(title)}</a></li>' for title, url in SOURCES[lang])
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "MobileApplication", "name": "Kansalaistreeni",
        "operatingSystem": "Android", "applicationCategory": "EducationalApplication", "inLanguage": ["fi", "sv"],
        "url": BASE + path, "downloadUrl": PLAY, "description": t["description"],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
    }, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['description'])}">
<link rel="canonical" href="{BASE}{path}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{BASE}/">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['description'])}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#164E63">
<link rel="icon" href="/assets/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/figtree.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">{e(t['skip'])}</a>
<div class="wrap">
<header class="top">
  <a class="brand" href="{path}"><img src="/assets/icon-192.png" width="40" height="40" alt="">Kansalaistreeni</a>
  <nav class="lang" aria-label="Language">{nav}</nav>
</header>
<main id="main">
<div class="hero">
  <div>
    <p class="eyebrow">{e(t['eyebrow'])}</p>
    <h1>{e(t['h1'])}</h1>
    <p class="lead">{e(t['lead'])}</p>
    <ul class="pills">{pills}</ul>
    <a class="button" href="{e(play)}" rel="noopener">{PLAY_ICON}{e(t['cta'])}</a>
    <p class="note">{e(t['cta_note'])}</p>
  </div>
  <div class="phone"><img src="/assets/1-home-fi.webp" width="540" height="1080" alt="{e(t['hero_alt'])}" fetchpriority="high"></div>
</div>
<p class="disclaimer" role="note"><strong>{e(t['disclaimer_title'])}</strong>{e(t['disclaimer'])}</p>
<section aria-labelledby="features"><h2 id="features">{e(t['features_h'])}</h2><ul class="features">{features}</ul></section>
<section aria-labelledby="facts"><h2 id="facts">{e(t['facts_h'])}</h2>
  <div class="facts">
    <p class="checked">{e(t['checked'].format(date=CHECKED[lang]))}</p>
    <dl>{facts}</dl>
    <p><strong>{e(t['update'])}</strong></p>
    <div class="sources">{e(t['sources'])}:<ul>{sources}</ul></div>
  </div>
</section>
<section aria-labelledby="langs"><h2 id="langs">{e(t['langs_h'])}</h2><p>{e(t['langs_p'])}</p><ul class="languages">{langs}</ul><p class="note">{e(t['langs_note'])}</p></section>
<section aria-labelledby="shots"><h2 id="shots">{e(t['shots_h'])}</h2><ul class="shots">{shots}</ul></section>
</main>
<footer>
  <ul><li><a href="/tietosuoja">{e(t['privacy'])}</a></li><li><a href="mailto:{EMAIL}">{e(t['feedback'])}: {EMAIL}</a></li><li><a href="{GITHUB}" rel="noopener">{e(t['code'])}</a></li></ul>
  <p>{e(t['footer'])}</p>
</footer>
</div>
</body>
</html>
"""


def main():
    for lang, (name, _) in PAGES.items():
        (SITE / name).write_text(page(lang), encoding="utf-8")
        print(f"wrote play/site/{name}")


if __name__ == "__main__":
    main()
