"""Inhoud van de subpagina's Aanpak en Mensen (preview)."""

CTA = "../?onderwerp=Verhelderingsgesprek#boek"

SUB_CSS = """<style>
.sub-kop{padding-top:150px;padding-bottom:56px}
.sub-kop h1{font-size:var(--kop);line-height:1.04;letter-spacing:-.02em;margin:0 0 22px}
.sub-nav{margin-top:28px;font-weight:700;display:flex;gap:10px;flex-wrap:wrap}
.sub-nav a{color:#CC0000;text-decoration:none}
.stapblok{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:56px;align-items:start}
@media (max-width:900px){.stapblok{grid-template-columns:1fr;gap:28px}}
.stapblok__num{font-size:15px;font-weight:800;letter-spacing:.06em;color:#CC0000;margin:0 0 6px}
.stapblok__fase{font-size:12px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#6e6e6e;margin:0 0 18px}
.stapblok h2{margin:0 0 16px}
.stapblok p{margin:0 0 14px}
.stapblok ol,.stapblok ul{margin:0 0 14px;padding-left:20px}.stapblok li{margin:6px 0}
.feitkaart{background:#fff;border:1px solid #E4E2DF;border-top:3px solid #CC0000;border-radius:3px;padding:26px 24px}
.feitkaart dl{display:grid;grid-template-columns:auto 1fr;gap:10px 18px;margin:0;font-size:15px;line-height:1.5}
.feitkaart dt{font-weight:800;color:#1A1A1A}.feitkaart dd{margin:0;color:#3D3D3D}
.feitkaart dd ul{margin:0;padding-left:18px}
@media (max-width:480px){.feitkaart dl{grid-template-columns:1fr;gap:2px}.feitkaart dd{margin-bottom:10px}}
.verder{margin-top:28px;font-weight:700}.verder a{color:#CC0000}
</style>"""


def kop(kicker, h1, lede, nav=None):
    n = ""
    if nav:
        n = '<p class="sub-nav">' + " · ".join(f'<a href="#{i}">{t}</a>' for i, t in nav) + "</p>"
    return (f'<section class="band band--greige sub-kop"><div class="wrap">'
            f'<p class="kicker"><span class="kicker__rule"></span><span>{kicker}</span></p>'
            f'<div class="lede lede--breed"><h1>{h1}</h1>{"".join(f"<p>{p}</p>" for p in lede)}</div>{n}</div></section>')


def stap(id_, kleur, num, fase, h2, tekst, feiten):
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in feiten)
    return (f'<section class="band band--{kleur}" id="{id_}"><div class="wrap"><div class="stapblok">'
            f'<div><p class="stapblok__num">{num}</p>{f"<p class=stapblok__fase>{fase}</p>" if fase else ""}<h2>{h2}</h2>{tekst}</div>'
            f'<div class="feitkaart"><dl>{dl}</dl></div></div></div></section>')


def slot(h2, tekst, knop="Plan een verhelderingsgesprek"):
    return (f'<section class="band band--greige"><div class="wrap"><div class="lede lede--breed"><h2>{h2}</h2><p>{tekst}</p></div>'
            f'<p class="band__actie"><a class="btn btn--primary" href="{CTA}">{knop}</a></p></div></section>')


def ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def aanpak_html(band):
    out = [kop("Aanpak · The Decision Framework",
               "Eerst doorgronden. Dan beslissen. Dan pas bouwen.",
               ["AI maakt bouwen snel en goedkoop. Daardoor is de verleiding groot om meteen te bouwen, en zo een omweg te automatiseren die er alleen nog staat omwille van een beperking van vroeger.",
                "Onze aanpak draait die volgorde om. Het zwaartepunt ligt bij de doorlichting, en na elke stap beslis jij of we verdergaan: bouwen, aanpassen, uitstellen of stoppen."],
               [("gesprek", "00 Gesprek"), ("doorlichting", "01 Doorlichting"), ("bewijs", "02 Herontwerp en bewijs"),
                ("verankeren", "03 Verankeren"), ("roadmap", "Roadmap")])]
    out.append(stap("gesprek", "light", "00", "Gratis", "Verhelderingsgesprek",
        "<p>Je vertelt waar je op vastloopt: een proces dat stroef loopt, een beslissing die je moet nemen, een voorstel van een leverancier of gewoon een onbehaaglijk gevoel over AI.</p>"
        "<p>Wij stellen de vragen die een doorlichting ook zou stellen. Vaak zie je daar al een omweg die niet meer nodig is.</p>",
        [("Met wie", "Jij, en iemand van de roedel"), ("Duur", "30 minuten, online of bij jou"), ("Prijs", "Gratis, zonder verplichting"),
         ("Je krijgt", "Onze eerlijke eerste lezing: waar wij zouden starten, en wanneer je ons niet nodig hebt")]))
    out.append(stap("doorlichting", "greige", "01", "The Decision Sprint · Van ruis naar richting", "Doorlichting",
        "<p>Een grondige business- en procesanalyse. We kijken niet naar wat een tool kan, maar naar hoe het werk vandaag écht loopt, en waarom.</p>"
        "<ol><li><b>Gesprekken</b> met directie, medewerkers en klanten. De mensen die het werk doen, kennen de omwegen het best.</li>"
        "<li><b>Het werk in kaart</b>, voor de processen die jij kiest: zoals het écht loopt, niet zoals het in de procedure staat.</li>"
        "<li><b>Per stap de vraag waarom.</b> Welke beperking zat erachter, en bestaat die nog?</li>"
        "<li><b>Knopen doorhakken</b> met de directie: wat eerst, wat later, wat niet.</li>"
        "<li><b>Een AI-strategie en roadmap</b> die vertrekt bij je processen en beslissingen, met een expliciete niet-nu-lijst.</li></ol>",
        [("Met wie", "Directie, medewerkers die het werk doen, en waar het past klanten"),
         ("Je krijgt", ul("het werk zoals het écht loopt", "de omwegen op een rij, met wat ze kosten", "de knopen die doorgehakt moeten worden",
                          "een AI-strategie en roadmap, met een niet-nu-lijst", "een bestek dat elke bouwer kan uitvoeren")),
         ("Prijs", "Vaste prijs, vooraf afgesproken"),
         ("Daarna beslis je", "Bouwen, aanpassen, uitstellen of stoppen. Een goed onderbouwde «niet nu» is ook een resultaat.")]))
    out.append(stap("bewijs", "light", "02", "The Decision Proof · Van richting naar bewijs", "Herontwerp en bewijs",
        "<p>Eerst het werk herontwerpen, dan pas iets bouwen. We ontwerpen de nieuwe workflow, de rollen en de beslisrechten: wie beslist, wie controleert, wie tekent als AI meewerkt.</p>"
        "<p>Daarna bouwen of begeleiden we het kleinste werkende concept en testen het in de echte werkomgeving, met de mensen die er straks mee werken. De succes- en stopcriteria leggen we vooraf vast.</p>",
        [("Met wie", "Het team dat met het nieuwe werk aan de slag gaat, en een beslisser"),
         ("Wat we meten", "Wat verandert in gebruik, tijd, kwaliteit en beslissingen, tegen de criteria die vooraf vastlagen"),
         ("Je krijgt", "Bewijs dat de oplossing niet alleen werkt als prototype, maar ook in de praktijk standhoudt. Of het bewijs dat ze dat niet doet, vóór je groot investeert."),
         ("Daarna beslis je", "Opschalen, bijsturen, uitstellen of stoppen")]))
    out.append(stap("verankeren", "greige", "03", "Human &amp; AI Decision Engine · Van bewijs naar rendement", "Verankeren",
        "<p>Wat werkt, maken we blijvend. Er wordt gebouwd: soms door ons, soms door een partner. We zeggen vooraf wie bouwt en waarom, en je bent nooit verplicht om met ons verder te gaan.</p>"
        "<p>We leggen rollen, workflows, beslisrechten, governance en feedback vast, en begeleiden je medewerkers in hun transitie, ook op psychosociaal vlak, tot het nieuwe werk vanzelf loopt.</p>"
        '<p class="verder"><a href="../mensen/">Hoe we mensen meenemen →</a></p>',
        [("Met wie", "Directie, leidinggevenden, de teams die het werk doen, en de bouwer"),
         ("Wie bouwt", "Wij, als de situatie het toelaat, of een gespecialiseerde partner. De keuze volgt uit de analyse."),
         ("Je krijgt", "Werk dat anders loopt en blijft lopen, en een organisatie die klaar is voor de volgende stap")]))
    out.append(stap("roadmap", "light", "∞", "Doorlopend", "Samen aan je AI-strategie en roadmap",
        "<p>Het landschap verandert elk kwartaal. Een roadmap die in een la ligt, is na een halfjaar achterhaald.</p>"
        "<p>Daarom houden we hem samen levend: welke beperking is verdwenen, wat werd volwassen genoeg, wat mag van de niet-nu-lijst, en wat moet er net op.</p>",
        [("Ritme", "Desgewenst elk kwartaal een herziening met de directie"),
         ("Je krijgt", "Een bijgewerkte roadmap en niet-nu-lijst, en de beslissingen die nu op tafel horen")]))
    out.append(slot("Je hebt niets te verliezen. Hooguit een omweg.",
        "Begin met een gratis verhelderingsgesprek van 30 minuten. Je krijgt onze eerlijke eerste lezing, ook als je ons niet nodig hebt."))
    return "".join(out)


