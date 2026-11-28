"""Génère docs/SOURCES.md et docs/COUVERTURE.md à partir de data/guide.json."""
import json, collections
g = json.load(open("data/guide.json"))
E = g["entries"]; cats = {c["id"]: c["nameFr"] for c in g["categories"]}
used = collections.Counter(s for e in E for s in e["sources"])
L = ["# Inventaire des sources", "", f"Vérification : {g['generatedAt']} · {len(g['sources'])} sources · contenu {g['contentVersion']}", "",
     "Accès : toutes les pages ont été consultées via la recherche web et la lecture de pages publiques. Aucune protection contournée, aucun scraping massif, aucune API privée.",
     "Fiabilité : *haute* = presse établie ou base de référence (GTABase, PowerPyx) ; *moyenne* = guide spécialisé détaillé ; *faible* = site récent ou peu sourcé, utilisé seulement en complément.", "",
     "| Source | Type | Fiabilité | Fiches |", "|---|---|---|---|"]
for s in sorted(g["sources"], key=lambda s: -used[s["id"]]):
    L.append(f"| [{s['title']}]({s['url']}) | {s['type']} | {s['reliability']} | {used[s['id']]} |")
L += ["", "## Sources demandées mais non exploitées", "",
 "- **Sites officiels Rockstar** : utilisés uniquement pour la date de sortie (via la presse). Rockstar ne publie pas de guide détaillé.",
 "- **GTA Wiki (Fandom / gta.wiki)** : pages GTA VI encore marquées « contenu à venir / leaks possibles » lors de la vérification ; écartées volontairement.",
 "- **IGN** : cité indirectement (via AllGTAWorld, Mobalytics). Pages IGN non consultées directement.",
 "- **Reddit, GTAForums, YouTube** : non consultés directement (pas d'API autorisée utilisée). Plusieurs guides cités reprennent des découvertes de joueurs ; les fiches concernées sont en *probable* ou *à vérifier*.",
 "- **Communautés japonaises, espagnoles, allemandes** : seules les versions DE/FR de GTABase et Vandal (cité par AllGTAWorld) ont été rencontrées. Pas de recherche dédiée faite dans ces langues : à compléter.", ""]
open("docs/SOURCES.md", "w").write("\n".join(L))

st = collections.Counter(e["verificationStatus"] for e in E)
bycat = collections.defaultdict(collections.Counter)
for e in E: bycat[e["categoryId"]][e["verificationStatus"]] += 1
C = ["# Bilan de couverture réelle du contenu", "", f"Version {g['contentVersion']} · {len(E)} fiches · vérifiées le {g['generatedAt']}.", "",
     "Statuts : " + ", ".join(f"{k} {v}" for k, v in st.most_common()), "",
     "| Catégorie | Fiches | Confirmées | Probables | À vérifier | Rumeurs | Couverture estimée du jeu |", "|---|---|---|---|---|---|---|"]
COV = {
 "missions-principales": "Ch.2 complet (11/11 fiches). Ch.1, 3, 4, 5 : noms uniquement dans le sélecteur de progression (64/91 noms recensés), pas de fiches.",
 "missions-secondaires": "Chapitre 2 / Port Gellhorn bien couvert. Autres chapitres et régions : quasi absents.",
 "braquages": "2 opérations de gang sur 39 ; quelques coffres. Banques (22), prêts sur salaire (7), commerces (91) : non détaillés.",
 "argent": "Objectif 15 000 $ couvert. Rentabilité comparée : non documentée.",
 "vehicules": "15 véhicules remarquables sur 259 à 281 selon les sources (≈ 6 %).",
 "armes": "≈ 7 variantes uniques sur 130 (≈ 5 %). Armes standard : non détaillées.",
 "easter-eggs": "Les plus connus (≈ 9). Une source en recense 39.",
 "mysteres": "OVNI, Skunk Ape, monument, météorite + rumeurs signalées comme telles.",
 "aquatique": "4 trésors sur 47 (≈ 9 %).",
 "collections": "9 cartes isolées sur environ 480 (≈ 2 %) ; aucun flamant, magazine ou panier individuel.",
 "proprietes": "Planque et garage du chapitre 2, trophée des 8 garages.",
 "mecaniques": "10 astuces de base.",
 "completion": "35/35 lignes de la checklist officielle (100 %).",
 "trophees": "55/55 (100 %).",
 "manquables": "Chapitre 2 couvert en détail ; chapitres 3-4 : 3 éléments signalés.",
}
for c in g["categories"]:
    k = bycat[c["id"]]
    C.append(f"| {c['nameFr']} | {sum(k.values())} | {k['confirmee']} | {k['probable']} | {k['a_verifier']} | {k['rumeur']} | {COV.get(c['id'],'')} |")
C += ["", "## Priorités traitées (selon ta demande)", "",
 "1. Contenus accessibles à ton stade : **oui** (Port Gellhorn / chapitre 2).",
 "2. Manquables avant la prochaine mission : **oui** (point de non-retour de Checking Out, 15 000 $, enquête des disparus, billard du Delights, Mud Club UE, fourrière).",
 "3. Véhicules rares : **partiel** (15).", "4. Armes uniques : **partiel** (7).", "5. Missions secondaires : **chapitre 2 seulement**.",
 "6. Quêtes secrètes : Kirk / Skunk Ape, OVNI et sa suite.", "7. Easter eggs : **principaux**.", "8. Cambriolages : **Port Gellhorn seulement**.",
 "9. Trésors : **4/47**.", "10. Collections : **structure + checklist complète**, objets individuels très partiels.", "",
 "## Ce qui reste à collecter (inventaire)", "",
 "- Fiches individuelles : 39 opérations de gang, 22 banques, 7 prêts sur salaire, 8 chambres fortes, 35 Smash 'N' Grabs, 91 commerces.",
 "- 47 trésors de Kenton et 33 découvertes sous-marines, 7 sets de Kenton.",
 "- ≈ 480 cartes (18 sets), 125 flamants, 34 magazines/livres, 18 méditations, 100 paniers, 100 lieux WAiNK, 79 styles.",
 "- 259 à 281 véhicules remarquables (le total diverge selon les sources), 130 armes uniques.",
 "- Missions principales des chapitres 3 à 5 (fiches et solutions), 27 noms de missions manquants.",
 "- Missions secondaires des chapitres 1, 3, 4, 5 (Andy, Kenton, Randy, Tyrone, Cal, Yasmani…).",
 "- 40 courses, 14 lieux de drones, stands de tir, 397 cascades.",
 "- Animaux (255), tenues et tatouages : catégories prévues mais non remplies.",
 "- **Coordonnées : aucune**. Aucune source réutilisable n'a de coordonnées compatibles avec une carte autorisée ; tu les places toi-même.",
 "- **Images : aucune**, par choix (droits). Ajoute tes captures depuis chaque fiche.",
 "- Noms français officiels des missions et trophées : non vérifiés (la version française du jeu n'a pas été consultée).", ""]
open("docs/COUVERTURE.md", "w").write("\n".join(C))
print("ok")
