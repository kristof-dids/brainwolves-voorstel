#!/usr/bin/env python3
"""Bouwt de Brainwolves-preview: zeven pagina's, telkens in het Nederlands en het Engels.

Gebruik:  python3 -I tools/site.py
Alle tekst staat hieronder als t("Nederlands", "Engels"), zodat beide versies samen wijzigen.
"""
import pathlib

BASIS = pathlib.Path(__file__).resolve().parent.parent
LOGO = (BASIS / "tools" / "logo_pad.txt").read_text().strip()
LIVE = "https://www.brainwolves.be/"

# sleutel: (map nl, map en, menutekst nl, menutekst en)
PAGINAS = {
    "home": ("", "en", "Home", "Home"),
    "aanpak": ("aanpak", "en/approach", "Aanpak", "Approach"),
    "maat": ("op-maat", "en/tailor-made", "Op maat", "Tailor-made"),
    "mensen": ("mensen", "en/people", "Mensen", "People"),
    "workshops": ("workshops", "en/workshops", "Workshops", "Workshops"),
    "architectuur": ("architectuur", "en/architecture", "Architectuur", "Architecture"),
    "faq": ("faq", "en/faq", "FAQ", "FAQ"),
}


class Pagina:
    """Eén pagina in één taal: t() kiest de taal, naar() maakt relatieve links."""

    def __init__(self, sleutel, taal):
        self.sleutel, self.taal = sleutel, taal
        self.map = PAGINAS[sleutel][0 if taal == "nl" else 1]
        self.up = "../" * (self.map.count("/") + 1 if self.map else 0)

    def t(self, nl, en):
        return nl if self.taal == "nl" else en

    def naar(self, sleutel, anker="", taal=None):
        m = PAGINAS[sleutel][0 if (taal or self.taal) == "nl" else 1]
        if m == self.map and anker:
            return anker
        return (self.up + (m + "/" if m else "") or "./") + anker


# ---------------------------------------------------------------- schil
def schil(p, titel, beschrijving, main):
    t = p.t
    menu = "".join(
        f'<a href="{p.naar(k)}"{" aria-current=page" if k == p.sleutel else ""}>{PAGINAS[k][2 if p.taal == "nl" else 3]}</a>'
        for k in ("aanpak", "maat", "mensen", "workshops", "faq"))
    ander = "en" if p.taal == "nl" else "nl"
    wissel = (f'<a class="balk__taal" href="{p.naar(p.sleutel, taal=ander)}" hreflang="{ander}" lang="{ander}">'
              + ("English" if ander == "en" else "Nederlands") + "</a>")
    voet = "".join(f"<li><a href=\"{h}\">{n}</a></li>" for h, n in (
        (p.naar("aanpak"), t("Aanpak", "Approach")), (p.naar("maat"), t("Op maat", "Tailor-made")),
        (p.naar("mensen"), t("Mensen", "People")), (p.naar("workshops"), "Workshops"),
        (p.naar("architectuur"), t("Architectuur en beveiliging", "Architecture and security")), (p.naar("faq"), "FAQ"),
        (LIVE + t("voorwaarden/", "en/policy/"), t("Voorwaarden", "Terms"))))
    return f"""<!DOCTYPE html>
<html lang="{t('nl-BE', 'en')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>{titel}</title>
<meta name="description" content="{beschrijving}">
<meta property="og:title" content="{titel}">
<meta property="og:description" content="{beschrijving}">
<meta name="theme-color" content="#E7E3DD">
<link rel="icon" href="{p.up}favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="{p.up}assets/favicon.svg">
<link rel="apple-touch-icon" href="{p.up}assets/apple-touch-icon.png">
<link rel="preload" href="{p.up}fonts/archivo-latin-variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p.up}assets/bw.css">
<script>document.documentElement.className='js'</script>
</head>
<body>
<a class="skip" href="#inhoud">{t('Naar de inhoud', 'Skip to content')}</a>
<header class="balk">
<a class="balk__merk" href="{p.naar('home')}"><svg viewBox="0 0 1000 1000" aria-hidden="true"><g transform="translate(0 29)"><path fill-rule="evenodd" d="{LOGO}"/></g></svg>Brainwolves</a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span></span><span></span></button>
<nav id="menu" aria-label="{t('Hoofdmenu', 'Main menu')}">{menu}{wissel}<a class="knop knop--klein" href="{p.naar('home', '#contact')}">{t('Plan een gesprek', 'Plan a call')}</a></nav>
</header>
<main id="inhoud">
{main}
</main>
<footer class="voet"><div><span>© 2026 Brainwolves, {t('beslis- en oplossingspartner', 'decision and solution partner')}</span><ul>{voet}</ul></div></footer>
<script src="{p.up}assets/bw.js" defer></script>
</body>
</html>
"""


def kop(h2, tekst=""):
    return f'<div class="kop"><h2>{h2}</h2>' + (f'<p class="groot">{tekst}</p>' if tekst else "") + "</div>"


def slot(p, h2, onderwerp=""):
    t = p.t
    q = f"?onderwerp={onderwerp}" if onderwerp else ""
    basis = p.naar("home")
    return f"""<section class="vak op-nacht"><div class="slot"><h2>{h2}</h2>
<p class="hero__cta"><a class="knop" href="{basis}{q}#contact">{t('Plan een gesprek', 'Plan a call')}</a><small style="color:#ddd8d2">{t('30 minuten, gratis', '30 minutes, free')}</small></p></div></section>"""


