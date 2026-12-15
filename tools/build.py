#!/usr/bin/env python3
"""Bouwt de preview: haalt de live homepage en FAQ van brainwolves.be op en past
gerichte tekstwijzigingen toe. Nieuwe tekst staat in <span class="nieuw">, zodat
het team de wijzigingen kan aan- en uitzetten.

Gebruik: python3 -I tools/build.py   (vanuit de root van deze repo)
"""
import re, sys, urllib.request, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from subpaginas import SUB_CSS, aanpak_html, mensen_html

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIVE = "https://www.brainwolves.be"


def fetch(path):
    with urllib.request.urlopen(LIVE + path) as r:
        return r.read().decode("utf-8")


def N(t):
    return f'<span class="nieuw">{t}</span>'


def sub(s, old, new, count=1):
    if old not in s:
        sys.exit(f"Niet gevonden in live HTML, build gestopt:\n  {old[:120]}")
    return s.replace(old, new, count)


PREVIEW_HEAD = """<meta name="robots" content="noindex, nofollow, noarchive">
<style>
.toon .nieuw{background:#FFF1A6;color:#1A1A1A;box-shadow:0 0 0 3px #FFF1A6;border-radius:2px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.toon .nieuw .hero__punt{color:inherit}
.pvmsg{display:block;margin-top:10px;padding:10px 12px;background:#E7E3DD;color:#1A1A1A;font-size:14px}
@media (max-width:640px){</style>"""

PREVIEW_BAR = """<script>
document.addEventListener('submit',function(e){e.preventDefault();e.stopImmediatePropagation();
var f=e.target;if(!f.querySelector('.pvmsg')){var m=document.createElement('p');m.className='pvmsg';m.textContent='Preview: er is niets verzonden.';f.appendChild(m);}},true);
</script>"""


def strip_tracking(s):
    s = re.sub(r'<script id="Cookiebot"[^>]*></script>', "", s)
    s = re.sub(r"(?s)<script>\s*window\.dataLayer.*?</script>", "", s)
    s = re.sub(r"(?s)<script>\(function\(w,d,s,l,i\).*?</script>", "", s)
    s = re.sub(r"(?s)<noscript><iframe src=\"https://www\.googletagmanager[^<]*</iframe></noscript>", "", s)
    s = re.sub(r"(?s)<script>\s*var _paq.*?</script>", "", s)
    s = re.sub(r'(?s)<script type="application/ld\+json">.*?</script>', "", s)
    s = re.sub(r'<link rel="(canonical|alternate)"[^>]*>', "", s)
    s = re.sub(r'<meta name="robots"[^>]*>', "", s)
    s = re.sub(r'<!--(?:(?!-->).)*?(matomo|google tag manager|cookiebot)(?:(?!-->).)*?-->', '', s, flags=re.I | re.S)
    for k in ("googletagmanager", "cookiebot", "matomo", "_paq"):
        if k in s.lower():
            sys.exit(f"Tracking niet volledig verwijderd: {k}")
    return s


def relink(s, up):
    """Eigen bestanden relatief, pagina's die niet in de preview zitten naar de live site."""
    s = re.sub(r'(src|href)="/(_astro|assets|fonts)/', rf'\1="{up}\2/', s)
    s = re.sub(r'url\((/)(fonts|assets)/', rf'url({up}\2/', s)
    s = re.sub(r'href="/(favicon[^"]*)"', rf'href="{up}\1"', s)
    s = s.replace('href="/faq/"', f'href="{up}faq/"')
    s = s.replace('href="/?onderwerp=', f'href="{up}?onderwerp=')
    s = re.sub(r'href="/#', f'href="{up}#', s)
    s = re.sub(r'href="/(?=[a-z])', f'href="{LIVE}/', s)
    s = s.replace('href="/"', f'href="{up}"')
    return s


def wrap_preview(s, up, live):
    s = s.replace('<a href="https://www.brainwolves.be/inzichten/"> Inzichten </a>', "")  # tijdelijk uit het menu
    s = re.sub(r'<a href="(?:\.\./)?#methode"> Werkwijze </a>', f'<a href="{up}aanpak/"> Aanpak </a><a href="{up}mensen/"> Mensen </a>', s)
    s = re.sub(r'<a href="(?:\.\./)?#formats"> Workshops en Trainingen </a>', f'<a href="{up}workshops/"> Workshops en Trainingen </a>', s)
    s = sub(s, "</head>", KAARTLINK_CSS + "</head>")
    s = s.replace("© 2026 Brainwolves · Onafhankelijke AI-beslispartner", "© 2026 Brainwolves · Technologie-agnostische AI-beslispartner")
    s = sub(s, "</head>", PREVIEW_HEAD + "</head>")
    s = sub(s, "</body>", PREVIEW_BAR.replace("{up}", up).replace("{live}", live) + "</body>")
    return s


FORMATS_TEASER = """ <div class="wrap"> <p class="kicker" data-reveal><span class="kicker__rule"></span><span>Je mensen meenemen? Keynotes · Workshops · Training · Coaching</span></p> <div class="lede"> <h2 data-reveal>Leren denken en beslissen met AI.</h2> <p data-reveal>Onze keynotes, workshops, trainingen en coaching helpen leiders en teams anders kijken, kritisch denken, betere AI-keuzes maken en nieuw gedrag in het dagelijkse werk volhouden.</p> <p data-reveal>""" + '<span class="nieuw">Van een keynote van een uur tot een procesworkshop met je team of een coachingtraject voor leidinggevenden: elk format heeft een vaste duur, een duidelijke doelgroep en een concreet resultaat.</span>' + """</p> </div> <p class="band__actie" data-reveal><a class="btn btn--primary" href="workshops/"><span class="nieuw">Bekijk het aanbod</span></a> <a class="btn btn--ghost" href="#boek" data-book data-onderwerp="Keynotes - Training - Coaching" style="color:inherit;border-color:currentColor">Boek een keynote, workshop of coaching</a></p> </div> """

