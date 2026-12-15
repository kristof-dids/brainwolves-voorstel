# Brainwolves: voorstel tekstwijzigingen website (preview)

Interne preview, niet geïndexeerd (meta robots noindex + Disallow in dids.be/robots.txt).
Geen nieuw concept: de live pagina's van brainwolves.be met gerichte tekstwijzigingen, in het geel gemarkeerd.

- `/` homepage
- `/workshops/` nieuwe subpagina met keynotes, workshops, training en coaching
- `/faq/` FAQ
- `/voorstel/` overzicht van de wijzigingen en de beslispunten

Bouwen: `python3 -I tools/build.py` haalt de live pagina's op en past de wijzigingen toe.
Tracking (GTM, Cookiebot, Matomo) wordt eruit gehaald; formulieren verzenden niets.