# ---------------------------------------------------------------- home
def home(p):
    t = p.t
    stand = [
        (t("Zo groeide het", "How it grew"),
         t("Elk proces begon ooit logisch. Daarna kwam er een pakket bij, een Excel, een uitzondering. Vandaag overziet niemand nog het geheel.",
           "Every process made sense once. Then came a software package, a spreadsheet, an exception. Today nobody sees the whole picture.")),
        (t("Eerst doorgronden", "First understand"),
         t("We volgen het werk zoals het echt loopt, met de mensen die het doen. Zo wordt elke lus zichtbaar.",
           "We follow the work as it really happens, with the people who do it. That makes every loop visible.")),
        (t("Dan beslissen", "Then decide"),
         t("Welke lus heeft nog een reden, en welke niet? Samen hakken we de knopen door. De rest valt weg.",
           "Which loops still have a reason, and which don't? We cut the knots together. The rest goes.")),
        (t("Dan pas bouwen", "Only then build"),
         t("Tuinhuis, villa of toren: als het plan klopt, zetten we het neer. Op maat, en van jou.",
           "Garden shed, villa or tower: once the plan is right, we put it up. Made to measure, and yours.")),
    ]
    omwegen = [
        (t("Een Excel tussen twee systemen", "A spreadsheet between two systems"), t("Iedereen gebruikt hem. Niemand weet nog waarom.", "Everyone uses it. Nobody remembers why.")),
        (t("«Zo doen we het altijd»", "“We've always done it this way”"), t("Ook al is de reden jaren geleden verdwenen.", "Even though the reason disappeared years ago.")),
        (t("Dubbel werk", "Double entry"), t("Dezelfde gegevens, twee of drie keer ingetikt.", "The same data, typed in two or three times.")),
        (t("Kennis in hoofden", "Knowledge in heads"), t("Eén collega met vakantie, en het werk ligt stil.", "One colleague on holiday, and work stops.")),
        (t("Een pilot zonder vervolg", "A pilot that went nowhere"), t("Er draait iets met AI. Wat het opbrengt, weet niemand.", "Something with AI is running. Nobody knows what it brings in.")),
        (t("Een offerte die je niet kan beoordelen", "A quote you can't judge"), t("Lost ze wel het juiste probleem op?", "Does it even solve the right problem?")),
    ]
    stappen = [
        (t("Analyse", "Analysis"), t("Wat doet je bedrijf echt? We volgen het werk, vragen waarom, en brengen ook de uitzonderingen in kaart.", "What does your company really do? We follow the work, ask why, and map the exceptions too.")),
        (t("Keuzes", "Choices"), t("Wat mag weg, wat blijft, wat kan anders? Je ziet de opties naast elkaar, in schema's.", "What can go, what stays, what could change? You see the options side by side, in diagrams.")),
        (t("Prioriteiten", "Priorities"), t("Wat eerst, wat later, wat niet nu. Dat wordt je AI-strategie en roadmap.", "What comes first, what later, what not now. That becomes your AI strategy and roadmap.")),
        (t("Beslissen", "Decision"), t("Bouwen, aanpassen, uitstellen of stoppen. Wij adviseren, jij hakt de knoop door.", "Build, adjust, postpone or stop. We advise, you make the call.")),
        (t("Workflows en oplossing", "Workflows and solution"), t("Eerst het nieuwe werk en de rollen, dan de software die erbij past. Die bouwen we zelf.", "First the new way of working and the roles, then the software to match. We build it ourselves.")),
        (t("Adoptie", "Adoption"), t("Klaar is het als niemand nog over de technologie nadenkt.", "It's done when nobody thinks about the technology any more.")),
    ]
    team = [
        ("Peter Hoogland", t("Oprichter, strateeg", "Founder, strategist"), "peter-hoogland.jpg", "peterhoogland1"),
        ("Jan Wielemans", t("Oprichter, software-architect", "Founder, software architect"), "jan-wielemans-v5.jpg", "janwielemans"),
        ("Kristof Drossaert", t("Business- en procesanalist", "Business and process analyst"), "kristof-drossaert-v4.jpg", "drostof"),
    ]
    knoppen = "".join(f'<button type="button" data-stand aria-pressed="{"true" if i == 0 else "false"}">{a}</button>' for i, (a, _) in enumerate(stand))
    uitleg = "".join(f'<p data-uitleg{" class=is-aan" if i == 0 else ""}>{b}</p>' for i, (_, b) in enumerate(stand))
    om = "".join(f'<li><button type="button" aria-pressed="false"><b>{a}</b><i>{b}</i></button></li>' for a, b in omwegen)
    st = "".join(f'<li><button type="button" data-stap aria-expanded="false"><span>{i}</span>{a}</button><div class="uit"><p>{b}</p></div></li>' for i, (a, b) in enumerate(stappen, 1))
    tm = "".join(f'<li><img src="{p.up}assets/team/{f}" alt="{n}" width="900" height="600" loading="lazy"><h3>{n}</h3><p>{r}</p><a href="https://www.linkedin.com/in/{l}" target="_blank" rel="noopener" aria-label="{n}, LinkedIn">LinkedIn</a></li>' for n, r, f, l in team)
    main = f"""<section class="hero" data-hero>
<h1>{t('<span>Stop met bouwen.</span><span>Analyseer eerst.</span>', '<span>Stop building.</span><span>Analyse first.</span>')}</h1>
<canvas class="hero__doek" role="img" aria-label="{t('Een verwarde knoop die stap voor stap een helder plan wordt', 'A tangled knot that becomes a clear plan step by step')}"></canvas>
<div class="hero__onder"><div><div class="stand">{knoppen}</div><div class="wissel stand__uitleg">{uitleg}</div></div>
<div><p class="groot">{t('AI maakt bouwen makkelijk, en dus bouwen veel bedrijven gewoon hun omwegen na. Wij analyseren eerst, beslissen samen met jou en leveren dan de oplossing die past.', 'AI makes building easy, so many companies simply rebuild their detours. We analyse first, decide together with you, and then deliver the solution that fits.')}</p>
<p class="hero__cta"><a class="knop" href="#contact">{t('Plan een gesprek', 'Plan a call')}</a><small>{t('30 minuten, gratis', '30 minutes, free')}</small></p></div></div>
</section>

<section class="vak" id="herken">
{kop(t('Herken je dit?', 'Sound familiar?'), t('De meeste problemen zitten niet in de software, maar in de omweg errond. Klik op een lus en trek ze recht.', 'Most problems are not in the software but in the detour around it. Click a loop to pull it straight.'))}
<div class="omwegen" data-omwegen><canvas class="breed" aria-hidden="true"></canvas><ol>{om}</ol></div>
<p class="groot omwegen__voet">{t('In het echt vraagt dat meer dan een klik. Daarom beginnen we met begrijpen.', 'In real life it takes more than a click. That is why we start by understanding.')}</p>
</section>

<section class="vak op-rood pakket" data-pakket data-namen="{t('Bestelling|Planning|Productie|Levering|Factuur', 'Order|Planning|Production|Delivery|Invoice')}">
{kop(t('Vroeger volgde je bedrijf de software. Nu kan het omgekeerd.', 'Your company used to follow the software. Now it can be the other way round.'))}
<canvas class="breed" role="img" aria-label="{t('Links een pakket met veel lege vakken waar het werk omheen moet, daarna enkel de stappen die je nodig hebt', 'First a package full of empty boxes the work has to get around, then only the steps you need')}"></canvas>
<div class="pakket__voet"><div class="schakel"><button type="button" data-kant aria-pressed="true">{t('Standaardpakket', 'Standard package')}</button><button type="button" data-kant aria-pressed="false">{t('Op maat', 'Tailor-made')}</button></div>
<div><div class="wissel groot"><p data-kanttekst class="is-aan">{t('Je werk zoekt zijn weg door vakken die voor iedereen gemaakt zijn. De meeste blijven leeg.', 'Your work has to find its way through boxes made for everyone. Most of them stay empty.')}</p><p data-kanttekst>{t('Een eigen ERP, CRM of planning, met enkel de stappen die je nodig hebt, in de volgorde van je werk.', 'Your own ERP, CRM or planning, with only the steps you need, in the order you work.')}</p></div>
<p style="margin-top:20px"><a class="verder" href="{p.naar('maat')}">{t('Bekijk wat we op maat bouwen', 'See what we build')}</a></p></div></div>
</section>

<section class="vak" id="aanpak" data-spiraal>
{kop(t('We werken van buiten naar binnen.', 'We work from the outside in.'), t('We vertrekken bij je mensen en hun werk. Een standaardpakket vertrekt van het systeem, en duwt jou erin.', 'We start from your people and their work. A standard package starts from the system, and pushes you into it.'))}
<div class="spiraal"><canvas data-buiten="{t('Je mensen', 'Your people')}" data-kern="{t('Werk dat|vanzelf loopt', 'Work that|just flows')}" role="img" aria-label="{t('Een spiraal in zes stappen, van je mensen naar werk dat vanzelf loopt', 'A spiral in six steps, from your people to work that just flows')}"></canvas>
<div><ol class="stappen">{st}</ol><p style="margin-top:26px"><a class="verder" href="{p.naar('aanpak')}">{t('Bekijk elke stap in detail', 'See every step in detail')}</a></p></div></div>
</section>

<section class="vak vak--greige">
{kop(t('Het denkwerk is nu het grootste werk.', 'Thinking is now the biggest job.'), t('Bouwen gaat vooruit. Weten wat je moet bouwen niet. Daar gaat onze tijd dus naartoe.', 'Building has sped up. Knowing what to build has not. So that is where our time goes.'))}
<div class="balken" data-balken><div><span>{t('Vroeger', 'Before')}</span><div class="balken__rij" style="--deel:24%"><span>{t('Denken', 'Thinking')}</span><span>{t('Bouwen', 'Building')}</span></div></div>
<div class="vandaag"><span>{t('Vandaag', 'Today')}</span><div class="balken__rij" style="--deel:70%"><span>{t('Analyseren, kiezen, beslissen', 'Analysing, choosing, deciding')}</span><span>{t('Bouwen', 'Building')}</span></div></div></div>
<p class="balken__noot">{t('Illustratie, geen meting.', 'Illustration, not a measurement.')}</p>
</section>

<section class="vak">
{kop(t('We verkopen geen software. We leveren oplossingen.', 'We don’t sell software. We deliver solutions.'))}
<dl class="feiten"><div><dt>{t('Van jou', 'Yours')}</dt><dd>{t('Het intellectueel eigendom gaat naar jou. Je mag er zelf op verder bouwen.', 'The intellectual property goes to you. You are free to build on it yourself.')}</dd></div>
<div><dt>{t('Zonder licentie', 'No licence')}</dt><dd>{t('Je huurt niets van ons en betaalt niet voor knoppen die je nooit gebruikt.', 'You rent nothing from us and don’t pay for buttons you never use.')}</dd></div>
<div><dt>{t('Veilig gehouden', 'Kept secure')}</dt><dd>{t('Beveiligingspatches leveren wij, ook na de oplevering.', 'We supply the security patches, also after delivery.')}</dd></div></dl>
<div class="wegen" style="margin-top:clamp(40px,6vw,84px)">
<a href="{p.naar('mensen')}"><b>{t('Je mensen meekrijgen', 'Bringing your people along')}</b><span>{t('De beste technologie valt niet op. Hoe we een nieuwe manier van werken gewoon laten worden.', 'The best technology goes unnoticed. How we make a new way of working feel normal.')}</span></a>
<a href="{p.naar('workshops')}"><b>{t('Zelf leren denken met AI', 'Learning to think with AI')}</b><span>{t('Workshops, trainingen, keynotes en coaching, van een uur tot drie maanden.', 'Workshops, training, keynotes and coaching, from one hour to three months.')}</span></a>
<a href="{p.naar('architectuur')}"><b>{t('Voor je CTO', 'For your CTO')}</b><span>{t('Hoe we bouwen, waar het draait en wie waarvoor instaat.', 'How we build, where it runs and who is responsible for what.')}</span></a></div>
</section>

<section class="vak vak--greige" id="roedel">
{kop(t('Met deze mensen zit je aan tafel.', 'These are the people at the table.'), t('Strategie, analyse en software in één gesprek. Per opdracht stellen we de roedel samen.', 'Strategy, analysis and software in one conversation. We put the pack together for each assignment.'))}
<ul class="roedel">{tm}</ul>
</section>

<section class="vak op-nacht contact" id="contact">
<h2>{t('Waar zit de knoop?', 'Where is the knot?')}</h2>
<div class="contact__rooster"><div><p class="groot">{t('Een gesprek van 30 minuten, gratis. Zonder demo en zonder offerte.', 'A 30-minute conversation, free. No demo and no quote.')}</p>
<ol><li>{t('Jij vertelt waar het vastloopt.', 'You tell us where it gets stuck.')}</li><li>{t('Wij stellen de lastige vragen.', 'We ask the awkward questions.')}</li><li>{t('Je hoort waar wij zouden beginnen.', 'You hear where we would start.')}</li></ol></div>
<form class="form" novalidate>
<div><label for="f-naam">{t('Naam', 'Name')}</label><input id="f-naam" name="naam" autocomplete="name" required></div>
<div><label for="f-org">{t('Organisatie', 'Organisation')}</label><input id="f-org" name="organisatie" autocomplete="organization"></div>
<div><label for="f-mail">{t('E-mailadres', 'Email address')}</label><input id="f-mail" name="email" type="email" autocomplete="email" required></div>
<div><label for="f-onderwerp">{t('Onderwerp', 'Subject')}</label><select id="f-onderwerp" name="onderwerp"><option value="gesprek">{t('Een eerste gesprek', 'A first conversation')}</option><option value="maat">{t('Een oplossing op maat', 'A tailor-made solution')}</option><option value="workshop">{t('Keynote, workshop, training of coaching', 'Keynote, workshop, training or coaching')}</option><option value="anders">{t('Iets anders', 'Something else')}</option></select></div>
<div class="vol"><label for="f-bericht">{t('Waar loopt het vast? Twee zinnen is genoeg.', 'Where does it get stuck? Two sentences will do.')}</label><textarea id="f-bericht" name="bericht" rows="4"></textarea></div>
<div class="vol form__knop"><button class="knop" type="submit">{t('Plan een gesprek', 'Plan a call')}</button><span class="formmsg" role="status" data-tekst="{t('Dit is een preview: er is niets verzonden.', 'This is a preview: nothing was sent.')}"></span></div></form></div>
<div class="brief"><p>{t('<b>De Roedelbrief.</b> Eén mail per maand over gedrag, breinen en wat er met AI mogelijk wordt.', '<b>The Pack Letter.</b> One email a month about behaviour, brains and what AI makes possible.')}</p>
<form novalidate><label class="sr" for="n-mail">{t('E-mailadres voor de Roedelbrief', 'Email address for the Pack Letter')}</label><input id="n-mail" name="email" type="email" autocomplete="email" placeholder="{t('E-mailadres', 'Email address')}" required><button class="knop" type="submit">{t('Schrijf me in', 'Sign me up')}</button><span class="formmsg" role="status" data-tekst="{t('Dit is een preview: er is niets verzonden.', 'This is a preview: nothing was sent.')}"></span></form></div>
</section>"""
    return (t("Brainwolves | Stop met bouwen, analyseer eerst", "Brainwolves | Stop building, analyse first"),
            t("Beslis- en oplossingspartner voor ondernemers en directies. We analyseren je bedrijf, beslissen samen en bouwen de oplossing op maat.",
              "Decision and solution partner for business owners and executive teams. We analyse your company, decide together and build the solution to measure."), main)