# Concreet aanbod. Duur en groepsgrootte zijn een voorstel; prijzen liggen nog niet vast.
AANBOD = [
    ("Workshops", "band--light", [
        ("WORKSHOP", "Procesdoorlichting in een halve dag", None,
         "Wanneer je vermoedt dat een proces omwegen bevat, maar niemand het geheel overziet.",
         "Met de mensen die het werk doen tekenen we één proces uit zoals het écht loopt. We zoeken de stappen die alleen bestaan omwille van een beperking die er niet meer is.",
         [("Voor wie", "Een team van 6 tot 12 mensen rond één proces, met minstens één beslisser"), ("Duur", "Halve dag, bij jou ter plaatse"), ("Je gaat buiten met", "Een procesbeeld, de omwegen op een rij en de drie kansen die het eerst tellen")]),
        ("WORKSHOP", "AI-strategie en roadmap voor de directie", None,
         "Wanneer er overal AI-ideeën zijn, maar geen gedeelde koers.",
         "Samen met je directieteam vertalen we je doelen en knelpunten naar een eerste AI-strategie en roadmap, met een expliciete niet-nu-lijst.",
         [("Voor wie", "Directie- en managementteams"), ("Duur", "Eén dag, of twee halve dagen"), ("Je gaat buiten met", "Een eerste roadmap, gedragen door de directie, en de knopen die nog doorgehakt moeten worden")]),
        ("WORKSHOP", "Verandering die mensen dragen", None,
         "Wanneer werk verandert en mensen zich onzeker of bedreigd voelen.",
         "Voor leidinggevenden die medewerkers door een transitie loodsen. We kijken naar de psychosociale kant: rol, status, zekerheid, en hoe je mensen betrekt in hun eigen verandering.",
         [("Voor wie", "Leidinggevenden en HR, 6 tot 14 deelnemers"), ("Duur", "Halve dag"), ("Je gaat buiten met", "Een aanpak per team: wie betrek je wanneer, wat bespreek je, en hoe vang je onrust op")]),
    ]),
    ("Trainingen", "band--greige", [
        ("BASIC TRAINING", "Crosswire Build Basic", "training.jpg",
         "Wil je dat je mensen AI-uitkomsten beter kunnen beoordelen en corrigeren?",
         "Je leert je vraag over vakgebieden heen stellen, hoe modellen werken en hoe je AI inzet als een goede collega: sparringpartner, tool, spiegel en tegenspreker.",
         [("Voor wie", "Medewerkers die AI dagelijks (willen) gebruiken"), ("Duur", "Eén dag"), ("Groep", "Tot 12 deelnemers"), ("Je gaat buiten met", "Eigen werkvragen die je met AI beter oplost, en het oog om fouten te zien")]),
        ("ADVANCED TRAINING", "Crosswire Build Advanced", None,
         "Voor wie de basis beheerst en AI in eigen werkprocessen wil inbouwen.",
         "We werken op processen uit je eigen organisatie: waar AI een stap overneemt, waar een mens moet beslissen, en hoe je het resultaat controleert.",
         [("Voor wie", "Sleutelgebruikers en procesverantwoordelijken"), ("Duur", "Eén dag, ongeveer vier weken na Basic"), ("Groep", "Tot 10 deelnemers"), ("Je gaat buiten met", "Een uitgewerkte toepassing op één eigen proces")]),
    ]),
    ("Keynotes en coaching", "band--light", [
        ("KEYNOTE", "Het brein op AI", "keynotes.jpg",
         "Wanneer een directieteam of organisatie één gedeelde taal voor AI-keuzes nodig heeft.",
         "De zaal gaat buiten met zicht op wat mensen tegenhoudt, maar ook op wat mogelijk wordt door de samenwerking tussen mens en AI.",
         [("Voor wie", "Directieteams, personeelsdagen, ondernemersclubs, sectorevents"), ("Duur", "45 tot 60 minuten, met vragen"), ("Groep", "Geen limiet"), ("Je gaat buiten met", "Een gedeelde taal voor AI-keuzes en drie vragen om in je eigen organisatie te stellen")]),
        ("LEIDERSCHAP COACHING & MENTORING", "Leidinggeven wanneer AI meewerkt", "coaching.jpg",
         "Wanneer AI niet alleen nieuwe keuzes vraagt, maar ook iets verandert aan je rol als leider.",
         "Je krijgt een klankbord voor moeilijke keuzes in een onvoorspelbare wereld vol weerstand, eigenaarschap en de impact van AI op mensen en werk.",
         [("Voor wie", "CEO's, directieleden en leidinggevenden, individueel of als team"), ("Duur", "Traject van vijf sessies van 90 minuten, gespreid over drie maanden"), ("Je gaat buiten met", "Meer rust en richting in je eigen keuzes, en een aanpak voor je team")]),
    ]),
]


def slug(g):
    return g.lower().replace(" ", "-")