def mensen_html(band):
    out = [kop("Mensen in verandering",
               "Een nieuwe werkwijze slaagt pas als je mensen er zelf in mee willen.",
               ["Een nieuwe tool installeren lukt in een week. Een organisatie die anders gaat werken, niet. Als werk verandert, verandert ook iets aan hoe mensen zich voelen: zeker over hun job, trots op hun vak, controle over hun dag.",
                "Daarom kijken we ook op psychosociaal niveau naar de verandering. Hoe betrekken we medewerkers in hun eigen transitie, zodat ze die mee vormgeven in plaats van ondergaan?"],
               [("voelen", "Wat mensen voelen"), ("betrekken", "Hoe we betrekken"), ("leidinggevenden", "Leidinggevenden")])]
    out.append(band("voelen", "light", "Wat mensen voelen",
        "Wie zich bedreigd voelt, is geen weerstand om weg te werken.",
        "Het zijn normale reacties op een verandering die raakt aan iemands werk. Wie ze negeert, krijgt stille weerstand. Wie ze benoemt, krijgt mensen die meedenken.",
        [(None, "Rol", "Wat doe ik nog, als AI een deel van mijn werk overneemt?"),
         (None, "Status", "Is mijn ervaring straks nog iets waard?"),
         (None, "Zekerheid", "Heb ik over een jaar nog werk, en weet ik genoeg om mee te kunnen?"),
         (None, "Vakmanschap", "Ik ben trots op hoe ik mijn werk doe. Moet dat nu anders?"),
         (None, "Controle", "Wie beslist er straks over mijn dag: ik, mijn leidinggevende of een systeem?")]))
    out.append(band("betrekken", "greige", "Hoe we betrekken",
        "Vier dingen die we in elk traject doen.", "",
        [("01", "Vanaf de eerste dag aan tafel", "Medewerkers praten mee in de doorlichting. Zij kennen de omwegen het best, en wie mee ontwerpt, verdedigt het resultaat."),
         ("02", "Benoemen wat mensen voelen", "Onzekerheid over rol, status of baan maken we bespreekbaar in plaats van weg te praten. Gedrags- en verandermodellen helpen ons gericht te kijken."),
         ("03", "Een plek in het nieuwe werk", "Per rol: wat verandert, wat blijft, en wat je erbij leert. Duidelijkheid geeft veiligheid."),
         ("04", "Begeleiding tot het went", "Coaching van leidinggevenden, opleiding op de werkvloer en ruimte om te oefenen en fouten te maken.")], klasse="werk--4"))
    out.append(band("leidinggevenden", "light", "Leidinggevenden",
        "Leidinggevenden dragen de verandering. Wij ondersteunen hen.",
        "Zij krijgen de vragen, zien de onrust en moeten tegelijk het werk laten doorlopen. Daar helpen we concreet bij.",
        [(None, "Workshop «Verandering die mensen dragen»", "Een halve dag voor leidinggevenden en HR: per team bepalen wie je wanneer betrekt, wat je bespreekt en hoe je onrust opvangt."),
         (None, "Coaching «Leidinggeven wanneer AI meewerkt»", "Een klankbord voor moeilijke keuzes, weerstand en eigenaarschap, in een traject van enkele maanden."),
         (None, "Training Crosswire Build", "Medewerkers leren AI-uitkomsten beoordelen en corrigeren, zodat ze zich er zeker bij voelen.")],
        slot='<p class="verder"><a href="../workshops/">Bekijk het volledige aanbod →</a></p>'))
    out.append(slot("Een beslissing die niet gedragen wordt, levert niets op.",
        "Daarom hoort de menselijke kant bij elke stap van onze aanpak, niet alleen op het einde. Vertel ons in een gratis gesprek van 30 minuten waar het wringt."))
    return "".join(out)