# ---------------------------------------------------------------- aanpak
def aanpak(p):
    t = p.t
    wie, krijg = t("Aan tafel", "At the table"), t("Je krijgt", "You get")
    fasen = [
        ("", t("Eerst een gesprek", "A conversation first"),
         t("Je vertelt waar je op vastloopt. Wij stellen de vragen die we in een analyse ook zouden stellen.", "You tell us where you are stuck. We ask the questions we would also ask in an analysis."),
         t("Jij en iemand van de roedel, 30 minuten, gratis", "You and one of the pack, 30 minutes, free"), t("Een eerlijk antwoord op de vraag waar wij zouden beginnen", "An honest answer to where we would start")),
        (1, t("Analyse", "Analysis"),
         t("We keren je werking binnenstebuiten. Niet de procedure telt, wel hoe het werk vandaag loopt en waarom. De uitzonderingen die niemand spontaan vertelt, zijn vaak de belangrijkste.", "We turn your operations inside out. What counts is not the procedure but how the work runs today, and why. The exceptions nobody mentions are often the ones that matter most."),
         t("Directie, de mensen die het werk doen en, waar het past, je klanten", "Management, the people who do the work and, where it fits, your customers"), t("Je werk in schema's, met de omwegen aangeduid", "Your work in diagrams, with the detours marked")),
        (2, t("Keuzes", "Choices"),
         t("Bij elke omweg stellen we dezelfde vraag: waarom bestaat deze stap? Is de reden weg, dan mag de stap ook weg. Dat kan voor een heel bedrijf, of voor één afdeling.", "At every detour we ask the same question: why does this step exist? If the reason is gone, the step can go too. For a whole company, or for a single department."),
         t("Directie en wie het proces trekt", "Management and whoever runs the process"), t("De opties naast elkaar, met de gevolgen van elk", "The options side by side, with the consequences of each")),
        (3, t("Prioriteiten", "Priorities"),
         t("Niet alles tegelijk. We zetten de kansen op volgorde en schrijven ook op wat je beter nog niet doet.", "Not everything at once. We put the opportunities in order and also write down what you should not do yet."),
         t("Directie", "Management"), t("Een AI-strategie en roadmap, met een niet-nu-lijst", "An AI strategy and roadmap, with a not-now list")),
        (4, t("Beslissen", "Decision"),
         t("De beslissing komt van bovenaf, en het middenkader moet mee. Daarom kauwen we ze voor: geen dik rapport, wel een handvol schema's waar we samen over praten.", "The decision comes from the top, and middle management has to be on board. So we do the groundwork: no thick report, just a handful of diagrams we go through together."),
         t("Directie en leidinggevenden", "Management and team leads"), t("Een plan dat je kan verdedigen, klaar om te bouwen", "A plan you can defend, ready to build")),
        (5, t("Workflows en oplossing", "Workflows and solution"),
         t("Eerst het nieuwe werk: wie doet wat, wie beslist, wie controleert. Dan de oplossing die erbij past. We tonen snel iets dat werkt en sturen bij met wie het gaat gebruiken.", "First the new way of working: who does what, who decides, who checks. Then the solution to match. We show something that works early on and adjust it with the people who will use it."),
         t("Het team dat ermee gaat werken, en onze bouwers", "The team that will work with it, and our builders"), t("Een werkende oplossing, op maat en van jou", "A working solution, made to measure and yours")),
        (6, t("Adoptie", "Adoption"),
         t("We veranderen in stappen die je team aankan, en blijven erbij tot het nieuwe werk gewoon is.", "We change in steps your team can handle, and stay until the new way of working feels normal.") + f' <a class="verder" href="{p.naar("mensen")}">{t("Hoe we mensen meenemen", "How we bring people along")}</a>',
         t("De teams en hun leidinggevenden", "The teams and their leads"), t("Werk dat anders loopt, en blijft lopen", "Work that runs differently, and keeps running")),
        ("", t("En daarna", "And after that"),
         t("Wat vandaag niet kan, kan volgend kwartaal misschien wel. Als je wil, nemen we je roadmap regelmatig opnieuw vast.", "What isn't possible today may be possible next quarter. If you like, we revisit your roadmap regularly."),
         t("Directie, bijvoorbeeld elk kwartaal", "Management, every quarter for example"), t("Een roadmap die blijft kloppen", "A roadmap that stays true")),
    ]
    # één tekening per stap, in dezelfde lijn als de rest van de site
    beeld = [
        '<path d="M4 16H132M108 44H236"/>',
        '<path d="M4 44C62 44 88 6 56 6S46 50 92 50 156 6 124 6 104 50 156 44 196 28 236 28"/>',
        '<path d="M4 29H70C104 29 110 6 144 6H236M70 29H236M70 29C104 29 110 52 144 52H236"/>',
        '<path d="M4 6H236M4 29H150M4 52H72"/>',
        '<path class="schim" d="M70 29C104 29 110 6 144 6H236M70 29C104 29 110 52 144 52H236"/><path d="M4 29H236"/>',
        '<path d="M4 52H34V26L64 6L94 26V52H126V16H176V52H236"/>',
        '<path d="M4 29C16 2 32 2 46 29S76 52 90 29 116 14 130 29 150 35 162 29H236"/>',
        '<path d="M4 52H62V37H120V22H178V7H236"/>',
    ]
    rij = "".join(f'<article class="fase"><div><h2><span>{n}</span>{a}</h2><svg viewBox="0 0 240 58" preserveAspectRatio="xMinYMid meet" aria-hidden="true">{beeld[i]}</svg></div><p>{b}</p><dl><div><dt>{wie}</dt><dd>{c}</dd></div><div><dt>{krijg}</dt><dd>{d}</dd></div></dl></article>' for i, (n, a, b, c, d) in enumerate(fasen))
    kruis = [
        (t("Bouwen", "Build"), t("De reden is duidelijk en het plan klopt.", "The reason is clear and the plan is right."), "M0 50H40V22L70 4L100 22V50H160V30H200V50H240"),
        (t("Aanpassen", "Adjust"), t("Het idee is goed, de vorm nog niet.", "The idea is right, the form isn't yet."), "M0 50H70C110 50 100 14 140 14H240"),
        (t("Uitstellen", "Postpone"), t("Zinvol, maar nu telt iets anders meer.", "Worthwhile, but something else matters more now."), "M0 32H92M150 32H240"),
        (t("Stoppen", "Stop"), t("Het lost niet op wat je wil oplossen.", "It doesn't solve what you want solved."), "M0 32H150M150 8V56"),
    ]
    kr = "".join(f'<li><svg viewBox="0 0 240 58" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><path d="{d}"/></svg><div><b>{a}</b><p>{b}</p></div></li>' for a, b, d in kruis)
    main = f"""<section class="sub"><div class="sub__tekst"><h1>{t('Van buiten naar binnen.', 'From the outside in.')}</h1>
<p class="groot">{t('Eerst doorgronden, dan beslissen, dan pas bouwen. Zes stappen, met het zwaartepunt op de eerste. Na elke stap beslis jij of we verdergaan.', 'First understand, then decide, only then build. Six steps, with most of the weight on the first. After every step, you decide whether we go on.')}</p></div></section>
<section class="vak"><div>{rij}</div></section>
<section class="vak" style="padding-top:0">{kop(t('Na elke stap dezelfde vraag.', 'After every step, the same question.'), t('Vier antwoorden zijn mogelijk, en alle vier zijn ze goed als ze onderbouwd zijn.', 'There are four possible answers, and all four are good ones if they are well founded.'))}<ul class="kruis">{kr}</ul></section>
{slot(p, t('Benieuwd waar wij zouden beginnen?', 'Curious where we would start?'))}"""
    return (t("Aanpak | Brainwolves", "Approach | Brainwolves"), t("Zes stappen van buiten naar binnen: analyse, keuzes, prioriteiten, beslissen, workflows en adoptie.", "Six steps from the outside in: analysis, choices, priorities, decision, workflows and adoption."), main)