def aanbod_html():
    out = ['<section class="band band--greige" style="padding-top:150px;padding-bottom:40px"><div class="wrap">'
           '<p class="kicker"><span class="kicker__rule"></span><span>Keynotes · Workshops · Training · Coaching</span></p>'
           '<div class="lede lede--breed"><h1 style="font-size:var(--kop);line-height:1.04;letter-spacing:-.02em">Leren denken en beslissen met AI.</h1>'
           '<p>Onze keynotes, workshops, trainingen en coaching helpen leiders en teams anders kijken, kritisch denken, betere AI-keuzes maken en nieuw gedrag in het dagelijkse werk volhouden. '
           + N("Elk format heeft een vaste duur, een duidelijke doelgroep en een concreet resultaat. Alles kan in-company, in het Nederlands of het Engels.") + '</p></div>'
           '<p class="aanbod-nav">' + " · ".join(f'<a href="#{slug(g)}">{g}</a>' for g, _, _ in AANBOD) + '</p></div></section>']
    for groep, band, items in AANBOD:
        out.append(f'<section class="band {band}" id="{slug(groep)}"><div class="wrap">'
                   f'<p class="kicker"><span class="kicker__rule"></span><span>{groep}</span></p><div class="formats aanbod">')
        for label, titel, beeld, vraag, tekst, feiten in items:
            nieuw = beeld is None
            img = (f'<span class="beeldkader"><img class="kaartbeeld" src="../assets/formats/{beeld}" alt="" width="1000" height="558" loading="lazy"></span>' if beeld else "")
            dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in feiten)
            body = (f'<span class="card__label">{label}</span><h3>{titel}</h3><p class="werk__vraag">{vraag}</p><p>{tekst}</p>'
                    f'<dl class="feiten">{dl}<dt>Prijs</dt><dd>Vaste prijs, op aanvraag</dd></dl>')
            body = N(body) if nieuw else body.replace('<dl class="feiten">', '<dl class="feiten nieuw">')
            out.append(f'<article class="card card--format">{img}{body}'
                       f'<p class="aanbod-cta"><a class="btn btn--primary btn--sm" href="../?onderwerp=Keynotes%20-%20Training%20-%20Coaching#boek">Vraag dit format aan</a></p></article>')
        out.append("</div></div></section>")
    out.append('<section class="band band--light"><div class="wrap"><div class="lede lede--breed">'
               '<h2>Iets op maat?</h2><p>' + N("Elk format kan aangepast worden aan je sector, je team of je vraag. Vertel ons in een gratis gesprek van 30 minuten wat je wil bereiken, dan stellen we samen het juiste format voor.") + '</p></div>'
               '<p class="band__actie"><a class="btn btn--primary" href="../?onderwerp=Keynotes%20-%20Training%20-%20Coaching#boek">Boek een keynote, workshop of coaching</a></p></div></section>')
    return "".join(out)


AANBOD_CSS = """<style>
.aanbod{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px;align-items:stretch}
@media (max-width:860px){.aanbod{grid-template-columns:1fr}}
.aanbod .card--format{max-width:none;width:100%}
.aanbod .card--format img{aspect-ratio:16/9;object-fit:cover;width:100%}
.aanbod .card--format{display:flex;flex-direction:column}
.aanbod-nav{margin-top:28px;font-weight:700;display:flex;gap:10px;flex-wrap:wrap}
.aanbod-nav a{color:#CC0000;text-decoration:none}
.feiten{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:18px 0 0;padding-top:16px;border-top:1px solid #E4E2DF;font-size:14.5px;line-height:1.45}
.feiten dt{font-weight:700;color:#1A1A1A}.feiten dd{margin:0;color:#3D3D3D}
.aanbod-cta{margin-top:auto;padding-top:20px}
.aanbod h3+p.werk__vraag{margin-top:8px}
</style>"""


def workshops():
    s = fetch("/")
    s = strip_tracking(s)
    s = re.sub(r"<title>[^<]*</title>", "<title>Keynotes, workshops, training en coaching · Brainwolves (preview)</title>", s)
    a, b = s.index("<main"), s.index("</main>") + len("</main>")
    s = s[:a] + '<main id="hoofdinhoud" tabindex="-1">' + aanbod_html() + "</main>" + s[b:]
    s = s.replace('href="#formats"', 'href="./"')
    s = re.sub(r'href="#(?!top|hoofdinhoud)', 'href="../#', s)
    s = s.replace('href="#top"', 'href="../"')
    s = sub(s, "</head>", AANBOD_CSS + "</head>")
    s = relink(s, "../")
    s = wrap_preview(s, "../", LIVE + "/#formats")
    (ROOT / "workshops").mkdir(exist_ok=True)
    (ROOT / "workshops" / "index.html").write_text(s, encoding="utf-8")


def subpagina(map_, titel, html, live_pad):
    s = fetch("/")
    s = strip_tracking(s)
    s = re.sub(r"<title>[^<]*</title>", f"<title>{titel} · Brainwolves (preview)</title>", s)
    a, b = s.index("<main"), s.index("</main>") + len("</main>")
    s = s[:a] + '<main id="hoofdinhoud" tabindex="-1">' + html + "</main>" + s[b:]
    s = s.replace('href="#formats"', 'href="../workshops/"')
    s = re.sub(r'href="#(blindspot|infrastructuur|methode|team|contact|boek)"', r'href="../#\1"', s)
    s = s.replace('href="#top"', 'href="../"')
    s = sub(s, "</head>", SUB_CSS + KOST_CSS + "</head>")
    s = relink(s, "../")
    s = wrap_preview(s, "../", LIVE + live_pad)
    (ROOT / map_).mkdir(exist_ok=True)
    (ROOT / map_ / "index.html").write_text(s, encoding="utf-8")


