# Brainwolves: preview van de nieuwe website

Preview, niet geïndexeerd (meta robots noindex + Disallow in dids.be/robots.txt).
Geen tracking. Formulieren verzenden niets.

| Pagina | Nederlands | Engels |
| --- | --- | --- |
| Home | `/` | `/en/` |
| Aanpak | `/aanpak/` | `/en/approach/` |
| Op maat | `/op-maat/` | `/en/tailor-made/` |
| Mensen | `/mensen/` | `/en/people/` |
| Workshops | `/workshops/` | `/en/workshops/` |
| Architectuur en beveiliging | `/architectuur/` | `/en/architecture/` |
| FAQ | `/faq/` | `/en/faq/` |

`/voorstel/` is een kort overzicht voor het team, met de hand geschreven.

## Aanpassen

Teksten staan per taal naast elkaar in `tools/site.py`. Daarna:

    python3 -I tools/site.py

Dat schrijft alle pagina's opnieuw. Pas de `index.html`-bestanden dus niet rechtstreeks aan.
Vormgeving staat in `assets/bw.css`, beweging in `assets/bw.js`. Er zijn geen externe bibliotheken.

## Beweging

Alles beweegt traag en subtiel, naar het voorbeeld van de kleurovergang in de banner van brainwolves.be.
Wat je zelf aanraakt duurt ongeveer .8 seconde (`--tempo`), wat uit zichzelf beweegt duurt veel langer.
De wolf staat in het logo en verder enkel als vaag watermerk (`.watermerk`).
Bezoekers kunnen de beweging stilzetten; wie op zijn toestel om minder beweging vraagt, ziet een stilstaande pagina.