# ---------------------------------------------------------------- op maat
def maat(p):
    t = p.t
    velden = "<i></i>" * 30
    main = f"""<section class="sub sub--lijn"><div class="sub__tekst"><h1>{t('Jouw bedrijf past niet in een doos.', 'Your company doesn’t fit in a box.')}</h1>
<p class="groot">{t('Een eigen ERP, CRM, planning of klantenportaal was lang alleen iets voor heel grote bedrijven. Dat is veranderd. Wij zijn de architect: elk plan begint op een wit blad, of het nu een tuinhuis, een villa of een toren wordt.', 'Your own ERP, CRM, planning or customer portal used to be something for very large companies only. That has changed. We are the architect: every plan starts on a blank sheet, whether it becomes a garden shed, a villa or a tower.')}</p></div>
<canvas data-lijn="plan" aria-hidden="true"></canvas></section>

<section class="vak">{kop(t('Vertrek bij wie ermee werkt.', 'Start from the person using it.'), t('Dezelfde taak, twee keer: een levering verplaatsen naar vrijdag.', 'The same task, twice: moving a delivery to Friday.'))}
<div class="schermen"><figure><div class="druk" aria-hidden="true"><div class="druk__tabs">{'<i></i>' * 8}</div><div class="druk__velden">{velden}</div>
<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path vector-effect="non-scaling-stroke" d="M31 6L10 24L58 24L58 42L26 42L26 60L90 60L90 24L74 42L74 78L42 78L42 94L10 94L10 60L58 94L92 94"/></svg></div>
<figcaption><b>{t('Gebouwd vanuit het systeem', 'Built from the system')}</b>{t('Elk scherm toont alles wat het pakket kan. De weg erdoor moet je onthouden.', 'Every screen shows everything the package can do. You have to remember the way through.')}</figcaption></figure>
<figure><div class="gsm"><div><p class="ik">{t('Zet de levering van Peeters op vrijdag.', 'Move the Peeters delivery to Friday.')}</p><p class="zij">{t('Gedaan: vrijdag tussen 9 en 11 uur. Zal ik de klant verwittigen?', 'Done: Friday between 9 and 11. Shall I let the customer know?')}</p><p class="ik">{t('Ja, doe maar.', 'Yes, please.')}</p></div></div>
<figcaption><b>{t('Gebouwd vanuit de mens', 'Built from the person')}</b>{t('Je zegt wat je nodig hebt. Op laptop, gsm of tablet, of via WhatsApp als dat beter past.', 'You say what you need. On laptop, phone or tablet, or through WhatsApp if that suits you better.')}</figcaption></figure></div>
<p class="balken__noot" style="margin-top:26px">{t('Illustratie. De schermen en de naam zijn verzonnen.', 'Illustration. The screens and the name are made up.')}</p></section>

<section class="vak op-nacht">{kop(t('Geen big bang.', 'No big bang.'), t('De nieuwe laag komt naast je bestaande pakketten te staan en neemt het stap voor stap over. Schuif zelf.', 'The new layer sits next to your existing packages and takes over step by step. Try the slider.'))}
<div class="overgang" data-overgang>
<p class="overgang__label">{t('Wat je vandaag hebt', 'What you have today')}</p>
<ul><li data-oud="1">CRM</li><li data-oud="2">{t('Planning', 'Planning')}</li><li data-oud="3">{t('Voorraad', 'Stock')}</li><li class="blijft">{t('Boek&shy;houding', 'Accounting')}</li></ul>
<label class="sr" for="fase">{t('Fase van de overgang', 'Phase of the transition')}</label><input id="fase" type="range" min="0" max="3" step="1" value="0">
<p class="overgang__label">{t('Je eigen laag', 'Your own layer')}</p>
<ul><li data-nieuw="1">{t('Klanten', 'Customers')}</li><li data-nieuw="2">{t('Planning', 'Planning')}</li><li data-nieuw="3">{t('Voorraad', 'Stock')}</li><li data-nieuw="1">{t('Koppeling', 'Connection')}</li></ul>
<div class="wissel" aria-live="polite"><p data-fase>{t('Vandaag: vier pakketten die elkaar amper kennen.', 'Today: four packages that barely know each other.')}</p><p data-fase>{t('De nieuwe laag neemt je klanten over. Het oude CRM kan uit, de rest draait gewoon door.', 'The new layer takes over your customers. The old CRM can be switched off, the rest keeps running.')}</p><p data-fase>{t('Dan de planning. Oud en nieuw blijven intussen gelijklopen.', 'Then the planning. Old and new stay in sync in the meantime.')}</p><p data-fase>{t('Dan de voorraad. Je boekhoudpakket blijft staan, en is nu gekoppeld.', 'Then stock. Your accounting package stays, and is now connected.')}</p></div></div>
<p class="groot" style="margin-top:clamp(36px,5vw,64px)">{t('Boekhouding, kassa, loonberekening en HR herbouwen we niet. Daar zit te veel wetgeving in. Die pakketten koppelen we.', 'We don’t rebuild accounting, point of sale, payroll or HR. There is too much legislation in them. We connect those packages.')}</p></section>

<section class="vak vak--greige" id="huis">{kop(t('Van wie is wat?', 'Who owns what?'), t('Het intellectueel eigendom van je oplossing gaat naar jou. Zo is het huis ingedeeld.', 'The intellectual property of your solution goes to you. This is how the house is laid out.'))}
<div class="huis"><h3>{t('Jouw omgeving', 'Your environment')}</h3><div class="huis__rooster">
<div><h3>{t('Jouw uitbreidingen', 'Your extensions')}</h3><p>{t('Bouw zelf verder, met je eigen mensen of met AI. Wat je hier verandert, raakt de kern niet.', 'Keep building yourself, with your own people or with AI. What you change here doesn’t touch the core.')}</p></div>
<div class="kern"><h3>{t('De kern', 'The core')}</h3><p>{t('Hier zit het fundament van je oplossing. Wij houden het veilig met beveiligingspatches. Pas je de kern zelf aan, dan neem je dat stuk over.', 'This holds the foundation of your solution. We keep it safe with security patches. If you change the core yourself, you take over that part.')}</p></div>
<div><h3>{t('Jouw pakketten', 'Your packages')}</h3><p>{t('Boekhouding, loon, kassa: wat gespecialiseerd is, blijft bestaan en praat mee.', 'Accounting, payroll, point of sale: what is specialised stays, and joins the conversation.')}</p></div></div></div>
<dl class="feiten" style="margin-top:clamp(36px,5vw,64px)"><div><dt>{t('Geen helpdeskcontract', 'No helpdesk contract')}</dt><dd>{t('Je kan altijd bellen en we helpen graag. We bouwen het zo dat je ons niet elke dag nodig hebt.', 'You can always call and we are glad to help. We build it so you don’t need us every day.')}</dd></div>
<div><dt>{t('Met AI gebouwd', 'Built with AI')}</dt><dd>{t('Dat wil niet zeggen dat het op AI draait. Vaak is gewone software genoeg.', 'That doesn’t mean it runs on AI. Ordinary software is often enough.')}</dd></div>
<div><dt>{t('Voor je CTO', 'For your CTO')}</dt><dd>{t('Lagen, hosting en verantwoordelijkheden staan apart.', 'Layers, hosting and responsibilities have their own page.')} <a class="verder" href="{p.naar('architectuur')}">{t('Bekijk de architectuur', 'See the architecture')}</a></dd></div></dl></section>
{slot(p, t('Welk pakket duwt jou in een doos?', 'Which package is boxing you in?'), 'maat')}"""
    return (t("Op maat | Brainwolves", "Tailor-made | Brainwolves"), t("Een eigen ERP, CRM of planning die je werk volgt. Stap voor stap, zonder big bang, en van jou.", "Your own ERP, CRM or planning that follows your work. Step by step, no big bang, and yours."), main)


