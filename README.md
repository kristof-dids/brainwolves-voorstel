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
Vormgeving staat in `assets/bw.css`, de bewegende lijn in `assets/bw.js`. Er zijn geen externe bibliotheken.
