# LEONIDA EXPLORER

*Explore. Découvre. Collectionne.*

Ton guide compagnon personnel de **GTA VI** (PS5, mode histoire), en français. C'est une application web progressive (PWA) à installer sur l'écran d'accueil de l'iPhone. Elle fonctionne hors ligne, sans compte et sans serveur.

> Projet personnel et non officiel. Ni affilié à Rockstar Games ni approuvé par Rockstar Games ou Take-Two Interactive.

## Ce que fait l'application

| Fonction | État |
|---|---|
| 3 onglets (Maintenant, Catégories, Carte → GTABase) ; découvertes et réglages via les icônes en haut de l'accueil | ✅ |
| 440 fiches sourcées (91 missions principales, 40 missions secondaires, 100+ armes uniques, secrets, véhicules spéciaux) : chapitre 2 complet, 55 trophées, checklist 100 % (35 lignes), manquables, secrets, véhicules, armes | ✅ (voir [couverture](docs/COUVERTURE.md)) |
| Statut de fiabilité, sources, date de vérification et divergences sur chaque fiche | ✅ |
| Terminé / En cours / À faire / Favori / Note / Image perso / Signaler une erreur | ✅ enregistré immédiatement (IndexedDB) |
| Recherche FR/EN, sans accents, tolérante aux fautes, qui cherche aussi dans les solutions (ex. « 2008 ») | ✅ |
| Filtres combinables et 6 tris | ✅ |
| Anti-spoiler à 3 niveaux (Exploration par défaut), basé sur ta dernière mission. Solutions des missions principales repliées | ✅ |
| « Que faire maintenant ? » : moteur de règles local (manquables, région, temps, favoris), circuit de N minutes | ✅ |
| Progression officielle du jeu (saisie manuelle) **séparée** de la progression d'exploration de l'app | ✅ |
| Statistiques par catégorie, collection et région, progression vers le platine | ✅ |
| Carte : pan, zoom, pincement, regroupement des marqueurs, filtres, légende, « autour de moi », position conservée | ✅ **avec ta propre image de carte** (voir plus bas) |
| Administration : créer, modifier, archiver, importer en JSON/CSV, file de validation, doublons, sources, catégories | ✅ |
| Export, import et restauration JSON validés, migration des versions de base et de sauvegarde | ✅ |
| Hors ligne, mise à jour sans perte de progression | ✅ |

Initialisation : 37 %, chapitre 2 *Paradise Lost*, dernière mission **Coffee Break**, prochaine mission **Afternoon Delight** (la « mission au Delight »). Tout est modifiable dans Réglages.

## ⚠️ À lire avant ta prochaine session

Après **Afternoon Delight** vient **Checking Out**, qui clôt le chapitre 2 et fait quitter Port Gellhorn pour de bon. Il faut **15 000 $** pour la lancer. Avant d'y aller, l'app liste les éléments à ne pas rater : l'enquête des personnes disparues (risque de blocage si tu la commences au chapitre 3), l'adversaire au billard du Delights, la fourrière, la tâche Mud Club de l'Ultimate Edition et les cartes du motel. Ouvre la fiche « Point de non-retour : fin du chapitre 2 ».

## Installation sur iPhone

1. Mets le dossier en ligne en HTTPS (voir *Déploiement*).
2. Ouvre l'URL dans **Safari**.
3. Touche **Partager** puis **Sur l'écran d'accueil**, puis **Ajouter**.
4. Lance l'app depuis l'icône : elle s'ouvre en plein écran.
5. Dans Réglages > Sauvegarde, fais un premier export pour vérifier que tout fonctionne.

## Déploiement gratuit (GitHub Pages, recommandé)

L'app est 100 % statique et n'a **aucune étape de build**.

1. Crée un dépôt GitHub (par ex. `leonida-explorer`), public ou privé (Pages sur un dépôt privé demande un compte payant : reste en public si tu veux zéro coût).
2. Pousse le contenu de ce dossier :
   ```bash
   git remote add origin https://github.com/<toi>/leonida-explorer.git
   git push -u origin main
   ```
3. Sur GitHub, ouvre **Settings > Pages > Build and deployment > Source : GitHub Actions**. Le workflow `.github/workflows/pages.yml` publie automatiquement à chaque `push`.
4. L'URL sera `https://<toi>.github.io/leonida-explorer/`.