# ---------------------------------------------------------------- mensen
def mensen(p):
    t = p.t
    vragen = [
        (t("«Wat doe ik nog, als AI een deel van mijn werk doet?»", "“What do I still do, if AI does part of my job?”"), t("Per rol leggen we vast wat verandert, wat blijft en wat je erbij leert. Vóór de bouw, niet erna.", "For each role we set out what changes, what stays and what you will learn. Before building, not after.")),
        (t("«Is mijn ervaring straks nog iets waard?»", "“Will my experience still be worth anything?”"), t("Net wel. Wie het werk al jaren doet, kent de uitzonderingen die in geen enkele procedure staan. Daar begint onze analyse.", "It will. Whoever has done the work for years knows the exceptions that no procedure mentions. That is where our analysis begins.")),
        (t("«Moet ik alweer een nieuw systeem leren?»", "“Do I have to learn yet another system?”"), t("Zo weinig mogelijk. We vertrekken van hoe je nu werkt. Is een geprinte lijst naast de machine de handigste vorm, dan wordt het een geprinte lijst.", "As little as possible. We start from how you work now. If a printed list next to the machine is the handiest form, then a printed list it is.")),
        (t("«Wie beslist er straks: ik of het systeem?»", "“Who decides from now on: me or the system?”"), t("Een mens, en vooraf staat vast wie. We schrijven op wie beslist, wie controleert en wat er gebeurt als het systeem zich vergist.", "A person, and it is settled in advance who. We write down who decides, who checks and what happens when the system gets it wrong.")),
        (t("«Gaat dit niet te snel?»", "“Isn’t this going too fast?”"), t("Te veel in één keer werkt niet, ook niet met een goede tool. We brengen verandering in stappen die je team aankan.", "Too much at once doesn’t work, not even with a good tool. We bring change in steps your team can handle.")),
    ]
    vr = "".join(f"<details><summary>{a}</summary><div><p>{b}</p></div></details>" for a, b in vragen)
    main = f"""<section class="sub sub--lijn"><div class="sub__tekst"><h1>{t('De beste technologie valt niet op.', 'The best technology goes unnoticed.')}</h1>
<p class="groot">{t('Mensen hoeven niet te wennen aan een systeem. Het systeem moet verdwijnen in hun werk. Daarom begint adoptie bij ons op dag één.', 'People shouldn’t have to get used to a system. The system should disappear into their work. That is why adoption starts on day one.')}</p></div>
<canvas data-lijn="verdwijn" role="img" aria-label="{t('Een dikke, verwarde lijn die steeds dunner en rechter wordt', 'A thick, tangled line that becomes ever thinner and straighter')}"></canvas>
<p class="eind"><span>{t('Vandaag loopt de technologie in de weg', 'Today the technology gets in the way')}</span><span>{t('Straks werkt ze, en denk je er niet meer aan', 'Soon it just works, and you stop thinking about it')}</span></p></section>
<section class="vak">{kop(t('Wat mensen zich afvragen.', 'What people wonder.'), t('Een nieuwe tool installeren lukt in een week. Anders gaan werken niet. Deze vragen horen dus op tafel, ook als niemand ze hardop stelt.', 'Installing a new tool takes a week. Working differently takes longer. So these questions belong on the table, even when nobody asks them out loud.'))}<div class="vragen">{vr}</div></section>
<section class="vak vak--greige">{kop(t('Vier dingen die we altijd doen.', 'Four things we always do.'))}
<dl class="feiten feiten--4"><div><svg viewBox="0 0 200 58" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><path d="M4 6C54 6 54 29 98 29H196M4 52C54 52 54 29 98 29"/></svg><dt>{t('Samen analyseren', 'Analyse together')}</dt><dd>{t('Wie het werk doet, kent de omwegen het best. En wie mee ontwerpt, staat achter het resultaat.', 'Those who do the work know the detours best. And those who help design it stand behind the result.')}</dd></div>
<div><svg viewBox="0 0 200 58" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><path d="M4 16H112M88 44H196"/></svg><dt>{t('Het gesprek voeren', 'Have the conversation')}</dt><dd>{t('Onzekerheid over een rol of een job praten we niet weg. We bespreken ze, samen met de leidinggevende.', 'We don’t talk away uncertainty about a role or a job. We discuss it, together with the team lead.')}</dd></div>
<div><svg viewBox="0 0 200 58" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><path d="M4 6H84M58 29H150M120 52H196"/></svg><dt>{t('Rollen uitschrijven', 'Spell out the roles')}</dt><dd>{t('Iedereen weet vooraf wat verandert, wat blijft en waar hulp zit.', 'Everyone knows beforehand what changes, what stays and where to find help.')}</dd></div>
<div><svg viewBox="0 0 200 58" preserveAspectRatio="xMinYMid meet" aria-hidden="true"><path d="M4 52H52V37H100V22H148V7H196"/></svg><dt>{t('Oefenen in het echt', 'Practise for real')}</dt><dd>{t('In kleine stappen, op het eigen werk, met ruimte om fouten te maken.', 'In small steps, on your own work, with room to make mistakes.')}</dd></div></dl>
<p style="margin-top:12px"><a class="verder" href="{p.naar('workshops')}">{t('Bekijk de workshops en trainingen', 'See the workshops and training')}</a></p></section>
{slot(p, t('Waar wringt het bij je team?', 'Where does it pinch for your team?'))}"""
    return (t("Mensen | Brainwolves", "People | Brainwolves"), t("Adoptie lukt als de technologie verdwijnt in het werk. Zo nemen we je mensen mee.", "Adoption works when technology disappears into the work. This is how we bring your people along."), main)


