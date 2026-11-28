# Carte de Leonida

## Pourquoi aucune carte n'est fournie

Le cahier des charges demande une carte provenant d'une source autorisée, avec des droits d'utilisation compatibles, et interdit de fabriquer une fausse carte. Au 28/11/2026 :

- Rockstar n'a pas publié de carte du jeu sous une licence qui en autorise la réutilisation.
- Les cartes communautaires (GTABase, TheGTA6Map, ExploreGTA6…) sont des œuvres de leurs sites, sans licence de réutilisation déclarée.
- Leurs systèmes de coordonnées (par ex. ExploreGTA6 : `X 8698.57 · Y 4542.78`) ne sont pas documentés : les reprendre sans leur carte n'aurait aucun sens.

## Ce qui est prêt

- Moteur de carte (`js/map.js`) : déplacement, zoom à la molette et au double-tap, pincement, regroupement des marqueurs, marqueurs terminés grisés, manquables cerclés de rouge, non confirmés en pointillés.
- Import de ta propre image (Carte > Importer), stockée dans IndexedDB et disponible hors ligne.
- « Placer sur ma carte » depuis n'importe quelle fiche. Les coordonnées sont normalisées (0–1), stockées dans ta couche locale et marquées « placé par toi ».
- « Ma position » (touche la carte) et « Autour de moi » (rayon de 8 % de la carte).
- Import en masse de coordonnées par CSV (colonnes `x`, `y`).

## Conseil

Photographie la carte du jeu entièrement dézoomée, de face, sans le HUD. Si tu changes d'image plus tard, les positions déjà placées resteront justes seulement si le cadrage est identique.
