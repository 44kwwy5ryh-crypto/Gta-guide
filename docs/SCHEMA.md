# Schéma des données

## Données éditoriales : `data/guide.json`

```jsonc
{
  "schemaVersion": 1, "contentVersion": "2026.11.28-1", "generatedAt": "2026-11-28", "gameVersion": "…",
  "categories":    [{ "id", "nameFr", "icon", "order" }],
  "subcategories": [{ "id": "<categorie>--<slug>", "categoryId", "nameFr", "order" }],
  "chapters":      [{ "id": "ch2", "number": 2, "titleEn", "region", "orderVerified", "missionIds": [], "note" }],
  "missions":      [{ "id": "ch2-coffee-break", "chapterId", "order", "titleEn" }],
  "sources":       [{ "id", "title", "url", "type", "reliability", "verifiedAt" }],
  "entries":       [ /* fiches, voir ci-dessous */ ],
  "contentUpdates":[{ "id", "date", "version", "type", "title", "summary" }]
}
```

### Fiche (`entries[]`)

| Champ | Type | Notes |
|---|---|---|
| `id` | string | **Permanent**, `[a-z0-9-]`, ne change jamais |
| `titleFr`, `titleEn` | string \| null | au moins un des deux |
| `slug`, `categoryId`, `subcategoryId`, `kind` | string | `kind` : story, side, task, robbery, vehicle, weapon, secret, easter, treasure, collectible, property, tip, info, checklist, trophy, missable, goal, custom |
| `description` | string | |
| `region`, `locationName`, `locationId` | string \| null | |
| `coordinates` | `{x, y, userPlaced?}` \| null | normalisées 0–1 sur l'image de carte importée |
| `requiredChapter` | number \| null | |
| `requiredMissions` | string[] | identifiants de `missions` |
| `storyMission` | string | mission décrite par la fiche (missions et trophées d'histoire) |
| `requiredCharacter`, `requiredTime`, `requiredWeather`, `requiredEquipment`, `prerequisites` | string \| null | |
| `requiredMoney` | number \| null | |
| `walkthroughSteps` | `[{text, warning?, image?}]` | |
| `completionConditions` | string \| null | |
| `rewards` | `[{type, value}]` | type : argent, vehicule, arme, equipement, tenue, objet, trophee, mission, lieu, autre |
| `difficulty` | 1–3 \| null | |
| `estimatedDuration` | minutes \| null | |
| `missable`, `missableConditions` | bool, string | |
| `repeatable`, `respawnConditions` | bool \| null, string \| null | |
| `spoilerLevel` | 0 aucun · 1 léger · 2 narratif | |
| `verificationStatus` | confirmee · probable · a_verifier · rumeur · refutee | |
| `sources` | string[] | identifiants de `sources` |
| `images`, `relatedEntries`, `keywords`, `tips`, `warnings` | string[] | |
| `divergence` | string \| null | explication des contradictions entre sources |
| `priority` | 0–10 | utilisé par « Que faire maintenant ? » |
| `gameVersion`, `createdAt`, `updatedAt`, `lastVerifiedAt` | string | |

## Données personnelles : IndexedDB `leonida-explorer` (v2)

| Store | Clé | Contenu |
|---|---|---|
| `progress` | `id` (= id de fiche) | `{status: todo\|doing\|done, favorite, note, updatedAt}` |
| `settings` | `key` | réglages (progression du jeu, chapitre, mission, spoiler, région, vue de la carte…) |
| `overrides` | `id` | `{type: entry\|source\|category\|subcategory, data, origin, pending, archived}` : couche d'administration superposée au guide |
| `media` | `id` | images ajoutées (Blob) ; `map-image` = carte importée |
| `reports` | `id` | signalements d'erreurs |
| `meta` | `key` | dernière version de contenu vue |

Les correspondances avec les entités demandées : Categories, Subcategories, Entries, Missions, Chapters et Sources se trouvent dans le guide. UserProgress et Favorites sont dans `progress`, UserNotes dans `progress.note`, AppSettings dans `settings`, Media dans `media` et ContentUpdates dans le guide. Locations, Collections et Rewards sont pour l'instant portés par les champs de fiche (`region`/`locationName`, `subcategoryId`, `rewards`).

## Import en masse

- **JSON** : une liste de fiches, ou un objet `{entries: [...]}`.
- **CSV** : séparateur `,` ou `;`, en-têtes = noms de champs. Les listes sont séparées par `|` (`sources`, `requiredMissions`, `keywords`, `steps`). `x` et `y` donnent les coordonnées. Modèle : `data/import-template.csv`.

Chaque ligne est validée : id, catégorie connue, statut valide, et une fiche « confirmée » doit citer une source. Les fiches importées entrent dans la **file de validation**.

## Sauvegarde exportée

`{format: "leonida-explorer-backup", version: 2, exportedAt, progress[], settings[], overrides[], reports[], media[{…, dataURL}]}`. Les sauvegardes v1 sont migrées automatiquement.