Alternatives sans changer le code : Cloudflare Pages ou Netlify (« dossier de sortie » = racine, pas de commande de build).

Aucune dépense n'est engagée, et aucun compte n'a été créé pour toi.

## Mettre à jour le contenu

- **Depuis l'iPhone** : Réglages > Administration. Tu peux créer une fiche, importer un CSV ou un JSON (modèle : `data/import-template.csv`), puis valider. Ces ajouts sont stockés localement et survivent aux mises à jour.
- **Dans le dépôt** : modifie `tools/build_guide.py`, puis lance `python3 tools/build_guide.py && python3 tools/report.py`. Incrémente `CONTENT_VERSION`, puis commit et push. L'app télécharge le nouveau guide (réseau d'abord) sans toucher à ta progression.
- **Nouvelle version du code** : change `VERSION` dans `sw.js`. L'app affiche un bandeau « Nouvelle version disponible ».
- Aucun robot de collecte automatique n'est configuré. Les nouveautés arrivent uniquement par ces deux voies.

Format des données : [docs/SCHEMA.md](docs/SCHEMA.md).

## La carte

Aucune carte de GTA VI publiée sous une licence qui autorise sa réutilisation n'a été trouvée : l'app **ne fabrique pas de fausse carte**. Importe ta propre image (par exemple une photo de la carte du jeu sur ta télé), puis utilise « Placer sur ma carte » depuis une fiche. Les coordonnées sont normalisées (0 à 1) par rapport à ton image. En attendant, des liens mènent vers GTABase et TheGTA6Map. Le GPS de l'iPhone n'est jamais utilisé, et la PS5 n'expose pas ta position. Détails : [docs/CARTE.md](docs/CARTE.md).

## Architecture

Le cahier des charges suggérait React, Vite, Tailwind, Dexie et Leaflet. L'environnement de développement n'avait **pas d'accès aux registres de paquets** (installation npm impossible). L'app est donc écrite en **JavaScript natif (modules ES)**, sans dépendance ni build, ce qui la rend plus légère et plus simple à héberger :

```
index.html, manifest.webmanifest, sw.js   PWA (standalone, hors ligne)
css/app.css                               design system (néons, soleil couchant, zones sûres iOS)
js/engine.js     moteur pur : progression, anti-spoiler, recherche, filtres, recommandations, stats, import
js/db.js         données personnelles IndexedDB (migrations v1→v2, export/import validés)
js/map.js        carte pan/zoom/pincement, regroupement (remplace Leaflet)
js/app.js        interface, routeur, administration
js/icons.js      jeu d'icônes original
data/guide.json  données éditoriales (générées), séparées des données perso
tools/           générateurs (guide, rapports, icônes)
tests/           tests unitaires (node:test) et e2e (Playwright)
```

Une migration vers React/Vite reste possible : `engine.js` et `db.js` n'ont aucune dépendance au DOM.

## Tests

```bash
npm test          # 16 tests unitaires du moteur et des données
npm run e2e       # 34 scénarios Playwright (Chrome), 5 tailles d'écran
```

Résultats : [docs/RESULTATS-TESTS-E2E.md](docs/RESULTATS-TESTS-E2E.md). Captures : `docs/captures/`.

**Limite honnête :** les tests tournent dans **Chrome en émulation iPhone**, pas dans Safari iOS ni sur un vrai iPhone. À vérifier sur ton appareil : installation « Sur l'écran d'accueil », pincement sur la carte, persistance après plusieurs jours (iOS peut purger le stockage des sites peu utilisés : exporte régulièrement).

## Fiabilité des informations

- **Confirmée** : au moins deux sources indépendantes concordent.
- **Probable** : une source détaillée.
- **À vérifier** : les sources divergent ou restent prudentes (la divergence est expliquée sur la fiche).
- **Rumeur** : non confirmée, présentée comme telle.

Rien n'est inventé : les champs inconnus restent vides. Aucune coordonnée et aucune image ne sont fournies. Les noms de missions et de trophées sont les noms officiels anglais, car les noms français officiels n'ont pas été vérifiés. Inventaire des sources : [docs/SOURCES.md](docs/SOURCES.md).

## Reste à faire

Voir la fin de [docs/COUVERTURE.md](docs/COUVERTURE.md). En résumé : fiches individuelles des centaines de collectibles, missions des chapitres 3 à 5, sources non anglophones, synchronisation cloud (optionnelle, non commencée) et test sur un vrai iPhone.