# ---------------------------------------------------------------- workshops
def workshops(p):
    t = p.t
    halve, dag = t("Halve dag", "Half a day"), t("Eén dag", "One day")
    groepen = [
        ("Workshops", [
            (t("Eén proces onder de loep", "One process under the microscope"), halve, 30, t("Met de mensen die het werk doen tekenen we één proces uit zoals het echt loopt. Samen zoeken we de stappen die alleen nog bestaan omdat het vroeger niet anders kon.", "With the people who do the work, we draw one process as it really runs. Together we look for the steps that only exist because there used to be no other way."),
             t("Een team van 6 tot 12 mensen, met minstens één beslisser", "A team of 6 to 12 people, with at least one decision-maker"), t("Een beeld van het proces, de omwegen en de drie kansen die eerst tellen", "A picture of the process, the detours and the three opportunities that come first")),
            (t("AI-strategie en roadmap voor de directie", "AI strategy and roadmap for management"), dag, 55, t("Er zijn overal AI-ideeën, maar geen gedeelde koers. We vertalen je doelen en knelpunten naar een eerste roadmap, met een niet-nu-lijst.", "There are AI ideas everywhere, but no shared course. We turn your goals and bottlenecks into a first roadmap, with a not-now list."),
             t("Directie- en managementteams", "Executive and management teams"), t("Een roadmap die de directie draagt, en de knopen die nog doorgehakt moeten worden", "A roadmap that management stands behind, and the decisions still to be made")),
            (t("Verandering die mensen dragen", "Change that people support"), halve, 30, t("Voor wie een team door een verandering loodst. Wat doet ze met iemands rol, trots en zekerheid, en hoe betrek je mensen op tijd?", "For those guiding a team through change. What does it do to someone's role, pride and security, and how do you involve people in time?"),
             t("Leidinggevenden en HR, 6 tot 14 deelnemers", "Team leads and HR, 6 to 14 participants"), t("Een aanpak per team: wie betrek je wanneer, en wat bespreek je", "An approach per team: who you involve when, and what you discuss")),
        ]),
        (t("Trainingen", "Training"), [
            (t("Werken met AI, de basis", "Working with AI, the basics"), dag, 55, t("Je leert je vraag goed stellen, begrijpt hoe modellen werken en gebruikt AI als een goede collega die je ook mag tegenspreken.", "You learn to ask your question well, understand how models work and use AI as a good colleague you are allowed to contradict."),
             t("Wie AI dagelijks gebruikt of wil gebruiken, tot 12 deelnemers", "Anyone who uses AI daily or wants to, up to 12 participants"), t("Eigen werkvragen beter opgelost, en het oog om fouten te zien", "Your own work questions solved better, and an eye for mistakes")),
            (t("AI in je eigen processen", "AI in your own processes"), dag, 55, t("Het vervolg op de basis, ongeveer vier weken later. Waar neemt AI een stap over, waar beslist een mens, en hoe controleer je het resultaat?", "The follow-up to the basics, about four weeks later. Where does AI take over a step, where does a person decide, and how do you check the result?"),
             t("Sleutelgebruikers en procesverantwoordelijken, tot 10 deelnemers", "Key users and process owners, up to 10 participants"), t("Een uitgewerkte toepassing op één eigen proces", "A worked-out application on one of your own processes")),
        ]),
        (t("Keynote en coaching", "Keynote and coaching"), [
            (t("Keynote: het brein op AI", "Keynote: the brain on AI"), t("45 tot 60 minuten", "45 to 60 minutes"), 9, t("Wat houdt mensen tegen, en wat wordt mogelijk als mens en AI samenwerken?", "What holds people back, and what becomes possible when people and AI work together?"),
             t("Directieteams, personeelsdagen, ondernemersclubs en sectorevents", "Executive teams, staff days, business clubs and industry events"), t("Een gedeelde taal, en drie vragen om in je eigen organisatie te stellen", "A shared language, and three questions to ask in your own organisation")),
            (t("Coaching: leidinggeven wanneer AI meewerkt", "Coaching: leading when AI works alongside you"), t("5 sessies, 3 maanden", "5 sessions, 3 months"), 100, t("Een klankbord voor moeilijke keuzes, weerstand en eigenaarschap, in vijf sessies van 90 minuten.", "A sounding board for hard choices, resistance and ownership, in five 90-minute sessions."),
             t("Zaakvoerders, directieleden en leidinggevenden, alleen of als team", "Business owners, executives and team leads, individually or as a team"), t("Meer rust en richting in je eigen keuzes, en een aanpak voor je team", "More calm and direction in your own choices, and an approach for your team")),
        ]),
    ]
    uit = ""
    for g, items in groepen:
        uit += f'<h2 class="groepkop" style="font-size:clamp(28px,3vw,42px)">{g}</h2><div class="duur">'
        for n, d, b, txt, voor, mee in items:
            uit += f"""<details><summary><h3>{n}</h3><span class="duur__spoor" aria-hidden="true"><i style="--b:{b}%"></i></span><span class="duur__tijd">{d}</span></summary>
<div class="duur__meer"><p>{txt}</p><dl><dt>{t('Voor wie', 'For whom')}</dt><dd>{voor}</dd><dt>{t('Je gaat buiten met', 'You leave with')}</dt><dd>{mee}</dd><dt>{t('Prijs', 'Price')}</dt><dd>{t('Op aanvraag', 'On request')}</dd></dl></div></details>"""
        uit += "</div>"
    main = f"""<section class="sub"><div class="sub__tekst"><h1>{t('Leren denken en beslissen met AI.', 'Learning to think and decide with AI.')}</h1>
<p class="groot">{t('Van een keynote van een uur tot een traject van drie maanden. Bij jou ter plaatse, in het Nederlands of het Engels. Hoe langer de balk, hoe meer tijd het vraagt.', 'From a one-hour keynote to a three-month programme. At your place, in Dutch or English. The longer the bar, the more time it takes.')}</p></div></section>
<section class="vak"><div>{uit}</div></section>
{slot(p, t('Iets op maat van je team?', 'Something made for your team?'), 'workshop')}"""
    return (t("Workshops en trainingen | Brainwolves", "Workshops and training | Brainwolves"), t("Keynotes, workshops, trainingen en coaching om te leren denken en beslissen met AI.", "Keynotes, workshops, training and coaching to learn to think and decide with AI."), main)