KAARTLINK_CSS = "<style>.klikbaar{position:relative;transition:box-shadow .2s,transform .2s}.klikbaar:hover{box-shadow:0 16px 36px rgba(10,4,16,.16);transform:translateY(-2px)}.kaartlink::after{content:\"\";position:absolute;inset:0;z-index:1}.kaartlink{color:#CC0000;font-weight:700;text-decoration:none;margin-top:14px;display:inline-block}.kaartlink:focus-visible{outline:2px solid #CC0000;outline-offset:3px}</style>"

AANPAK = """<div class="wrap"> <p class="kicker kicker--light" data-reveal><span class="kicker__rule"></span><span>Aanpak · The Decision Framework</span></p> <h2 data-reveal>Eerst doorgronden. Dan beslissen. Dan pas bouwen.</h2> <p class="methode__lede methode__lede--sterk" data-reveal>Na elke stap beslis jij of we verdergaan. Het zwaartepunt ligt bij de doorlichting: daar wordt bepaald of de rest de moeite waard is.</p> <p class="methode__lede methode__lede--fijn" data-reveal>Een gedrags- en neurowetenschappelijk onderbouwd proces, dat vertrekt bij je bedrijf en je processen, niet bij de technologie.</p>
<style>
.aanpak{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;margin-top:48px}
@media (max-width:1100px){.aanpak{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.aanpak{grid-template-columns:1fr}}
.aanpak .card--stap{display:flex;flex-direction:column}
.aanpak ul{margin:4px 0 0;padding-left:18px}.aanpak li{margin:4px 0}
.aanpak .stap__voet{margin-top:auto;padding-top:16px;font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#CC0000}
.aanpak__door{margin-top:20px;display:flex;gap:24px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.aanpak__door .stap__num{font-size:28px}
</style>
<div class="aanpak">
<article class="card card--stap klikbaar" data-reveal> <h3><span class="stap__num">00</span> Verhelderingsgesprek</h3> <p class="stap__sub">Gratis</p> <p class="stap__tekst">Je vertelt waar je op vastloopt. Wij stellen de vragen die een doorlichting ook zou stellen, en zeggen eerlijk waar wij zouden starten.</p> <a class="kaartlink" href="aanpak/#gesprek">Meer over deze stap →</a> <p class="stap__voet">30 minuten · gratis</p> </article>
<article class="card card--stap klikbaar" data-reveal> <h3><span class="stap__num">01</span> Doorlichting</h3> <p class="stap__sub">The Decision Sprint · Van ruis naar richting</p> <p class="stap__tekst">Business- en procesanalyse met directie, medewerkers en klanten. Je krijgt:</p> <ul class="stap__tekst"><li>het werk zoals het écht loopt</li><li>welke stappen een oude beperking zijn</li><li>de knopen die doorgehakt moeten worden</li><li>een AI-strategie en roadmap, met een niet-nu-lijst</li><li>een bestek dat elke bouwer kan uitvoeren</li></ul> <a class="kaartlink" href="aanpak/#doorlichting">Meer over deze stap →</a> <p class="stap__voet">Vaste prijs</p> </article>
<article class="card card--stap klikbaar" data-reveal> <h3><span class="stap__num">02</span> Herontwerp en bewijs</h3> <p class="stap__sub">The Decision Proof · Van richting naar bewijs</p> <p class="stap__tekst">Nieuwe workflow, rollen en beslisrechten ontwerpen. Het kleinste werkende concept testen in het echte werk, met succes- en stopcriteria die vooraf vastliggen.</p>  <a class="kaartlink" href="aanpak/#bewijs">Meer over deze stap →</a></article>
<article class="card card--stap klikbaar" data-reveal> <h3><span class="stap__num">03</span> Verankeren</h3> <p class="stap__sub">Human &amp; AI Decision Engine · Van bewijs naar rendement</p> <p class="stap__tekst">Bouwen, door ons of door een partner. Rollen en governance vastleggen, en medewerkers psychosociaal begeleiden in hun transitie, tot het nieuwe werk vanzelf loopt.</p>  <a class="kaartlink" href="aanpak/#verankeren">Meer over deze stap →</a></article>
</div>
<article class="card card--stap aanpak__door klikbaar" data-reveal> <div style="max-width:780px"> <h3><span class="stap__num">∞</span> Doorlopend: samen aan je AI-strategie en roadmap</h3> <p class="stap__tekst">Het landschap verandert elk kwartaal. We bouwen mee aan je AI-strategie en roadmap en houden ze levend: welke beperking is verdwenen, wat werd volwassen, wat mag van de niet-nu-lijst.</p> <a class="kaartlink" href="aanpak/#roadmap" style="position:static">Meer over de roadmap →</a> </div> <a class="btn btn--ghost" style="position:relative;z-index:2" href="#boek" data-book data-onderwerp="Verhelderingsgesprek" style="color:#CC0000;border-color:#CC0000">Bespreek je roadmap</a> </article>
<p class="band__outro" data-reveal>Na elke stap dezelfde vraag: bouwen, aanpassen, uitstellen of stoppen.</p> <p class="band__outro" data-reveal><a href="aanpak/" style="color:#FF8A6B;font-weight:700">Meer over de aanpak, stap voor stap →</a></p> <p class="band__actie" data-reveal><a class="btn btn--primary" href="#boek" data-book data-onderwerp="Verhelderingsgesprek">Plan een verhelderingsgesprek</a></p> </div>"""


def band(id_, kleur, kicker, h2, lede, kaarten, slot="", voor="", klasse=""):
    """Nieuwe sectie in de stijl van de bestaande site."""
    k = "".join(
        f'<article class="card--stap{" klikbaar" if rest else ""}" data-reveal>{f"<p class=card__num>{n}</p>" if n else ""}'
        f'<h3 style="margin:6px 0 10px">{t}</h3><p style="margin:0">{x}</p>{f"<a class=kaartlink href={rest[0]}>Lees meer →</a>" if rest else ""}</article>'
        for n, t, x, *rest in kaarten).replace('<article class="card--stap" data-reveal><p class=card__num>', '<article class="card--stap" data-reveal><p class=card__num>')
    lede_html = f'<p data-reveal>{lede}</p>' if lede else ""
    return (f'<section class="band band--{kleur}" id="{id_}"><div class="wrap">'
            f'<p class="kicker" data-reveal><span class="kicker__rule"></span><span>{kicker}</span></p>'
            f'<div class="lede lede--breed"><h2 data-reveal>{h2}</h2>{lede_html}</div>'
            f'{voor}<div class="werk {klasse}">{k}</div>{slot}</div></section> ')


HERKEN = band("herken", "light", "Herken je dit?",
    "De meeste problemen zitten niet in de software. Ze zitten ervoor.",
    "Herken je twee of meer van deze zinnen? Dan zit de winst waarschijnlijk niet in een nieuwe tool, maar in het werk eromheen.",
    [("01", "Een Excel tussen twee systemen", "Iedereen gebruikt hem, niemand weet nog waarom."),
     ("02", "«Zo doen we het altijd.»", "Ook als de reden waarom al jaren verdwenen is."),
     ("03", "Dubbel werk", "Dezelfde gegevens worden twee of drie keer ingetikt, in verschillende tools."),
     ("04", "Een pilot zonder resultaat", "Er draait een AI-pilot, maar niemand kan zeggen wat hij opgeleverd heeft."),
     ("05", "Een voorstel dat je niet kan beoordelen", "Een leverancier heeft iets op tafel gelegd, en je weet niet of het de juiste vraag beantwoordt."),
     ("06", "Kennis in hoofden", "Mensen houden informatie bij zich, omdat het systeem hen niet helpt, of omdat het veiliger voelt.")])

KOST_CSS = """<style>.werk--4{grid-template-columns:repeat(4,minmax(0,1fr))}@media (max-width:1100px){.werk--4{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:640px){.werk--4{grid-template-columns:1fr}}</style>"""

KOST = KOST_CSS + """<style>
.kost{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:56px;align-items:center;margin-top:48px;padding:36px;background:#fff;border:1px solid #E4E2DF;border-top:3px solid #CC0000;border-radius:3px}
.kost h3{font-size:clamp(22px,2.2vw,28px);line-height:1.2;margin:0 0 14px}
.kost p{margin:0}
.kost__graf{display:grid;gap:22px}
.kost__rij{display:grid;grid-template-columns:96px 1fr;gap:16px;align-items:center}
.kost__lbl{font-weight:800;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#1A1A1A}
.kost__balk{display:flex;min-height:56px;border-radius:2px;overflow:hidden;font-size:14px;font-weight:700;line-height:1.25}
.kost__balk span{display:flex;align-items:center;padding:8px 14px}
.kost__denk{background:#FFD3C4;color:#0A0410}
.kost__bouw{background:#0A0410;color:#fff}
.kost__kort{min-width:max-content;flex-shrink:0}
.kost__noot{font-size:13px;color:#6e6e6e;margin-top:2px!important}
@media (max-width:900px){.kost{grid-template-columns:1fr;gap:32px;padding:26px 22px}}
@media (max-width:480px){.kost__rij{grid-template-columns:1fr;gap:8px}.kost__balk{font-size:13px}.kost__balk span{padding:8px 10px}}
</style>
<div class="kost" data-reveal><div><h3>Het wordt niet per se goedkoper. Het geld verschuift.</h3><p>De bouw wordt een fractie van de kost. Het denkwerk wordt het belangrijkste deel: bedrijven en processen doorlichten, knopen doorhakken, workflows en rollen veranderen, en mensen meenemen. Daar zit het rendement, en daar gaat het meestal mis.</p></div>
<div class="kost__graf" role="img" aria-label="Illustratie: vroeger ging het meeste budget naar bouwen, vandaag naar het denkwerk ervoor.">
<div class="kost__rij"><span class="kost__lbl">Vroeger</span><div class="kost__balk"><span class="kost__denk kost__kort" style="width:24%">Denkwerk</span><span class="kost__bouw" style="width:76%">Bouwen</span></div></div>
<div class="kost__rij"><span class="kost__lbl">Vandaag</span><div class="kost__balk"><span class="kost__denk" style="width:70%">Doorlichten, beslissen, veranderen</span><span class="kost__bouw kost__kort" style="width:30%">Bouwen</span></div></div>
<p class="kost__noot">Illustratief, geen meting.</p></div></div>"""