# ---------------------------------------------------------------- architectuur
def architectuur(p):
    t = p.t
    lagen = [
        (t("Schermen en berichten", "Screens and messages"), t("Laptop, gsm, tablet of chat", "Laptop, phone, tablet or chat"), t("De front-end is in React gebouwd en is het deel dat per klant het meest verschilt. Hoe mensen ermee werken, bepaalt wat eronder komt.", "The front end is built in React and is the part that differs most per client. How people work with it determines what goes underneath.")),
        (t("Aanmelden", "Sign-in"), t("Koppelt met de login die je al hebt", "Connects to the login you already have"), t("Er zit altijd een identity provider tussen. Zo gebruiken je mensen hun bestaande account en beheer je de toegang op één plek.", "There is always an identity provider in between. Your people use their existing account and you manage access in one place.")),
        (t("Toepassing", "Application"), t("Een vaste kern, met ruimte voor uitbreidingen", "A stable core, with room for extensions"), t("Een back-end in TypeScript. Jouw uitbreidingen draaien in een afgeschermd deel, zodat ze de kern niet kunnen breken.", "A TypeScript back end. Your extensions run in a separate, shielded part so they can't break the core.")),
        (t("Data", "Data"), t("Eén ruggengraat voor je pakketten", "One backbone for your packages"), t("Een Postgres-databank waarin je gegevens samenkomen. Een vertaallaag houdt ze in twee richtingen gelijk met de pakketten die blijven staan.", "A Postgres database where your data comes together. A translation layer keeps it in sync, both ways, with the packages that stay.")),
        (t("Infrastructuur", "Infrastructure"), t("Draait waar jij wil", "Runs where you want"), t("Docker-containers op Kubernetes, bij Amazon, Google, Azure, OVH of DigitalOcean. Installaties en updates verlopen geautomatiseerd.", "Docker containers on Kubernetes, with Amazon, Google, Azure, OVH or DigitalOcean. Deployments and updates are automated.")),
    ]
    lg = "".join(f'<li><button type="button" aria-expanded="{"true" if i == 0 else "false"}"><b>{a}</b><span>{b}</span></button><p>{c}</p></li>' for i, (a, b, c) in enumerate(lagen))
    keten = [
        (t("Analyse", "Analysis"), t("Hoe het werk loopt en wat er moet veranderen.", "How the work runs and what has to change.")),
        (t("Specificatie", "Specification"), t("De analyse wordt een precieze beschrijving. Een mens keurt ze goed.", "The analysis becomes a precise description. A person approves it.")),
        (t("Bouw", "Build"), t("AI schrijft code en tests, binnen een architectuur die we kennen.", "AI writes code and tests, within an architecture we know.")),
        (t("Controle", "Review"), t("Een mens kijkt de code na voor ze verder mag.", "A person reviews the code before it moves on.")),
        (t("Oplevering", "Delivery"), t("Geautomatiseerd naar jouw omgeving. Jij krijgt de sleutels.", "Automatically into your environment. You get the keys.")),
    ]
    kt = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in keten)
    wij, jij = t("Wij", "Us"), t("Jij", "You")
    rijen = [
        (t("Beveiligingspatches voor de kern", "Security patches for the core"), wij, t("Ook na de oplevering.", "Also after delivery.")),
        (t("Correcte installatie", "Correct installation"), wij, t("Daarna geven we de sleutels af.", "After that we hand over the keys.")),
        (t("Hosting, netwerk en firewall", "Hosting, network and firewall"), jij, t("Zelf, of via je IT-partner.", "Yourself, or through your IT partner.")),
        (t("Back-up en hersteltijd", "Backup and recovery time"), jij, t("Jij bepaalt hoeveel stilstand en dataverlies je kan dragen.", "You decide how much downtime and data loss you can bear.")),
        (t("Eigen uitbreidingen", "Your own extensions"), jij, t("Vrij te bouwen in het afgeschermde deel.", "Free to build in the shielded part.")),
        (t("Grote nieuwe versies", "Major new versions"), t("Samen", "Together"), t("Een upgrade met nieuwe functies is een nieuwe opdracht.", "An upgrade with new features is a new assignment.")),
    ]
    tb = "".join(f'<tr><th scope="row">{a}</th><td class="wie{" wie--wij" if b == wij else ""}">{b}</td><td>{c}</td></tr>' for a, b, c in rijen)
    main = f"""<section class="sub"><div class="sub__tekst"><h1>{t('Voor wie onder de motorkap kijkt.', 'For those who look under the bonnet.')}</h1>
<p class="groot">{t('De rest van de site gaat over je bedrijf. Deze pagina is voor je CTO of je IT-partner: hoe we bouwen, waar het draait en wie waarvoor instaat.', 'The rest of this site is about your company. This page is for your CTO or IT partner: how we build, where it runs and who is responsible for what.')}</p></div></section>
<section class="vak">{kop(t('Vijf lagen, elke keer dezelfde basis.', 'Five layers, always the same foundation.'), t('De bovenkant is bij elke klant anders. De lagen voor data en beveiliging zijn overal gelijk, zodat één patch overal past. Open een laag.', 'The top is different for every client. The data and security layers are the same everywhere, so one patch fits all. Open a layer.'))}<ol class="lagen" data-lagen>{lg}</ol></section>
<section class="vak vak--greige">{kop(t('Van analyse naar code.', 'From analysis to code.'), t('AI bouwt mee. Een mens keurt twee keer: eerst het plan, dan de code.', 'AI helps build. A person approves twice: first the plan, then the code.'))}<ol class="keten">{kt}</ol></section>
<section class="vak">{kop(t('Wie doet wat?', 'Who does what?'))}<table class="tabel"><thead><tr><th scope="col">{t('Onderdeel', 'Part')}</th><th scope="col">{t('Wie', 'Who')}</th><th scope="col">{t('Afspraak', 'Agreement')}</th></tr></thead><tbody>{tb}</tbody></table></section>
<section class="vak op-nacht">{kop(t('Beveiliging hoort er gewoon bij.', 'Security is simply part of it.'))}
<dl class="feiten feiten--4"><div><dt>CyFun Basic</dt><dd>{t('De maatregelen van het Centrum voor Cybersecurity België zijn onze leidraad bij het bouwen. Ook intern werken we ernaartoe.', 'The measures of the Centre for Cybersecurity Belgium guide how we build. We are working towards them internally too.')}</dd></div>
<div><dt>NIS2</dt><dd>{t('Val je eronder, dan moet je ook je leveranciers beoordelen. We helpen je aan de antwoorden over onze kant.', 'If it applies to you, you have to assess your suppliers too. We help you with the answers about our side.')}</dd></div>
<div><dt>{t('Toegang', 'Access')}</dt><dd>{t('Onze afspraak: toegang per project, en na afloop trekken we die weer in.', 'Our rule: access per project, withdrawn once the project ends.')}</dd></div>
<div><dt>{t('Data en AI', 'Data and AI')}</dt><dd>{t('Onze afspraak: klantdata gaat alleen naar AI-diensten met een verwerkersovereenkomst, die er niet op trainen.', 'Our rule: client data only goes to AI services with a data processing agreement that do not train on it.')}</dd></div></dl></section>
{slot(p, t('Technische vragen? Jan praat graag mee.', 'Technical questions? Jan is happy to talk.'), 'maat')}"""
    return (t("Architectuur en beveiliging | Brainwolves", "Architecture and security | Brainwolves"), t("Hoe Brainwolves bouwt: vijf lagen, menselijke controle en heldere verantwoordelijkheden.", "How Brainwolves builds: five layers, human review and clear responsibilities."), main)