MOEILIJK = band("verandering", "light", "Het moeilijke deel",
    "Het moeilijkste is zelden de technologie.",
    "Een nieuwe tool installeren lukt in een week. Een organisatie die anders gaat werken, niet. Daar helpen we bij, van de eerste vraag tot het moment dat het nieuwe werk vanzelf loopt.",
    [(None, "Knopen doorhakken", "Een doorlichting zonder beslissing is een rapport in een la. We eindigen bij keuzes die je in je directie kan verdedigen."),
     (None, "Workflows veranderen", "Stappen schrappen die alleen bestonden omwille van een oude beperking. Het werk eenvoudiger maken vóór het te automatiseren."),
     (None, "Rollen herdenken", "Wie beslist, wie controleert, wie tekent. Als AI meewerkt, verschuiven rollen. Dat leggen we expliciet vast."),
     (None, "Mensen erdoor", "Wie zich bedreigd voelt, is geen weerstand om weg te werken. We betrekken medewerkers in hun eigen transitie en kijken ook naar de psychosociale kant: rol, status, zekerheid.", "mensen/")], voor=KOST, klasse="werk--4", slot='<p class="verder" style="margin-top:28px;font-weight:700"><a href="mensen/" style="color:#CC0000">Hoe we mensen meenemen in verandering →</a></p>')

HOE = band("hoe", "light", "Hoe we werken",
    "Niet getrouwd met technologie. Wel met je resultaat.",
    "Technologie verandert elk kwartaal. Je processen, rollen en beslissingen gaan jaren mee. Onze passie is niet de techniek, maar bedrijven echt begrijpen en iedereen duurzaam gidsen naar succes: directie, medewerkers en klanten.",
    [(None, "Geen vaste leverancier", "We hangen niet vast aan een platform, pakket of model. De technologie kiezen we op het einde, en we houden die keuze omkeerbaar."),
     (None, "Bouwen als het past", "Soms bouwen we zelf, soms een partner, soms niemand. We zeggen vooraf wie bouwt en waarom."),
     (None, "Overdraagbaar", "Wat de analyse oplevert, kan elke bouwer uitvoeren. Je bent nooit verplicht om met ons verder te gaan.")],
    slot='<p class="band__outro" data-reveal style="margin-top:40px"><strong>Wij zeggen je ook wanneer je beter géén AI bouwt.</strong></p>')

GESPREK = band("gesprek", "greige", "Het eerste gesprek",
    "Je hebt niets te verliezen. Hooguit een omweg.",
    "Geen verkooppraatje, geen demo van een tool, geen offerte. Een gesprek van 30 minuten met iemand van de roedel.",
    [("01", "Je vertelt waar je op vastloopt", "Een proces, een beslissing, een voorstel van een leverancier of gewoon een onbehaaglijk gevoel over AI."),
     ("02", "Wij stellen de lastige vragen", "Dezelfde vragen die een doorlichting zou stellen. Vaak zie je daar al een omweg die niet meer nodig is."),
     ("03", "Je krijgt onze eerlijke eerste lezing", "Waar wij zouden starten, en wanneer je ons niet nodig hebt.")])


# ---------------------------------------------------------------- homepage
def home():
    s = fetch("/")
    s = strip_tracking(s)
    s = re.sub(r"<title>[^<]*</title>",
               "<title>Brainwolves | Technologie-agnostische AI-beslispartner (preview)</title>", s)

    # Hero
    s = sub(s, "<span>Onafhankelijke AI-beslispartner voor directies en ondernemers</span>",
            "<span>" + N("Technologie-agnostische") + " AI-beslispartner voor directies en ondernemers</span>")
    s = re.sub(r'(<h1 class="hero__title hero__breed" data-reveal>).*?</h1>',
               r'\1' + N('Bouw niet te snel wat je eerst moet herdenken<span class="hero__punt">.</span>') + "</h1>",
               s, count=1, flags=re.S)
    s = sub(s, "<strong>Overal zijn AI-idee&euml;n, maar er is ook twijfel, frustratie en weinig duidelijkheid.</strong>",
            "<strong>" + N("AI maakt bouwen snel en goedkoop.") + " Toch is er twijfel, frustratie en weinig duidelijkheid. "
            + N("Vaak wordt dezelfde oplossing opnieuw gebouwd, met een ander sausje.") + "</strong>")
    s = sub(s, "We spreken met jou, je mensen en je klanten.",
            N("We lichten je bedrijf en je processen door,") + " met jou, je mensen en je klanten.")
    s = sub(s, '<p class="hero__ctanote" data-reveal>Ook als je nog twijfelt of AI het antwoord is.</p>',
            '<p class="hero__ctanote" data-reveal>' + N("30 minuten, gratis.") + " Ook als je nog twijfelt of AI het antwoord is.</p>")

    # Waarom nu
    s = sub(s, "Overal wordt nu over AI beslist. Als je wil bouwen, voorkom dan de verkeerde beslissing, zodat je niet moet herbouwen en je mensen onderweg niet verliest. Alles begint bij samen strategisch kiezen.",
            "Overal wordt nu over AI beslist. "
            + N("Maar veel processen zijn historisch gegroeid, rond beperkingen van software en tools die vandaag niet meer bestaan. Wie daar AI bovenop zet, automatiseert een omweg. Daarom leggen we de nadruk op de fase vóór het bouwen: bedrijven en processen doorlichten, knopen doorhakken, workflows en rollen veranderen. De bouw wordt een fractie van de kost, het denkwerk het belangrijkste deel.")
            + " Zo voorkom je de verkeerde beslissing, moet je niet herbouwen en verlies je je mensen onderweg niet. Alles begint bij samen strategisch kiezen.")

    # Decision Framework
    s = sub(s, "Een gedrags- en neurowetenschappelijk onderbouwd proces</p>",
            "Een gedrags- en neurowetenschappelijk onderbouwd proces" + N(", dat vertrekt bij je bedrijf en je processen, niet bij de technologie") + "</p>")
    s = sub(s, "Krijg je beslissing over AI scherp met een The Decision Sprint.",
            "Krijg je beslissing over AI scherp met " + N("The Decision Sprint") + ".")
    s = sub(s, "Van deep-dive onderzoek over Outside In en Inside Out gesprekken tot doorlichting van processen die je zelf kiest.",
            N("Een grondige business- en procesanalyse: gesprekken met directie, medewerkers en klanten, en een doorlichting van hoe het werk écht loopt en welke stappen nog bestaan omwille van beperkingen die er niet meer zijn."))
    s = sub(s, "Het resultaat is een onderbouwde richting en een besluit dat je in je directie kan verdedigen.",
            "Het resultaat is een onderbouwde richting, " + N("een AI-strategie en roadmap") + " en een besluit dat je in je directie kan verdedigen.")
    s = sub(s, "<p class=\"stap__tekst\">Het resultaat? Rendement en een sterkere organisatie die klaar is voor de volgende stap.</p>",
            "<p class=\"stap__tekst\">" + N("We begeleiden je medewerkers ook op psychosociaal vlak in hun transitie: hoe ze mee betrokken worden, wat er verandert aan hun rol en hoe ze zich er zeker in voelen.") + "</p>"
            " <p class=\"stap__tekst\">Het resultaat? Rendement en een sterkere organisatie die klaar is voor de volgende stap.</p>")
    s = sub(s, '<p class="band__outro" data-reveal>Na elke fase valt dezelfde vraag: bouwen, aanpassen, uitstellen of stoppen.</p>',
            '<p class="band__outro" data-reveal>Na elke fase valt dezelfde vraag: bouwen, aanpassen, uitstellen of stoppen.</p>'
            ' <p class="band__outro" data-reveal>' + N("Doorlopend bouwen we mee aan je AI-strategie en roadmap, en houden die samen levend in een landschap dat snel verandert.") + "</p>")

    # Workshops en Trainingen: korte band, volledig aanbod op een subpagina
    s = re.sub(r'(?s)(<section class="band band--light" id="formats">).*?</section>',
               r'\1' + FORMATS_TEASER + '</section>', s, count=1)
    s = s.replace('href="#formats"', 'href="workshops/"')

    # Contact
    s = sub(s, '<h2 class="contact__title" data-reveal>Welke beslissing wil je scherp krijgen?</h2>',
            '<h2 class="contact__title" data-reveal>Welke beslissing wil je scherp krijgen?</h2>'
            ' <p class="hero__ctanote" data-reveal style="margin:-8px 0 28px">' + N("Plan een gratis verhelderingsgesprek van 30 minuten. Je krijgt onze eerlijke eerste lezing, ook als je ons niet nodig hebt.") + "</p>")

    # Footer
    s = sub(s, "© 2026 Brainwolves · Onafhankelijke AI-beslispartner",
            "© 2026 Brainwolves · " + N("Technologie-agnostische") + " AI-beslispartner")

    s = relink(s, "")
    s = wrap_preview(s, "", LIVE + "/")
    a = s.index('id="methode"'); a = s.index('<div class="wrap">', a); b = s.index('</section>', a)
    s = s[:a] + AANPAK + " " + s[b:]
    s = sub(s, '<section class="band band--greige" id="infrastructuur"', HERKEN + '<section class="band band--greige" id="infrastructuur"')
    s = sub(s, '<section class="band band--greige" id="methode">', MOEILIJK + '<section class="band band--greige" id="methode">')
    s = sub(s, '<section class="band band--light" id="formats">', HOE + '<section class="band band--greige" id="formats">')
    s = sub(s, '<section class="band band--greige" id="team">', '<section class="band band--light" id="team">')
    s = sub(s, '<section class="contact" id="contact">', GESPREK + '<section class="contact" id="contact">')
    s = sub(s, '<p class="scanvraag">Waar staat je bedrijf in AI?</p>', '<p class="scanvraag">Is je organisatie klaar voor AI? En je processen?</p>')
    s = sub(s, '<p class="whisper__note">De scan meet organisatie, gedrag en kennis.</p>', '<p class="whisper__note">De scan meet organisatie, processen, gedrag en kennis.</p>')
    s = sub(s, '<p class="whisper__note">Een onderbouwde, indicatieve diagnose en gespreksstarter.</p>', '<p class="whisper__note">Een onderbouwde, indicatieve diagnose. Je resultaat neem je mee naar het gratis gesprek van 30 minuten.</p>')
    (ROOT / "index.html").write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- FAQ