# ---------------------------------------------------------------- faq
def faq(p):
    t = p.t

    def l(k, nl, en, anker=""):
        return f'<a class="verder" href="{p.naar(k, anker)}">{t(nl, en)}</a>'
    vragen = [
        (t("Wanneer bel ik Brainwolves?", "When do I call Brainwolves?"), t("Als een proces stroef loopt, een pakket niet meer past of er een beslissing over AI of software op tafel ligt. Hoe vroeger, hoe beter: vóór de bouw valt er nog het meest te kiezen.", "When a process is sticky, a package no longer fits or there is a decision about AI or software on the table. The earlier the better: before building, there is still the most to choose.")),
        (t("Wat gebeurt er in het eerste gesprek?", "What happens in the first conversation?"), t("Je vertelt waar het vastloopt, wij stellen vragen en zeggen waar we zouden beginnen. Het duurt 30 minuten en is gratis.", "You tell us where it gets stuck, we ask questions and say where we would start. It takes 30 minutes and is free.")),
        (t("Bouwen jullie zelf?", "Do you build yourselves?"), t("Ja. We analyseren, helpen kiezen en beslissen, en bouwen daarna de oplossing. Voor wat we niet zelf doen, zoals IT-beheer of boekhoudsoftware, zoeken we een partner die we vertrouwen.", "Yes. We analyse, help you choose and decide, and then build the solution. For what we don't do ourselves, such as IT management or accounting software, we find a partner we trust.")),
        (t("Kan ik ook alleen de analyse laten doen?", "Can I have just the analysis done?"), t("Ja. Na elke stap beslis je of we verdergaan.", "Yes. After every step you decide whether we go on.") + " " + l("aanpak", "Bekijk de zes stappen", "See the six steps")),
        (t("Vervangen jullie ons ERP?", "Will you replace our ERP?"), t("Dat kan, maar niet in één keer. Een eigen laag neemt het stap voor stap over, terwijl je pakketten blijven draaien.", "We can, but not in one go. A layer of your own takes over step by step while your packages keep running.") + " " + l("maat", "Zo werkt de overgang", "How the transition works")),
        (t("Wat bouwen jullie niet?", "What don't you build?"), t("Boekhouding, kassa, loonberekening en HR. Daar zit veel wetgeving in die voortdurend verandert. We koppelen die pakketten aan je oplossing.", "Accounting, point of sale, payroll and HR. They contain a lot of legislation that keeps changing. We connect those packages to your solution.")),
        (t("Van wie is de oplossing?", "Who owns the solution?"), t("Van jou. Het intellectueel eigendom gaat naar jou, er is geen licentie en je mag er zelf op verder bouwen.", "You do. The intellectual property goes to you, there is no licence and you are free to build on it.") + " " + l("maat", "Van wie is wat?", "Who owns what?", "#huis")),
        (t("Wat als er iets misloopt?", "What if something goes wrong?"), t("Je kan altijd bellen. Beveiligingspatches leveren we sowieso. Een helpdesk die dag en nacht klaarstaat, zijn we niet.", "You can always call. We supply security patches in any case. We are not a round-the-clock helpdesk.")),
        (t("Wat kost het?", "What does it cost?"), t("Dat hangt af van hoe groot en hoe complex je werking is, hoeveel locaties je hebt en hoeveel mensen ermee werken. Je krijgt altijd een voorstel op papier voor we beginnen.", "That depends on how large and how complex your operations are, how many sites you have and how many people are involved. You always get a written proposal before we start.")),
        (t("We hebben nog geen AI-strategie. Is dat een probleem?", "We don't have an AI strategy yet. Is that a problem?"), t("Nee. Die komt uit de analyse: we vertrekken van je werk en zetten de kansen op volgorde. Zo wordt je strategie een lijst van beslissingen in plaats van een visietekst.", "No. It comes out of the analysis: we start from your work and put the opportunities in order. That makes your strategy a list of decisions instead of a vision statement.")),
        (t("Hoe krijgen jullie medewerkers mee?", "How do you get staff on board?"), t("Door ze vanaf de analyse te betrekken en de technologie zo onzichtbaar mogelijk te maken.", "By involving them from the analysis onwards and making the technology as invisible as possible.") + " " + l("mensen", "Meer over mensen", "More about people")),
        (t("Wie blijft verantwoordelijk als AI meebeslist?", "Who stays responsible when AI helps decide?"), t("Een mens, en vooraf staat vast wie. Rollen, goedkeuring en wat er gebeurt bij een fout schrijven we uit voor er gebouwd wordt.", "A person, and it is settled in advance who. We write out roles, approval and what happens when something goes wrong before anything is built.")),
        (t("Is het veilig?", "Is it secure?"), t("Beveiliging zit in elke laag van wat we bouwen.", "Security is built into every layer.") + " " + l("architectuur", "Bekijk de architectuur", "See the architecture")),
    ]
    vr = "".join(f"<details><summary>{a}</summary><div><p>{b}</p></div></details>" for a, b in vragen)
    main = f"""<section class="sub"><div class="sub__tekst"><h1>{t('Wat je ons eerst vraagt.', 'What you ask us first.')}</h1></div></section>
<section class="vak"><div class="vragen vragen--klein">{vr}</div></section>
{slot(p, t('Staat je vraag er niet bij?', 'Is your question missing?'))}"""
    return (t("Veelgestelde vragen | Brainwolves", "Frequently asked questions | Brainwolves"), t("Antwoorden over analyse, maatwerk, eigendom, prijs en beveiliging.", "Answers about analysis, tailor-made solutions, ownership, price and security."), main)


MAKERS = {"home": home, "aanpak": aanpak, "maat": maat, "mensen": mensen, "workshops": workshops, "architectuur": architectuur, "faq": faq}

if __name__ == "__main__":
    for sleutel, maker in MAKERS.items():
        for taal in ("nl", "en"):
            p = Pagina(sleutel, taal)
            doel = BASIS / p.map / "index.html"
            doel.parent.mkdir(parents=True, exist_ok=True)
            doel.write_text(schil(p, *maker(p)), encoding="utf-8")
            print(doel.relative_to(BASIS))