def faq():
    s = fetch("/faq/")
    s = strip_tracking(s)
    s = re.sub(r"<title>[^<]*</title>", "<title>FAQ · Brainwolves (preview)</title>", s)

    s = sub(s, "<p>Op het moment dat een AI-idee geld, tijd of vertrouwen gaat kosten en jij moet beslissen.",
            "<p>Op het moment dat een AI-idee geld, tijd of vertrouwen gaat kosten en jij moet beslissen" + N(", of wanneer je voelt dat er iets moet veranderen in hoe je werkt") + ".")
    s = re.sub(r"<p>Achter elke uitspraak zit vandaag een concrete toepassing:.*?</p>",
               "<p>" + N("Achter elke uitspraak zit vaak een proces dat ooit logisch was en vandaag een omweg geworden is. Die zoeken we eerst. Pas daarna kijken we welke technologie, als die nodig is, het werk beter maakt.") + "</p>",
               s, count=1, flags=re.S)
    s = sub(s, "<p>De prototypes maken we zelf. De bouw daarna gebeurt door gespecialiseerde partijen, onder onze begeleiding. En jij beslist na elke stap: bouwen, aanpassen, uitstellen of stoppen.</p>",
            "<p>De prototypes maken we zelf. " + N("De bouw daarna doen we zelf als de situatie het toelaat, of met gespecialiseerde partners, onder onze begeleiding.") + " En jij beslist na elke stap: bouwen, aanpassen, uitstellen of stoppen.</p>")
    s = sub(s, 'Met een kosteloos verhelderingsgesprek, en als daar een opdracht uit volgt met de <a href="/#methode">The Decision Sprint</a>.',
            'Met een kosteloos verhelderingsgesprek, en als daar een opdracht uit volgt met <a href="/#methode">The Decision Sprint</a>.')
    s = sub(s, "We spreken je mensen en klanten en brengen in kaart welk probleem ze willen oplossen,",
            "We spreken je mensen en klanten, " + N("lichten je processen door") + " en brengen in kaart welk probleem ze willen oplossen,")
    s = sub(s, "<p>Je krijgt een korte, onderbouwde prioriteitenkaart: wat eerst moet, wat kan wachten en wat je voorlopig beter niet bouwt.</p>",
            "<p>Je krijgt een korte, onderbouwde prioriteitenkaart: wat eerst moet, wat kan wachten en wat je voorlopig beter niet bouwt. "
            + N("Daaruit groeit je AI-strategie en roadmap, die we desgewenst samen levend houden.") + "</p>")
    s = sub(s, "Dat kan de The Decision Sprint zijn, de Proof of de Engine.",
            "Dat kan The Decision Sprint zijn, de Proof of de Engine.")
    s = sub(s, "<p>Het verhelderingsgesprek is kosteloos. Vanaf de The Decision Sprint werken we tegen vaste prijs.</p>",
            "<p>Het verhelderingsgesprek " + N("duurt 30 minuten en") + " is kosteloos. Vanaf The Decision Sprint werken we tegen vaste prijs.</p>")
    s = sub(s, '<p>Allebei, met een duidelijke grens. In de <a href="/#methode">The Decision Proof</a> ontwerpen we de oplossing en de workflow en maken we zelf het kleinste werkende prototype.</p>',
            '<p>Allebei. In <a href="/#methode">The Decision Proof</a> ontwerpen we de oplossing en de workflow en maken we zelf het kleinste werkende prototype.</p>')
    s = sub(s, "<p>De bouw daarna doen we niet zelf: we schrijven het bestek, kiezen of begeleiden de juiste bouwer en bewaken kwaliteit, veiligheid en aansluiting op het werk.</p>",
            "<p>" + N("De bouw daarna doen we zelf als de situatie het toelaat, of we schrijven het bestek en kiezen of begeleiden de juiste bouwer. We zeggen vooraf wie bouwt en waarom, en we zijn niet gebonden aan één technologie.") + " We bewaken kwaliteit, veiligheid en aansluiting op het werk.</p>")
    s = sub(s, "<p>Daar is de The Decision Proof voor.", "<p>Daar is The Decision Proof voor.")
    s = sub(s, '<details class="faq__item"> <summary class="faq__q">Wie blijft verantwoordelijk wanneer AI meebeslist?</summary>',
            '<details class="faq__item"> <summary class="faq__q">' + N("Hoe nemen jullie de medewerkers mee?") + '</summary> <div class="faq__a"> <p>'
            + N("Vanaf de eerste dag. Medewerkers praten mee in de doorlichting, want zij kennen de omwegen het best. We kijken ook op psychosociaal niveau naar de verandering: onzekerheid over rol, status of baan maken we bespreekbaar, elke rol krijgt een duidelijke plek in het nieuwe werk, en we begeleiden mensen en leidinggevenden tot de nieuwe werkwijze went.")
            + '</p> </div> </details> <details class="faq__item"> <summary class="faq__q">Wie blijft verantwoordelijk wanneer AI meebeslist?</summary>')
    if "toepassing-" in s:
        sys.exit("FAQ bevat nog links naar toepassingen")

    s = relink(s, "../")
    s = wrap_preview(s, "../", LIVE + "/faq/")
    (ROOT / "faq").mkdir(exist_ok=True)
    (ROOT / "faq" / "index.html").write_text(s, encoding="utf-8")


def css():
    for p in (ROOT / "_astro").glob("*.css"):
        t = p.read_text(encoding="utf-8")
        t = re.sub(r'url\((["\']?)/(assets|fonts)/', r'url(\1../\2/', t)
        p.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    home(); faq(); workshops()
    subpagina("aanpak", "Aanpak", aanpak_html(band), "/#methode")
    subpagina("mensen", "Mensen in verandering", mensen_html(band), "/")
    css()
    print("Preview gebouwd: index.html, faq/, workshops/, aanpak/, mensen/")
