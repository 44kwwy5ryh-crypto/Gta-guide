#!/usr/bin/env python3
"""Génère data/guide.json — base éditoriale de Leonida Explorer.

Règles : aucune donnée inventée. Champ inconnu = None. Chaque fiche cite ses sources.
Statuts : confirmee (≥2 sources indépendantes concordantes), probable (1 source détaillée),
a_verifier (sources divergentes ou formulations prudentes), rumeur, refutee.
"""
import json, re, sys, unicodedata
from pathlib import Path

VERIF = "2026-11-28"
GAME_VERSION = "Lancement PS5 (19/11/2026) — numéro de patch non vérifié"
CONTENT_VERSION = "2026.11.28-1"

# ---------------------------------------------------------------- sources
SOURCES = {
 "techradar-date": ("TechRadar — date de sortie GTA 6", "https://www.techradar.com/gaming/grand-theft-auto-6-delayed-again-but-itll-still-ship-in-2026", "presse", "haute"),
 "gtaboss-ad": ("GTA Boss — Afternoon Delight", "https://www.gtaboss.gg/gta-6/guides/gta-6-mission-afternoon-delight", "guide", "moyenne"),
 "vgc-ad": ("VGC — Afternoon Delight", "https://www.videogameschronicle.com/guide/gta-6-afternoon-delight-walkthrough-safe-code-jasons-dance-choice-and-rewards/", "presse", "haute"),
 "sportskeeda-ad": ("Sportskeeda — Afternoon Delight", "https://www.sportskeeda.com/gta/gta-6-walkthrough-how-complete-afternoon-delight-mission", "guide", "moyenne"),
 "outputlag-ad": ("Outputlag — Afternoon Delight", "https://outputlag.com/guides/gta-6-afternoon-delight-mission/", "guide", "moyenne"),
 "allgta-ad": ("AllGTAWorld — Afternoon Delight (cite IGN, PowerPyx, VGC)", "https://allgtaworld.com/guides/gta-6-afternoon-delight-walkthrough", "agrégateur", "moyenne"),
 "mobalytics-ad": ("Mobalytics — Afternoon Delight", "https://mobalytics.gg/gamebase/guides/grand-theft-auto-6-afternoon-delight-mission-walkthrough", "guide", "moyenne"),
 "finalboss-ch2": ("FinalBoss — Chapitre 2, 15 000 $ et Checking Out", "https://finalboss.io/gta-6-chapter-2-walkthrough", "guide", "moyenne"),
 "gtabites-missions": ("GTABites — liste des 91 missions", "https://www.gtabites.com/missions", "guide", "moyenne"),
 "gamerant-missions": ("Game Rant — missions et chapitres", "https://gamerant.com/gta-6-main-story-missions-chapters-list/", "presse", "haute"),
 "timesaver-missions": ("Timesaver — liste des missions", "https://timesaver.gg/blog/gta-6-missions", "guide", "moyenne"),
 "thegamer-missions": ("TheGamer — liste des missions", "https://www.thegamer.com/grand-theft-auto-all-story-missions-list-guide/", "presse", "haute"),
 "outputlag-miss": ("Outputlag — manquables", "https://outputlag.com/guides/gta-6-missables/", "guide", "moyenne"),
 "allgta-miss": ("AllGTAWorld — manquables (cite PowerPyx, IGN, Vandal)", "https://allgtaworld.com/guides/gta-6-missables", "agrégateur", "moyenne"),
 "gtaside-miss": ("GTASide — manquables", "https://gtaside.com/tips/gta6/missables/", "guide", "moyenne"),
 "vicedex-miss": ("Vicedex — manquables sans spoilers", "https://vicedex.app/gta-6-missables/", "guide", "moyenne"),
 "gta6pocket-miss": ("GTA6 Pocket — manquables", "https://gta6pocket.com/en/missables/", "guide", "moyenne"),
 "powerup-miss": ("Power Up Gaming — manquables du mode histoire", "https://powerupgaming.co.uk/2026/11/27/gta-6-all-missable-content-in-story-mode/", "presse", "moyenne"),
 "gta6bugs-trophy": ("GTA6Bugs — liste des 55 trophées", "https://gta6bugs.com/guides/gta-6-trophy-list", "guide", "moyenne"),
 "timesaver-trophy": ("Timesaver — trophées (cite PSNProfiles)", "https://timesaver.gg/blog/gta-6-trophy-list", "guide", "moyenne"),
 "outputlag-trophy": ("Outputlag — trophées", "https://outputlag.com/guides/gta-6-trophy-list/", "guide", "moyenne"),
 "pcgamer-trophy": ("PC Gamer — succès GTA 6", "https://www.pcgamer.com/games/grand-theft-auto/gta-6-achievements-list/", "presse", "haute"),
 "outputlag-100": ("Outputlag — checklist 100 % (35 lignes)", "https://outputlag.com/guides/gta-6-100-percent-completion/", "guide", "moyenne"),
 "timesaver-100": ("Timesaver — checklist 100 %", "https://timesaver.gg/tools/gta-6/completion", "guide", "moyenne"),
 "redbull-100": ("Red Bull — checklist 100 %", "https://www.redbull.com/gb-en/gta-6-100-percent-checklist", "presse", "haute"),
 "vicesplat-100": ("ViceSplat — 100 % (cite PowerPyx, RPS, Destructoid)", "https://vicesplat.com/guides/gta-6-100-percent-completion-checklist/", "agrégateur", "moyenne"),
 "retrobroker-egg": ("RetroBroker — easter eggs, OVNI, Skunk Ape", "https://retrobroker.com/en-US/us/blog/gta-6-easter-eggs-ufos-secrets", "guide", "moyenne"),
 "mmoculture-egg": ("MMO Culture — secrets de Leonida", "https://mmoculture.com/tips-guides/gta-6-best-easter-eggs-hidden-locations-in-leonida/", "guide", "moyenne"),
 "thegta6map-egg": ("TheGTA6Map — easter eggs", "https://thegta6map.com/easter-eggs", "carte communautaire", "moyenne"),
 "openleonida-egg": ("OpenLeonida — easter eggs", "https://openleonida.com/guides/gta-vi-easter-eggs-secrets/", "guide", "moyenne"),
 "techbasket-egg": ("TheTechBasket — easter eggs", "https://www.thetechbasket.com/gta-6-easter-eggs-secrets/", "guide", "moyenne"),
 "gtazone-egg": ("GTA-Zone — easter eggs (cite Eurogamer)", "https://gta-zone.com/news/gta-6-easter-eggs/", "agrégateur", "moyenne"),
 "gmtreks-egg": ("GMTreks — easter eggs", "https://gmtreks.com/gta6/page/01M7VYV9B4MK0MZNV5A9XQVE3S", "guide", "faible"),
 "powerpyx-kingpin": ("PowerPyx — Hit Kingpin Bowling", "https://www.powerpyx.com/?p=369776", "guide", "haute"),
 "gtabase-kingpin": ("GTABase — Hit Kingpin Bowling", "https://www.gtabase.com/gta-6/missions/hit-kingpin-bowling", "base de données", "haute"),
 "theclick-codes": ("TheClick — codes de coffres de Port Gellhorn", "https://www.theclick.gg/?p=118536", "guide", "moyenne"),
 "theclick-kingpin": ("TheClick — code du coffre Kingpin Bowling", "https://www.theclick.gg/?p=118560", "guide", "moyenne"),
 "beatcop-codes": ("BeatCopGame — codes de coffres connus", "https://beatcopgame.com/?p=76106", "guide", "faible"),
 "beebom-codes": ("Beebom — codes de coffres", "https://beebom.com/gta-6-safe-codes/", "presse", "moyenne"),
 "gtaboom-cards": ("GTABoom — cartes à collectionner (6 emplacements)", "https://www.gtaboom.com/gta-6-collectible-card-locations-bbf1", "guide", "moyenne"),
 "gtaboom-coll": ("GTABoom — index des collectibles", "https://www.gtaboom.com/gta-6-collectibles", "guide", "moyenne"),
 "pushsquare-cards": ("Push Square — cartes à collectionner (WIP)", "https://www.pushsquare.com/guides/gta-6-collectible-card-locations", "presse", "haute"),
 "oslink-cards": ("OSLink — sets de cartes", "https://www.oslink.io/blog/guide/grand-theft-auto-6-collectible-guide.html", "guide", "faible"),
 "biglead-coll": ("The Big Lead — collectibles", "https://www.thebiglead.com/gta-6-collectibles-guide-cards-styles-meteorite-chunks-landmark-scans/", "presse", "moyenne"),
 "pushsquare-keylento": ("Push Square — Key Lento", "https://www.pushsquare.com/guides/gta-6-key-lento-collectibles-and-secrets-walkthrough", "presse", "haute"),
 "gtabase-treasure": ("GTABase — carte des 47 trésors", "https://www.gtabase.com/gta-6/map/?feature=treasure", "carte communautaire", "haute"),
 "gtabase-standout": ("GTABase — véhicules remarquables (259)", "https://www.gtabase.com/gta-6/map/?feature=standout-vehicle", "carte communautaire", "haute"),
 "alcast-standout": ("AlcastHQ — véhicules remarquables (281)", "https://alcasthq.com/gta-6-standout-vehicles/", "guide", "moyenne"),
 "egw-standout": ("EGamersWorld — véhicules remarquables", "https://egamersworld.com/blog/gta-6-standout-vehicles-all-rare-car-types-and-whe-dha39M0YT8", "guide", "faible"),
 "prodigy-rare": ("ProdigyGamers — 8 véhicules rares", "https://prodigygamers.com/2026/11/27/8-rare-vehicles-in-gta-6-exact-locations-costs-how-to-keep-them/", "guide", "faible"),
 "gtascoop-rare": ("GTAScoop — 20 voitures rares", "https://gtascoop.com/guides/gta-6-rare-car-locations/", "guide", "faible"),
 "gtaculture-rare": ("GTACulture — voitures rares", "https://gtaculture.com/guides/gta-6-rare-cars-locations", "guide", "faible"),
 "gta6info-rare": ("GTA6Info — 89 véhicules rares", "https://gta6info.app/map/rare-vehicles", "carte communautaire", "faible"),
 "ggwtb-rare": ("GGWTB — voitures rares", "https://ggwtb.com/blog/gta-6-rare-cars-guide-free-locations--registration-costs-pro-routes", "guide", "faible"),
 "mythras-rare": ("GamerTagMythras — voitures rares", "https://gamertagmythras.com/blog/gta-6/gta-6-rare-vehicles-locations", "guide", "faible"),
 "gtabase-sms": ("GTABase — Gun Nut SMS-01", "https://www.gtabase.com/gta-6/weapons/gun-nut-sms-01", "base de données", "haute"),
 "game8-sms": ("Game8 — Gun Nut SMS-01", "https://game8.co/games/GTA-6/archives/639316", "guide", "moyenne"),
 "libcity-weap": ("LibertyCity.net — armes uniques", "https://libertycity.net/guides/gta-6/10622-gta-6-weapon-locations-and-best-early.html", "guide", "moyenne"),
 "keengamer-weap": ("KeenGamer — liste des armes", "https://www.keengamer.com/articles/guides/gta-6-all-weapons-list-and-how-to-get-them/", "guide", "moyenne"),
 "explore-gunnut": ("ExploreGTA6 — Gun Nut House", "https://exploregta6.com/locations/unique-weapon/gun-nut-house", "carte communautaire", "faible"),
 "gta6fg-weap": ("GTA6FG — 65 armes uniques", "https://gta6fg.com/loot/weapons/", "guide", "faible"),
 "keengamer-side": ("KeenGamer — missions secondaires", "https://www.keengamer.com/articles/guides/gta-6-all-side-missions-and-questlines-walkthrough/", "guide", "moyenne"),
 "showgamer-side": ("ShowGamer — missions secondaires", "https://showgamer.com/en/guides/8169-gta-6-vse-pobochnye-zadaniya-polnyy-spisok-nagrady-i-propuskaemye-missii", "guide", "faible"),
 "zero1-ch2": ("Zero1Gaming — chapitre 2", "https://zero1gaming.com/guides/gta-6-chapter-2-walkthrough", "guide", "moyenne"),
 "mmoso-ch2": ("MMOSO — chapitre 2", "https://www.mmoso.com/news/gta-6-chapter-2-paradise-lost-guide", "guide", "faible"),
 "gta6game-ch2": ("GTA6-Game — chapitre 2", "https://gta6-game.org/chapter-2/", "guide", "faible"),
 "solucemode-ch2": ("SoluceMode — chapitre 2", "https://solucemode.com/en/missions/chapter-2/", "guide", "faible"),
 "retrobroker-ch2": ("RetroBroker — checklist chapitre 2", "https://retrobroker.com/en-US/us/blog/gta-6-chapter-2-checklist", "guide", "moyenne"),
 "perso": ("Mes observations en jeu", None, "personnel", "haute"),
 "rockstar-map": ("Rockstar Games — téléchargements officiels GTA VI (carte de Leonida)", "https://www.rockstargames.com/VI/downloads", "officiel", "haute"),
 "gameriv-interiors": ("Gameriv — trouver les bâtiments accessibles via la carte", "https://gameriv.com/gta-6-how-to-find-buildings-you-can-enter-using-the-map/", "guide", "moyenne"),
 "gamingpromax-ch2": ("GamingProMax — chapitre 2", "https://gamingpromax.com/gta-6-chapter-2-paradise-lost-walkthrough/", "guide", "faible"),
}

def src(*ids):
    for i in ids:
        assert i in SOURCES, i
    return list(ids)

# ---------------------------------------------------------------- chapitres / missions
# Ordre : chapitre 2 complet et concordant (GTABites, FinalBoss). Ch.1/3/4/5 : ordre selon une
# seule liste par chapitre, à vérifier. Noms officiels anglais ; noms français officiels inconnus.
CHAPTERS = [
 {"id": "ch1", "number": 1, "titleEn": "Just Like Paradise", "region": "Leonida Keys", "orderVerified": False,
  "missions": ["Prologue","Gone Fishing","Gear Up","Just a Scratch","Lab Fees","Unwanted Attention","Pipework","Hey Arnold!","Island Dreams","Feng Shui","Coming Home","Buck Me","Clean Up After Donnie","Down to Earth","Clear Skies","Day Release","Swamped","Don Gone","Recalibration","Tourist Trap","Home Sweet Home","Discharge Time"],
  "note": "22 missions — ordre selon KeenGamer ; les listes divergent légèrement."},
 {"id": "ch2", "number": 2, "titleEn": "Paradise Lost", "region": "Port Gellhorn", "orderVerified": True,
  "missions": ["What's in the Bag?","Ambulance Chaser","Just Moved In","Girls' Trip","Moses","Daily Driver","Slam Dunk","Breakfast Run","Coffee Break","Afternoon Delight","Checking Out"],
  "note": "11 missions principales (+3 optionnelles) — concordant entre GTABites, Game Rant et FinalBoss."},
 {"id": "ch3", "number": 3, "titleEn": "Tits Ass Drug Money", "region": "Vice City", "orderVerified": False,
  "missions": ["Welcome to Vice City","Dealer's Choice","Meet the Heders","Dubious Provenance","Mami Knows Best","South Leonida Real Estate","Tyrone","Here, Kitty Kitty","Car Service","Top Billing","Boobie Time","First Impressions","Caught Slipping","Crosstown Traffic","Credit Check","Steal the Zorrusso for Randy","Sinfrontera National Bank","Security Expert","Ride or Die","Company Property","The Missing Link","Safe Word","Cooties","Bricked Up","Hidden Charges","The Cartel Heist"],
  "note": "26 missions — ordre selon GamerTagMythras (Game8, PowerPyx et Outputlag diffèrent légèrement)."},
 {"id": "ch4", "number": 4, "titleEn": "Vice City, Baby", "region": "Vice City", "orderVerified": False,
  "missions": ["Ocean Beach","Another Life","Company Cars","Lawyer Up","Party Hard","Heavy Lifting","Photo/Shoot","Making Gainz","Watch It","Cash Injections","Amateur Hour","Dirty Work","Too Much Baggage","Adventures in Babysitting","Fresh Evidence","Power Play","Child's Play","Headliners","Close Surveillance","Delivery Method","Team Building","Fully Catered","VCIA Takedown","Sunset","Starting From Zero"],
  "note": "25 missions — ordre selon KeenGamer."},
 {"id": "ch5", "number": 5, "titleEn": "Top of the World, Ma", "region": "Vice City & Leonida", "orderVerified": False,
  "missions": ["Bird in the Hand","Taking Liberties","VC Baby","Doggie Bag","Operation Savage Glory","Protective Custody","The End of the Road"],
  "note": "7 missions — concordant entre Game Rant et GTABites."},
]

def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower().replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

MISSIONS = []
for ch in CHAPTERS:
    for i, m in enumerate(ch["missions"]):
        MISSIONS.append({"id": f"{ch['id']}-{slug(m)}", "chapterId": ch["id"], "order": i + 1, "titleEn": m})
    ch["missionIds"] = [f"{ch['id']}-{slug(m)}" for m in ch["missions"]]
    del ch["missions"]
MID = {m["titleEn"]: m["id"] for m in MISSIONS}

def mid(name):
    return MID[name]

# ---------------------------------------------------------------- catégories
CATS = [
 ("missions-principales","Missions principales","flag",["Chapitre 1 — Just Like Paradise","Chapitre 2 — Paradise Lost","Chapitre 3 — TADM, bienvenue à Vice City","Chapitre 4 — Vice City, baby","Chapitre 5 — Top of the World, Ma"]),
 ("missions-secondaires","Missions secondaires","map-pin",["Port Gellhorn — boulots","Chaînes de missions","Livraisons Moses","Inconnus & excentriques","Tutoriels et tâches"]),
 ("mysteres","Secrets & mystères","eye",["OVNI","Cryptides","Lieux secrets & bunkers","Énigmes & codes","Énigmes non résolues","Rumeurs"]),
 ("easter-eggs","Easter eggs & références","sparkles",["Références à la série","Cinéma & séries","Objets inhabituels"]),
 ("armes","Armes uniques & légendaires","crosshair",["Armes uniques","Armes à acheter","Armes de mission","Équipements"]),
 ("vehicules","Véhicules spéciaux","car",["Véhicules remarquables","Véhicules cachés (codes)","Voitures de films","Véhicules de récompense","Éditions spéciales"]),
 ("braquages","Braquages & activités criminelles","briefcase",["Opérations de gang","Coffres-forts","Commerces"]),
 ("aquatique","Trésors & plongée","waves",["Trésors de Kenton"]),
 ("collections","Objets à collectionner","layers",["Cartes à collectionner","Magazines & livres","Météorites"]),
 ("trophees","Trophées PS5","trophy",["Platine & or","Argent","Bronze — histoire","Bronze — activités","Bronze — secrets"]),
 ("manquables","Contenus manquables","alert",["Chapitre 1 (passé)","Avant la fin du chapitre 2","Chapitres suivants"]),
 ("completion","Checklist 100 %","check-circle",["Histoire & tâches","Exploration & activités","Découvertes"]),
 ("argent","Argent & économie","dollar",["Objectifs d'argent","Sources de revenus"]),
 ("proprietes","Propriétés & garages","home",["Planques","Garages"]),
 ("mecaniques","Mécaniques & astuces","cpu",["Commandes","Applications du téléphone","Système de jeu"]),
 ("lieux","Mes lieux sur la carte","map-pin",["Intérieurs accessibles","Secrets & curiosités","Objets & collectibles","Autres"]),
]
CATEGORIES, SUBCATS = [], []
for i, (cid, name, icon, subs) in enumerate(CATS):
    CATEGORIES.append({"id": cid, "nameFr": name, "icon": icon, "order": i})
    for j, s in enumerate(subs):
        SUBCATS.append({"id": f"{cid}--{slug(s)}", "categoryId": cid, "nameFr": s, "order": j})
def sub(cid, name):
    sid = f"{cid}--{slug(name)}"
    assert any(s["id"] == sid for s in SUBCATS), sid
    return sid

# ---------------------------------------------------------------- fiches
ENTRIES = []
def E(id, cat, subname, titleFr, titleEn=None, *, desc, status, sources, region=None, place=None,
      chapter=None, mission=None, character=None, time=None, weather=None, equipment=None, money=None,
      prereq=None, steps=None, completion=None, rewards=None, difficulty=None, duration=None,
      missable=False, missableCond=None, repeatable=None, respawn=None, spoiler=0, keywords=None,
      tips=None, warnings=None, related=None, divergence=None, priority=0, kind=None):
    ENTRIES.append({
        "id": id, "titleFr": titleFr, "titleEn": titleEn, "slug": slug(titleEn or titleFr),
        "categoryId": cat, "subcategoryId": sub(cat, subname), "kind": kind,
        "description": desc, "region": region, "locationName": place, "locationId": None,
        "coordinates": None,
        "requiredChapter": chapter, "requiredMissions": [mid(m) for m in ([mission] if isinstance(mission, str) else (mission or []))],
        "requiredCharacter": character, "requiredTime": time, "requiredWeather": weather,
        "requiredEquipment": equipment, "requiredMoney": money, "prerequisites": prereq,
        "walkthroughSteps": steps or [], "completionConditions": completion, "rewards": rewards or [],
        "difficulty": difficulty, "estimatedDuration": duration, "missable": missable,
        "missableConditions": missableCond, "repeatable": repeatable, "respawnConditions": respawn,
        "spoilerLevel": spoiler, "verificationStatus": status, "sources": src(*sources),
        "images": [], "relatedEntries": related or [], "gameVersion": GAME_VERSION,
        "keywords": keywords or [], "tips": tips or [], "warnings": warnings or [],
        "divergence": divergence, "priority": priority,
        "createdAt": VERIF, "updatedAt": VERIF, "lastVerifiedAt": VERIF,
    })

R = lambda t, v=None: {"type": t, "value": v}
PG = "Port Gellhorn"

# ===== Missions principales — chapitre 2
C2 = "Chapitre 2 — Paradise Lost"
MP = "missions-principales"
E("mp-whats-in-the-bag", MP, C2, None, "What's in the Bag?", desc="Première mission du chapitre 2.", status="probable", sources=["finalboss-ch2","gtabites-missions"], region=PG, chapter=2, mission="What's in the Bag?", spoiler=2,
  steps=[{"text":"Lire la note glissée sous la statuette, puis examiner le disque dur."}], kind="story")
E("mp-ambulance-chaser", MP, C2, None, "Ambulance Chaser", desc="Mission principale du chapitre 2.", status="probable", sources=["finalboss-ch2","gtabites-missions"], region=PG, chapter=2, mission="Ambulance Chaser", spoiler=2,
  steps=[{"text":"Détruire l'ambulance, puis quitter la zone."}], kind="story")
E("mp-just-moved-in", MP, C2, None, "Just Moved In", desc="Installation au Starlet Motel.", status="probable", sources=["finalboss-ch2","gtabites-missions"], region=PG, place="Alpha Convenience / Starlet Motel", chapter=2, mission="Just Moved In", spoiler=2,
  steps=[{"text":"Acheter les huit fournitures à Alpha Convenience : soda, barres protéinées, fruits, soupe, gaze, bandanas, tondeuse et trousse de maquillage."},{"text":"Revenir dans la chambre du motel."}], kind="story")
E("mp-girls-trip", MP, C2, None, "Girls' Trip", desc="Rencontre avec Vicki.", status="probable", sources=["finalboss-ch2","gtabites-missions"], region=PG, chapter=2, mission="Girls' Trip", spoiler=2,
  steps=[{"text":"Retrouver Vicki."},{"text":"Ramener Dunk jusqu'à sa caravane."}], kind="story")
E("mp-moses", MP, C2, None, "Moses", desc="Lucia rencontre Moses, mécanicien de Port Gellhorn : c'est le contact le plus utile du chapitre (vente et enregistrement de véhicules).", status="confirmee",
  sources=["zero1-ch2","finalboss-ch2","gta6game-ch2","solucemode-ch2"], region=PG, place="Watkins Auto Parts (garage de Moses)", chapter=2, mission="Moses", character="Lucia", spoiler=2,
  steps=[{"text":"Après Girls' Trip, conduire Lucia jusqu'à Watkins Auto Parts et suivre Moses dans la cour."},{"text":"Tutoriel WAiNK : scanner un véhicule."},{"text":"Trouver un véhicule SANS traceur (si la voiture en a un, en prendre une autre sur les grands axes), l'ouvrir avec le Slim Jim."},{"text":"Le ramener chez Moses, le repeindre et l'enregistrer."}],
  rewards=[R("equipement","Slim Jim (ouverture silencieuse de voitures et de coffres)"),R("autre","Application Scooter Bros"),R("autre","Enregistrement de véhicules et vente de voitures volées")], kind="story")
E("mp-daily-driver", MP, C2, None, "Daily Driver", desc="Livraison d'un Crawler 1982 pour Moses.", status="confirmee", sources=["finalboss-ch2","zero1-ch2","mmoso-ch2","solucemode-ch2"], region=PG, place="Cour de l'ancien Trader's Union, Gellhorn Avenue", chapter=2, mission="Daily Driver", spoiler=2,
  steps=[{"text":"Lire le message sur le Crawler 1982 blanc, dans la cour de l'ancien Trader's Union (Gellhorn Avenue)."},{"text":"Livrer le Crawler à Moses — en bon état si possible."}],
  rewards=[R("argent","≈ 1 250 $ + 500 $ si le Crawler est en bon état (montant rapporté par une seule source)"),R("lieu","Garage de Port Gellhorn"),R("autre","Application Vice City Real Estate (achat de garages)")], kind="story")
E("mp-slam-dunk", MP, C2, None, "Slam Dunk", desc="Mission pour Dunk, débloquée en répondant à ses appels (tâche « Painkiller Supplier »).", status="probable", sources=["finalboss-ch2","gtabites-missions"], region=PG, chapter=2, mission="Slam Dunk", spoiler=2,
  steps=[{"text":"Récupérer les médicaments à l'aérodrome."},{"text":"Ramener Dunk chez lui."}], kind="story")
E("mp-breakfast-run", MP, C2, None, "Breakfast Run", desc="Mission qui débloque le trophée Trust.", status="confirmee", sources=["finalboss-ch2","gta6bugs-trophy"], region=PG, chapter=2, mission="Breakfast Run", spoiler=2,
  steps=[{"text":"Terminer les braquages de boutiques demandés."},{"text":"Échapper à la poursuite deux étoiles."}], rewards=[R("trophee","Trust (bronze, caché)")], related=["tr-trust"], kind="story")
E("mp-coffee-break", MP, C2, None, "Coffee Break", desc="Débloque le changement libre de personnage entre Jason et Lucia, puis quatre boulots à Port Gellhorn.", status="confirmee", sources=["finalboss-ch2","gta6game-ch2","gtabase-kingpin"], region=PG, place="Cuisine du Starlet Motel", chapter=2, mission="Coffee Break", spoiler=2,
  steps=[{"text":"Acheter le café à 2 $ pour Lucia dans la cuisine du Starlet Motel."},{"text":"Revenir à la voiture et suivre le tutoriel : maintenir la croix directionnelle droite + R1 pour changer de personnage."}],
  rewards=[R("autre","Changement de personnage libre"),R("mission","Hit Avery Pawn, Hit Kingpin Bowling, Impounded Vehicle, chaînes de Billy et Bret")], kind="story")
E("mp-afternoon-delight", MP, C2, None, "Afternoon Delight",
  desc="Ta prochaine mission. Vicki veut braquer son patron Frankie au Delights, le club de strip-tease de Port Gellhorn, et partager l'argent. Soir des dames : Lucia entre par devant, Jason doit passer par l'arrière. Un choix (aider ou non les danseurs) sépare la mission en deux variantes au gain identique.",
  status="confirmee", sources=["gtaboss-ad","vgc-ad","sportskeeda-ad","outputlag-ad","allgta-ad","mobalytics-ad"], region=PG, place="Delights (Delights Cabaret), centre de Port Gellhorn",
  chapter=2, mission="Coffee Break", character="Jason et Lucia (les deux rejoignent automatiquement)", spoiler=2, priority=10, difficulty=2, duration=25,
  prereq="Appel de Vicki quelques heures après Coffee Break. Sur la carte, le marqueur rose s'intitule « Rob Vicki's Boss ».",
  steps=[
   {"text":"Sur la carte, sélectionner le marqueur rose « Rob Vicki's Boss » au centre de Port Gellhorn et définir la destination. Se garer près de l'entrée."},
   {"text":"Lucia entre et parle à Vicki au bar.", "warning":"Ne déclenche aucune bagarre devant le club : la mission échoue."},
   {"text":"En Jason : contourner le bâtiment, attendre que les deux videurs s'éloignent, escalader le grillage au fond et entrer par la porte entrouverte (vestiaires). Vicki envoie le code du coffre : 2008."},
   {"text":"Dans les vestiaires, Frankie demande à Jason s'il sait danser : choisir AIDER ou NE PAS AIDER."},
   {"text":"Variante AIDER : Jason rejoint le numéro de policiers de Mario et Lucky. Réaliser « Danser sur scène » puis « Danser avec le public ». Terminer la séquence de Mario avec Jason ou Lucia."},
   {"text":"Variante AIDER (suite) : quand Vicki appelle Lucia, la rejoindre, passer la porte RESTRICTED AREA jusqu'au bureau. Prendre l'argent sur le bureau, ouvrir le coffre avec 2008 et prendre les billets marqués."},
   {"text":"Variante AIDER (suite) : deux bikers du Final Chapter surprennent Lucia. Sauver Lucia, éliminer le biker de la réserve, quitter le club."},
   {"text":"Variante NE PAS AIDER : Mario et son partenaire partent, Frankie fait le show ; Jason sort armé et le braquage commence. Même coffre, même code 2008."},
   {"text":"Fuir les bikers (on peut changer de personnage pendant la poursuite). Variante AIDER uniquement : passer par un magasin de vêtements pour changer la tenue de scène de Jason."},
   {"text":"Retrouver Vicki sur le ponton au bord de l'eau, devant les vieilles autos tamponneuses. Après la cinématique, retour en jeu libre."}],
  completion="La cinématique avec Vicki sur le ponton se termine et le jeu libre reprend. Aucun écran de paie : la part arrive le lendemain sur BuckMe.",
  rewards=[R("argent","10 000 $ via BuckMe le jour suivant (en jeu)"),R("objet","Billets marqués du coffre + argent du bureau")],
  tips=["En cas d'échec : Pause > Recommencer au point de contrôle.","Le code 2008 est identique dans les deux variantes."],
  warnings=["Après cette mission vient Checking Out, qui clôt le chapitre 2 : vois la fiche « Point de non-retour du chapitre 2 » avant de continuer."],
  related=["mq-fin-ch2","ar-15000","mp-checking-out"], kind="story")
E("mp-checking-out", MP, C2, None, "Checking Out",
  desc="Dernière mission du chapitre 2, au Starlet Motel. Elle fait quitter Port Gellhorn. Point de non-retour.",
  status="probable", sources=["finalboss-ch2","outputlag-miss","vicedex-miss"], region=PG, place="Starlet Motel", chapter=2, mission="Afternoon Delight", money=15000, spoiler=2, difficulty=3,
  prereq="Avoir 15 000 $ (objectif « Prepare for Vice City »), avoir payé le loyer de Linda (Behind on Payments), puis recevoir l'appel au sujet de l'article de Cal.",
  steps=[
   {"text":"Retourner au Starlet Motel après l'appel de ton partenaire."},
   {"text":"Sauvegarder dans un emplacement séparé AVANT de toucher la porte de la salle de bain.","warning":"Dernier passage dans cette planque."},
   {"text":"Récupérer la carte « Vicki » à côté des toilettes dans la salle de bain du bureau du motel."},
   {"text":"Récupérer la carte « Victor Maravilla » dans le réfrigérateur de la cuisine."},
   {"text":"Utiliser la porte de la salle de bain, prendre le fusil à pompe sur le lit et se frayer un chemin dans la cour jusqu'à la cafétéria."},
   {"text":"En Lucia : suivre Jason vers la route, prendre la moto d'un biker et suivre le point rose."},
   {"text":"Quand « Jump to the Car » apparaît, maintenir Carré à côté de la voiture, puis tirer dans les pneus des poursuivants."},
   {"text":"Si tu te retrouves dans une poursuite sans point rose ni invite de saut : recharger la dernière sauvegarde manuelle."}],
  completion="Arrivée dans la région suivante et fin du chapitre 2 (trophée caché de fin de chapitre).",
  tips=["Si Vicki n'appelle pas : passer sur Jason, appeler Cal, sauvegarder et relancer le jeu (astuce rapportée, non garantie)."],
  related=["mq-fin-ch2","col-carte-vicki","col-carte-victor"], kind="story")

exec(open(Path(__file__).resolve().parent / "content_extra.py", encoding="utf-8").read())

# lien fiche -> mission décrite ; prérequis = mission précédente
for e in ENTRIES:
    if e["kind"] == "story":
        m = next(x for x in MISSIONS if x["titleEn"] == e["titleEn"])
        e["storyMission"] = m["id"]
        prev = [x for x in MISSIONS if x["chapterId"] == m["chapterId"] and x["order"] == m["order"] - 1]
        e["requiredMissions"] = [prev[0]["id"]] if prev else []

# ===== Argent
E("ar-15000","argent","Objectifs d'argent","Réunir 15 000 $ avant Checking Out","Prepare for Vice City",
  desc="Objectif obligatoire du chapitre 2 : Checking Out ne se lance qu'avec 15 000 $ de côté. Le total de base des sources principales donne 15 150 $, une marge très faible.",
  status="probable", sources=["finalboss-ch2","outputlag-miss","vicedex-miss"], region=PG, chapter=2, mission="Coffee Break", money=15000, priority=9, spoiler=1,
  steps=[{"text":"Afternoon Delight : 10 000 $ (versement BuckMe le lendemain)."},{"text":"Livraisons Moses : Yosemite 1500 (1 850 $), Futo (1 500 $), Hellion (1 400 $)."},{"text":"Kyle — Check Out McKittrick Farm : 400 $."},{"text":"Compléments : vendre des voitures sans traceur à Moses, revendre des bijoux à Dunk, gagner la course du Mud Club (2 500 $ pour la 1re place)."},{"text":"Suivre la progression : Carte > Story > Prepare for Vice City."}],
  warnings=["Le loyer de Linda (≈ 900 $) se paie à part.","Payer les 5 000 $ demandés dans « Collect Chemicals » (Kyle) entame fortement ce total."],
  related=["mp-afternoon-delight","mq-fin-ch2"], kind="goal")
E("ar-loyer-linda","missions-secondaires","Tutoriels et tâches","Payer le loyer de Linda","Behind on Payments",
  desc="Régler la dette du motel à la réception. Si Checking Out n'apparaît pas, c'est souvent cette tâche qui manque.", status="probable", sources=["finalboss-ch2"], region=PG, place="Réception du Starlet Motel", chapter=2, money=900,
  steps=[{"text":"Aller à la réception et payer Linda (montant standard 900 $)."}], spoiler=1, kind="task")

# ===== Missions secondaires — Port Gellhorn
MS = "missions-secondaires"; PGJ = "Port Gellhorn — boulots"
E("ms-avery-pawn", MS, PGJ, "Braquer Avery Pawn", "Hit Avery Pawn", desc="Braquage de la boutique de prêt sur gage de Port Gellhorn, l'un des quatre boulots débloqués après Coffee Break. Compte pour le 100 %.",
  status="confirmee", sources=["finalboss-ch2","gtabase-kingpin","gamingpromax-ch2"], region=PG, place="Avery Pawn", chapter=2, mission="Coffee Break", spoiler=1, priority=7, difficulty=2, duration=10,
  steps=[{"text":"Garer le véhicule de fuite tourné vers la sortie."},{"text":"Menacer l'employé et prendre les bijoux.","warning":"Briser une vitrine ou forcer une porte déclenche l'alarme."},{"text":"Obtenir le code du coffre de l'arrière-boutique en interrogeant l'employé (code non publié par les sources)."},{"text":"Échapper à la recherche deux étoiles."},{"text":"Apporter le sac de bijoux à la caravane de Dunk. Le paiement arrive ensuite sur BuckMe."}],
  rewards=[R("argent","Paiement BuckMe (montant non indiqué)")], kind="side")
E("ms-kingpin", MS, PGJ, "Braquer le Kingpin Bowling", "Hit Kingpin Bowling", desc="Le bowling a été repris par le gang Kolt & Associates. Mission optionnelle requise pour le 100 % et liée au trophée caché Let's Go Bowling.",
  status="confirmee", sources=["powerpyx-kingpin","gtabase-kingpin","finalboss-ch2","theclick-kingpin"], region=PG, place="Kingpin Bowling", chapter=2, mission="Coffee Break", character="Lucia et Jason", spoiler=1, priority=8, difficulty=3, duration=15,
  equipment="Bombe collante et gilet pare-balles (Ammu-Nation)",
  steps=[{"text":"Acheter une bombe collante et un gilet pare-balles chez Ammu-Nation."},{"text":"Éliminer les membres de Kolt & Associates à l'extérieur et entrer."},{"text":"Valeur 1 — Montre de luxe : salle sud-est."},{"text":"Valeur 2 — Fusil Gutterball Moreland 850 : sur le billard, coin nord-est."},{"text":"Valeur 3 — Coffre : petit bureau nord-est. Code rapporté 0300 ; sinon poser la bombe collante, reculer et la faire exploser."},{"text":"Fuir et semer la police (deux étoiles)."}],
  completion="Le trophée tombe une fois la police semée, à condition d'avoir pris les trois valeurs.",
  rewards=[R("trophee","Let's Go Bowling (bronze, caché)"),R("arme","Gutterball Moreland 850 (unique)"),R("objet","Montre de luxe (collection de styles)"),R("argent","Butin estimé 15 100 – 25 600 $ selon une source")],
  divergence="Code 0300 : une seule source, issue d'un walkthrough du jour de sortie. La carte murale de Brooks Boatworks donne les codes en jeu. La bombe collante fonctionne dans tous les cas.",
  related=["tr-lets-go-bowling","ar-gutterball","br-brooks"], kind="side")
E("ms-impound", MS, PGJ, "Récupérer la voiture de la fourrière", "Impounded Vehicle", desc="Récupérer la voiture personnelle de Lucia à la fourrière, près du commissariat de Port Gellhorn.",
  status="probable", sources=["finalboss-ch2","outputlag-miss"], region=PG, place="Fourrière près du commissariat", chapter=2, mission="Coffee Break", spoiler=1, priority=6, difficulty=1, duration=5,
  steps=[{"text":"Repérer l'icône de voiture verte près du commissariat."},{"text":"Enfoncer la clôture de la fourrière jusqu'à la voiture de Lucia."},{"text":"Quitter le parc (poursuite deux étoiles) et sortir de la zone de recherche."}],
  missable=True, missableCond="Inaccessible au début du chapitre 3 (Port Gellhorn sous surveillance policière), puis de nouveau accessible quelques missions plus tard. Rien de définitif.", kind="side")
CM = "Chaînes de missions"
E("ms-mud-club", MS, CM, "Mud Club (Thrillbillies)", "Thrillbillies — Check Out the Mud Club", desc="Course de motos tout-terrain au Thrillbilly Mud Club, comté de Kelly. Début de la chaîne de Billy.",
  status="probable", sources=["finalboss-ch2","keengamer-side"], region="Kelly County", place="Thrillbilly Mud Club", chapter=2, mission="Coffee Break", spoiler=1, priority=6, difficulty=2,
  steps=[{"text":"Après avoir rencontré Wyman pendant Coffee Break, suivre le marqueur du Mud Club."},{"text":"Acheter les tenues des deux personnages au stand de produits dérivés."},{"text":"Louer une Manchez ou une Sanchez chez Roostere's Rentals."},{"text":"Finir devant au moins un pilote."}],
  rewards=[R("argent","2 500 $ pour la 1re place"),R("tenue","Tenues du Mud Club")], related=["mq-mud-club-ue"], kind="side")
E("ms-billy-twist", MS, CM, None, "Twist Wrist, Smash, Grab", desc="Mission de Billy : braquage d'un fourgon blindé à moto.", status="probable", sources=["finalboss-ch2"], region=PG, chapter=2, spoiler=1,
  steps=[{"text":"Après le SMS de Billy, s'asseoir sur le banc à son marqueur et le suivre à moto."},{"text":"Rester sur le fourgon blindé jusqu'à son accident."},{"text":"Poser la charge sur les portes arrière (Triangle), reculer, faire exploser (croix directionnelle droite)."},{"text":"Prendre le sac et suivre Billy en haut de la colline."}], related=["tr-lone-rider"], kind="side")
E("ms-billy-suite", MS, CM, "Suite de la chaîne de Billy", "Mall Rats / The Impaler / Hometown Heroes", desc="Missions suivantes de Billy. La dernière débloque le trophée The Lone Rider.", status="a_verifier", sources=["finalboss-ch2","gta6bugs-trophy"], chapter=2, spoiler=1,
  steps=[], rewards=[R("trophee","The Lone Rider (bronze, caché)")], kind="side")
E("ms-kyle-1", MS, CM, None, "Check Out McKittrick Farm", desc="Kyle McKittrick, pilote d'épandage, cherche quelqu'un pour pulvériser un champ.", status="confirmee", sources=["finalboss-ch2","keengamer-side","showgamer-side"], region=PG, place="Aérodrome à l'est du Starlet Motel", chapter=2, spoiler=1, priority=5, difficulty=2,
  steps=[{"text":"Lire le prospectus devant la réception du Starlet Motel."},{"text":"Aller à l'aérodrome à l'est du motel et accepter le boulot."},{"text":"Décoller, équiper « Spray Chemicals » (emplacement gauche) et pulvériser le champ marqué."},{"text":"Atterrir, se garer et parler à Kyle."}], rewards=[R("argent","400 $")], kind="side")
E("ms-kyle-2", MS, CM, None, "Collect Chemicals", desc="Récupérer des produits chimiques pour Kyle dans un camp du comté de Leonard.", status="probable", sources=["finalboss-ch2"], region="Leonard County", chapter=2, spoiler=1,
  steps=[{"text":"Aller au camp et parler à la femme à l'entrée."},{"text":"Inspecter les produits dans la camionnette blanche : l'équipe demande 5 000 $."},{"text":"Payer pour partir tranquillement, ou prendre la camionnette sans payer (poursuite)."},{"text":"Si le portail reste fermé : sortir du véhicule pour le déclencher, puis le bloquer avec un autre véhicule."},{"text":"Livrer la camionnette à la grange de Kyle."}],
  warnings=["Payer les 5 000 $ ralentit fortement l'objectif des 15 000 $."], kind="side")
E("ms-kyle-3", MS, CM, None, "Buddy?", desc="Fin de la chaîne de Kyle. Le SMS peut n'arriver qu'au chapitre 3 ; les deux fins closent la chaîne.", status="a_verifier", sources=["finalboss-ch2"], chapter=2, spoiler=1, kind="side")
E("ms-bret", MS, CM, None, "Veteran Hunted", desc="Première chasse avec Bret Vogel, vétéran du comté de Lummox. Ouvre ses 15 « Target Decks » (requis à 100 %) et mène au trophée Fair Game.",
  status="confirmee", sources=["finalboss-ch2","gta6game-ch2","keengamer-side","outputlag-100"], region="Lummox County", place="Cabane de Bret", chapter=2, mission="Coffee Break", character="Jason, seul", spoiler=1, priority=6, difficulty=2,
  steps=[{"text":"En Jason seul, monter dans le pick-up de Bret jusqu'aux bois."},{"text":"Cliquer les deux sticks (L3+R3) pour révéler la piste olfactive ; la suivre jusqu'à ce qu'elle devienne jaune près du cerf."},{"text":"Tirer avec le Killtelligence SM-69 offert par Bret : un tir propre à la tête ou au cœur préserve la carcasse."},{"text":"Ramasser le cerf, laisser Bret le charger, conduire jusqu'à la cabane et le porter dans la zone de découpe."}],
  rewards=[R("arme","Killtelligence SM-69 (variante unique)"),R("mission","Target Decks de Bret (violet sur la carte)")], related=["ar-killtelligence","tr-fair-game"], kind="side")
E("ms-missing-persons", MS, CM, "Enquête : personnes disparues (comté de Kelly)", "Missing Persons", desc="Enquête secondaire sur un tueur en série à Port Gellhorn. À terminer au chapitre 2 : commencée au chapitre 3, elle peut bloquer la partie.",
  status="a_verifier", sources=["showgamer-side","retrobroker-ch2","outputlag-miss"], region=PG, place="Starlet Motel → entrepôt en face du garage de Moses", chapter=2, spoiler=1, priority=9, difficulty=2,
  missable=True, missableCond="Risque de blocage (Jason grisé) si elle est lancée au chapitre 3. À finir avant Checking Out.",
  steps=[{"text":"Examiner les avis de disparition au Starlet Motel (une source indique d'appeler le numéro de signalement imprimé dessus)."},{"text":"Entrer dans l'entrepôt abandonné en face du garage de Moses."},{"text":"Trouver et photographier trois indices."},{"text":"Se rendre au lac à l'ouest de Port Gellhorn (étapes suivantes non documentées de façon fiable)."}],
  divergence="Les étapes après le lac et la récompense ne sont pas documentées par les sources consultées.", kind="side")
LM = "Livraisons Moses"
for i,(veh, place, pay, note) in enumerate([
  ("Declasse Yosemite 1500","Bastion Street, sud-ouest de Port Gellhorn","1 850 $",None),
  ("Karin Futo","Docks sud de Draper Island (porte nord, interrupteur mural pour la porte du garage)","1 500 $",None),
  ("Annis Hellion","Allée d'une maison, Orchard Avenue","1 400 $","Le chien peut alerter les occupants."),
  ("BF Bandito","Buckskin Swamp (buggy argenté)",None,"Semer la poursuite avant de livrer."),
  ("Declasse Vamos","Remise à l'est de la maison marquée près de Grayson — clavier 2727",None,None),
  ("Western Nightblade","Repaire du Final Chapter, Ambrosia (moto orange, garage central)",None,None)]):
    E(f"ms-moses-{slug(veh)}", MS, LM, f"Livraison Moses n°{i+1} : {veh}", None, desc=f"Voler la {veh} et la livrer au garage de Moses à Port Gellhorn. Chaque livraison débloque la suivante.",
      status="probable", sources=["finalboss-ch2"], region=PG if i<5 else "Ambrosia", place=place, chapter=2, mission="Moses", spoiler=1, priority=5 if i<3 else 3,
      steps=[{"text":f"Aller à : {place}."},{"text":"Voler le véhicule" + (" — " + note if note else "") + "."},{"text":"Le livrer au garage de Moses."}],
      rewards=[R("argent",pay)] if pay else [], kind="side")
E("ve-sultan-moses","vehicules","Véhicules de récompense","Cadeau de Moses : Sultan","Moses' Gift", desc="Après la dernière livraison, Moses offre une Sultan dans le petit garage à côté de son atelier. On peut la garder ou la vendre.",
  status="probable", sources=["finalboss-ch2","keengamer-side"], region=PG, place="Petit garage à côté de l'atelier de Moses", chapter=2, spoiler=1, rewards=[R("vehicule","Sultan")], kind="vehicle")
TT = "Tutoriels et tâches"
for eid, en, fr, txt in [("ms-pick-up-gun","Pick Up a Gun","Prendre une arme","Acheter une arme chez Gellhorn Outfitters ou en prendre une dans le casier vert. Compte comme tâche optionnelle (100 %)."),
                       ("ms-new-look","New Look","Nouvelle coupe","Acheter n'importe quelle coiffure au salon de Port Gellhorn (Pearl House Hair Salon)."),
                       ("ms-how-do-i-look","How Do I Look?","Nouvelle tenue","Acheter un haut et un bas chez Bargain World.")]:
    E(eid, MS, TT, fr, en, desc=txt, status="probable", sources=["finalboss-ch2","retrobroker-ch2"], region=PG, chapter=2, spoiler=0, priority=4, difficulty=1, duration=3,
      steps=[{"text":txt}], kind="task")
E("ms-kirk", MS, "Inconnus & excentriques", "Chasse au Skunk Ape (Kirk)", "Search for the Skunk Ape", desc="Chaîne « Strangers & Freaks » en trois parties avec Kirk, chasseur de cryptides persuadé que le Skunk Ape existe. Se joue de nuit.",
  status="confirmee", sources=["thegta6map-egg","techbasket-egg","mmoculture-egg","openleonida-egg"], region="Grassrivers", place="Prospectus au bar Skeeter's (Hamlet), puis marais de Pelican Valley", time="Nuit", spoiler=1, priority=5,
  steps=[{"text":"Lire le prospectus de Kirk au bar Skeeter's, à Hamlet."},{"text":"Suivre la chaîne de nuit dans les marais (partie 2 : rechercher des effigies dans les arbres, selon GTABoom)."}],
  rewards=[R("argent","1 000 $ (une source) et suite de missions")], related=["my-skunk-ape","tr-strangers"], kind="side")

# ===== Braquages / coffres
BR="braquages"
E("br-brooks",BR,"Opérations de gang","Brooks Boatworks (Kolt & Associates)","Brooks Boatworks", desc="Opération illégale de Kolt & Associates au nord-est de Port Gellhorn. Une carte murale à l'étage révèle les codes des trois sites Kolt de la ville.",
  status="probable", sources=["theclick-codes","beatcop-codes"], region=PG, place="Nord-est de Port Gellhorn", chapter=2, spoiler=0, priority=7, difficulty=3,
  steps=[{"text":"Entrer par le trou dans la clôture, côté est de l'enceinte. Le site est gardé."},{"text":"Monter l'escalier extérieur du bâtiment gris, suivre la passerelle jusqu'à la pièce du haut."},{"text":"Examiner la carte murale (maintenir L2) : les codes de Brooks Boatworks, La Cascara Motel et Kingpin Bowling sont enregistrés."},{"text":"Code rapporté du coffre : 6823."}],
  completion="Toutes les valeurs clés du site pillées (requis pour les 39 opérations de gang du 100 %).", related=["br-la-cascara","ms-kingpin","cp-gang-ops"], kind="robbery")
E("br-la-cascara",BR,"Opérations de gang","La Cascara Motel (Kolt & Associates)","La Cascara Motel", desc="Autre opération de Kolt & Associates à Port Gellhorn.", status="probable", sources=["theclick-codes","beatcop-codes"], region=PG, place="La Cascara Motel", chapter=2, spoiler=0, priority=6, difficulty=3,
  steps=[{"text":"Récupérer d'abord les codes sur la carte murale de Brooks Boatworks."},{"text":"Code rapporté du coffre : 6969."}], related=["br-brooks"], kind="robbery")
E("br-trailer-cottonmouth",BR,"Coffres-forts","Coffre de la caravane (Burned Houses)","Burned Houses trailer safe", desc="Coffre dans une caravane au sud-ouest de Cottonmouth Lake (Pelican Valley). Il contient une carte à collectionner.",
  status="a_verifier", sources=["gtaboom-cards","beebom-codes"], region="Pelican Valley", place="Sud-ouest de Cottonmouth Lake", spoiler=0,
  steps=[{"text":"Fouiller deux cabanons de Pelican Valley (le code y est indiqué)."},{"text":"Ouvrir le coffre de la caravane."}],
  divergence="Code divergent : 4407 (GTABoom) contre 44017 (Beebom). Essaie 4407 en premier, puis l'indice trouvé dans les cabanons.", kind="robbery")
E("br-nova",BR,"Coffres-forts","Coffre du Nova Auto Junkyard","Nova Auto Junkyard safe", desc="Code de coffre rapporté pour la casse Nova Auto.", status="probable", sources=["beebom-codes"], steps=[{"text":"Code rapporté : 7777 (emplacement précis non documenté par la source)."}], kind="robbery")
E("br-moonstone",BR,"Coffres-forts","Chambre du Moonstone Boutique","Moonstone Boutique room", desc="Code de porte rapporté.", status="probable", sources=["beebom-codes"], steps=[{"text":"Code rapporté : 0420."}], kind="robbery")

# ===== Véhicules remarquables
VR="Véhicules remarquables"; V="vehicules"
VEH = [
 ("ve-drift-elegy","Annis Drifter Elegy '90","'90 Annis Drifter Elegy","Voiture de drift cachée.",PG,"Atelier Qwick-Fix derrière la piste de dragster du Gellhorn International Raceway","probable",["gta6info-rare","ggwtb-rare"],"Garage verrouillé, alarme et traceur rapportés.",8),
 ("ve-penumbra","Maibatsu Penumbra FF '97 (réplique film)","'97 Maibatsu Penumbra FF","Clin d'œil à la voiture de Brian O'Conner (Fast & Furious).","Vespucci Island","Garage d'une villa","confirmee",["prodigy-rare","retrobroker-egg","mythras-rare","mmoculture-egg"],"Faire enregistrer par Moses pour la garder ; Vice Vinyl restaure la livrée. Ouvre le coffre avant de partir (gag du serpent).",6),
 ("ve-emerus-ruby","Emerus « Royal Ruby »","Royal Ruby Emerus","Supercar Ultra-Luxe.","Vespucci Island","Petit garage à l'entrée du manoir, Neptune Circle","probable",["egw-standout","prodigy-rare","gtascoop-rare"],None,5),
 ("ve-emerus-purple","Emerus « Purple Drank »","Progen Purple Drank Emerus","Supercar Ultra-Luxe.","Waxman Island","Conteneur au bord de l'eau, Chatfield Storage and Logistics (parfois devant les conteneurs)","probable",["egw-standout","gtascoop-rare"],None,4),
 ("ve-thrax","Truffade Thrax","Truffade Thrax","Hypercar façon Bugatti.","Boone Speedway / Starfish Island","Sur une remorque à Boone Speedway (GTAScoop) — ou Thrax d'Andrew Node à Starfish Island (GTACulture)","a_verifier",["gtascoop-rare","gtaculture-rare"],"Traceur rapporté.",4),
 ("ve-turbo-ruiner","Turbo Ruiner","Turbo Ruiner","Muscle car flammée.","Key Lento","Devant une maison quelques portes à l'est de celle de Jason","probable",["prodigy-rare","ggwtb-rare"],"Apparition de jour, sans alarme ; enregistrement ≈ 6 000 $.",3),
 ("ve-gauntlet-hellfire","Bravado Gauntlet Hellfire","Bravado Gauntlet Hellfire","Muscle car.","Hamlet","Au fond d'une casse tenue par le gang M7","probable",["prodigy-rare"],None,3),
 ("ve-red-hot-hustler","Vapid « Red Hot » Hustler","Vapid Red Hot Hustler","Véhicule remarquable.","Capri","Coin du parking du La Costa Hotel","probable",["egw-standout"],"Verrouillé et sous alarme ; revente rapportée 6 545 $.",3),
 ("ve-bloodbath-phoenix","Imponte « Bloodbath » Phoenix","Imponte Bloodbath Phoenix","Véhicule remarquable.","Salton","Sous un auvent métallique, Slator Towing Inc (entre SW 7th et SW 8th Avenue)","probable",["egw-standout"],None,2),
 ("ve-class-act-comet","Pfister « Class Act » Comet","Pfister Class Act Comet","Véhicule remarquable.","Starfish Island","Coin d'une allée de manoir au sud-ouest, devant deux portes de garage","probable",["egw-standout"],None,2),
 ("ve-anarchist-dominator","Dominator « Anarchist »","Anarchist Dominator","Muscle car noir mat aux phares bleus.","Starfish Island","Dernier étage du parking de Dynamics Fitness","probable",["ggwtb-rare"],"De jour, sans sécurité.",2),
 ("ve-gold-tempesta","Pegassi Tempesta « Gold Rush »","Pegassi Gold Rush Tempesta","Supercar dorée.","Ocean Beach","Devant Cirque de Cuisine","probable",["gtaculture-rare"],"Cloneur de clés (chapitre 3) et traceur avancé.",2),
 ("ve-driveshaft-banshee","Bravado Banshee « DriveShaft »","Bravado DriveShaft Banshee","Banshee surélevée pour la course sur terre.","Hamlet","Dans une casse","probable",["gtabase-standout"],None,3),
 ("ve-midnight-avarus","LCC Avarus « Midnight Sun »","LCC Midnight Sun Avarus","Chopper unique (set Chopper).","Hamlet","Dans un garage","probable",["gtabase-standout"],None,3),
 ("ve-black-moth-kamacho","Camus Kamacho « Black Moth »","Camus Black Moth Kamacho","Valeur clé de l'opération La Polilla Negra.","Watson Bay","Garage sous la planque de Watson Bay","probable",["gta6info-rare"],None,2),
]
for eid, fr, en, d, reg, place, st, srcs, note, prio in VEH:
    E(eid, V, VR, fr, en, desc=d + " Les véhicules remarquables s'identifient en les scannant avec l'appli WAiNK ; ils ne comptent pas dans les 200 scans du 100 %.", status=st, sources=srcs, region=reg, place=place, spoiler=0, priority=prio,
      steps=[{"text":f"Se rendre à : {place}."},{"text":"Scanner le véhicule avec WAiNK pour l'enregistrer dans Progression > Véhicules."}] + ([{"text":note}] if note else []),
      tips=["Les véhicules volés se conservent en les faisant enregistrer chez Moses (débloqué au chapitre 2)."],
      divergence=("Deux emplacements différents selon les sources." if st=="a_verifier" else None), kind="vehicle")
E("ve-dominator-buggy",V,"Éditions spéciales","Dominator Buggy '67 (Ultimate Edition)","'67 Dominator Buggy", desc="Récompense de la tâche Mud Club de Wyman, réservée à l'Ultimate Edition.", status="probable", sources=["outputlag-miss"], region="Kelly County", place="Paradise Garage", chapter=2,
  missable=True, missableCond="Peut disparaître à la fin du chapitre 2 (rapports de joueurs).", spoiler=1, priority=7, related=["mq-mud-club-ue"], kind="vehicle")

# ===== Armes
A="armes"; AU="Armes uniques"
E("ar-gunnut-sms",A,AU,"Gun Nut SMS-01 (sniper)","Shrewsbury Gun Nut SMS-01", desc="Fusil de précision unique à motif patriotique, dans la maison d'un passionné d'armes à Key Lento.", status="confirmee", sources=["gtabase-sms","game8-sms","libcity-weap"], region="Leonida Keys", place="Gun Nut House, sud-est de Key Lento (la boutique Wonder Whale est au nord-ouest)", spoiler=0, priority=5, difficulty=1,
  steps=[{"text":"Monter l'escalier extérieur de la Gun Nut House et enfoncer la porte."},{"text":"Prendre le fusil dans la mallette sur le comptoir de la cuisine."},{"text":"Un homme armé surgit : l'éliminer (sans niveau de recherche selon Game8) et repartir."}], rewards=[R("arme","Gun Nut SMS-01")], related=["ar-gunnut-house"], kind="weapon")
E("ar-gunnut-house",A,AU,"Gun Nut House : autres armes","Gun Nut House", desc="La même maison contiendrait d'autres armes.", status="probable", sources=["explore-gunnut","gta6fg-weap"], region="Leonida Keys", place="Gun Nut House, Key Lento",
  steps=[{"text":"Lance-roquettes Hauners H-AT dans la baignoire."},{"text":"Mitrailleuse Goodwin LMG 6."},{"text":"Fusil à pompe derrière une valise dans une chambre."}], kind="weapon")
E("ar-gutterball",A,AU,"Gutterball Moreland 850 (fusil à pompe)","Gutterball Moreland 850", desc="Fusil à pompe unique, l'une des trois valeurs du Kingpin Bowling.", status="confirmee", sources=["finalboss-ch2","theclick-kingpin","gtabase-kingpin"], region=PG, place="Kingpin Bowling, billard au nord-est", chapter=2, mission="Coffee Break", spoiler=1, priority=7, related=["ms-kingpin"], kind="weapon")
E("ar-killtelligence",A,AU,"Killtelligence SM-69 (fusil)","Killtelligence SM-69", desc="Variante unique offerte par Bret pendant Veteran Hunted.", status="confirmee", sources=["finalboss-ch2","gta6game-ch2"], region="Lummox County", chapter=2, mission="Coffee Break", character="Jason", spoiler=1, priority=5, related=["ms-bret"], kind="weapon")
E("ar-hawk-morgan",A,"Équipements","Revolvers Hawk & Little Morgan","Hawk & Little Morgan revolvers", desc="Bonus de précommande / Ultimate Edition (numéros de série 291002 pour Lucia, 311006 pour Jason). Le Vintage Vice City Pack ajoute une finition palmiers.", status="probable", sources=["retrobroker-egg","gta6fg-weap"], keywords=["edition","precommande"], kind="weapon")

# ===== Mystères
MY="mysteres"
E("my-ufo",MY,"OVNI","Enlèvement extraterrestre","UFO abduction", desc="Une soucoupe apparaît la nuit sur une route de terre du comté de Kelly et enlève le personnage. Accessible dès le chapitre 2 : tu es en plein dans la bonne période.",
  status="confirmee", sources=["retrobroker-egg","mmoculture-egg","gtazone-egg","techbasket-egg","gta6bugs-trophy"], region="Kelly County", place="Route de terre au nord-ouest du Starlet Motel, à l'est de Port Gellhorn", chapter=2, time="Après 2 h du matin", prereq="Venir seul (sans partenaire).", spoiler=1, priority=9, difficulty=1, duration=10,
  steps=[{"text":"Attendre la nuit, après 2 h du matin, et venir seul."},{"text":"Rouler sur la route de terre au nord-ouest du Starlet Motel jusqu'à l'apparition de l'OVNI."},{"text":"Se laisser enlever."}],
  completion="Trophée The Truth Is Out There débloqué.", rewards=[R("trophee","The Truth Is Out There (bronze, caché)")],
  divergence="Une source parle d'un événement sur trois jours ; les autres d'une seule nuit après 2 h.", related=["my-ufo-suite","tr-truth"], kind="secret")
E("my-ufo-suite",MY,"OVNI","Suite : sauver l'alien de South Point Airfield","Alien lab rescue", desc="Après l'enlèvement, un rêve dans un laboratoire mène à une installation secrète sous South Point Airfield, au sud de Hamlet.",
  status="probable", sources=["retrobroker-egg","techbasket-egg","openleonida-egg"], region="Grassrivers", place="Sous South Point Airfield, sud de Hamlet", spoiler=1, priority=7, difficulty=3, related=["my-ufo"],
  steps=[{"text":"Dormir dans un lit de planque : un rêve commence dans un laboratoire."},{"text":"Passer discrètement la salle des œufs, jusqu'au clavier verrouillé. Compter les traits gravés au-dessus de la porte pour obtenir le code à 4 chiffres."},{"text":"Aligner les lumières du panneau à quatre boutons."},{"text":"Prendre la bouteille de lait (pièce de gauche) et la mettre dans la machine (pièce de droite) pour se réveiller."},{"text":"Aller à South Point Airfield : forcer le portail ou escalader une clôture jusqu'à une trappe sur le toit."},{"text":"Taper le code du rêve à l'ascenseur et descendre ; refaire les puzzles pour ouvrir la capsule de l'alien."},{"text":"Porter l'alien jusqu'à l'ascenseur pendant que le gaz envahit le site. Dehors, l'OVNI le récupère."}],
  rewards=[R("autre","Amélioration permanente de la santé, de l'endurance et de la concentration (Focus)")],
  divergence="Code du rêve variable selon les rapports (2341, 2134, 2314) et séquence du panneau (4-3-4-3-1) non garantie : compte les traits dans TON rêve.", kind="secret")
E("my-skunk-ape",MY,"Cryptides","Le Skunk Ape (Bigfoot)","Skunk Ape", desc="Version locale de Bigfoot, inspirée de la légende du « singe des marais » de Floride.", status="confirmee", sources=["retrobroker-egg","openleonida-egg","gtazone-egg","thegta6map-egg"], region="Grassrivers (Mariana County)", place="Routes boisées au sud de Hamlet, rive est de Cottonmouth Lake", spoiler=0, priority=6,
  steps=[{"text":"Rouler dans les marais au sud de Hamlet ou près de Cottonmouth Lake, guetter grognements et fumées : la créature mange un cerf."},{"text":"Ne pas tirer : elle est immunisée en jeu libre et s'enfuit."},{"text":"La suivre à pied (piste olfactive L3+R3) jusqu'à une effigie de bois dans un arbre ; respirer les spores déclenche une cinématique."}],
  related=["ms-kirk"], kind="secret")
E("my-monument",MY,"Énigmes non résolues","Monument of Leonidan Supremacy","Monument of Leonidan Supremacy", desc="Monument scannable avec WAiNK. Son énigme de carte stellaire n'était pas résolue au lancement.", status="probable", sources=["retrobroker-egg"], region="Kelly County", place="Nord de Port Gellhorn, près de Manifest Canyon", spoiler=0, priority=4,
  steps=[{"text":"Scanner le monument avec WAiNK (compte comme lieu WAiNK)."}], kind="secret")
E("my-meteorite",MY,"Énigmes non résolues","Site d'impact de météorite","Meteorite crash site", desc="Une météorite lumineuse est tombée dans le parc national. Plus facile à repérer de nuit ; elle donne un fragment de météorite à collectionner.", status="probable", sources=["mmoculture-egg","biglead-coll"], region="Mount Kalaga National Park", time="Nuit (recommandé)", spoiler=0, kind="secret")
E("my-crab",MY,"Rumeurs","Crabe géant de laboratoire","Giant lab crab", desc="Un crabe géant serait caché dans un avant-poste de recherche de Pelican Valley. Non confirmé ; la communauté cherche encore.", status="rumeur", sources=["retrobroker-egg","openleonida-egg"], region="Pelican Valley", kind="secret")
E("my-portal-2002",MY,"Rumeurs","Portail vers Vice City 2002","Vice City portal", desc="Des titres évoquent un portail vers 2002 (12 centrales électriques, chemise et hélicoptère de Tommy). Détails non vérifiés.", status="a_verifier", sources=["retrobroker-egg","thegta6map-egg","openleonida-egg"], region="Vice City", kind="secret")

# ===== Easter eggs
EE="easter-eggs"
E("ee-egg-nest",EE,"Objets inhabituels","Le vrai œuf de Pâques","Easter egg nest", desc="Un nid avec des œufs en haut de la plus haute tour radio/TV. Lancer un œuf du sommet déclenche une cinématique où il s'écrase sur un passant ou une voiture.", status="confirmee", sources=["retrobroker-egg","thegta6map-egg","techbasket-egg","mmoculture-egg"], region="Vice City / South Vice-Dale County", place="Sommet de la plus haute tour radio", spoiler=0, priority=4, duration=8,
  steps=[{"text":"Grimper les échelles de la tour (6 à 7 minutes)."},{"text":"Prendre un œuf dans le nid et le lancer depuis le sommet."}], kind="easter")
E("ee-dexter",EE,"Cinéma & séries","Appartement de Dexter Morgan","Dexter Morgan's apartment", desc="Référence à la série Dexter : kit de tueur sur un toit et bateau rappelant le « Slice of Life » amarré à proximité.", status="probable", sources=["retrobroker-egg","thegta6map-egg","gtazone-egg"], region="Vice City", place="Washington Island, Trinity Apartments / Bay Harbor", spoiler=0,
  steps=[{"text":"Monter sur le toit de l'immeuble."}], kind="easter")
E("ee-michael-boat",EE,"Références à la série","Le bateau volé de Michael (GTA V)","Michael's stolen boat", desc="Le bateau de Michael De Santa près de la maison de Jason.", status="probable", sources=["thegta6map-egg"], region="Leonida Keys", chapter=1, missable=True, missableCond="Chapitre 1 uniquement — probablement déjà inaccessible pour toi.", kind="easter")
E("ee-dog-island",EE,"Objets inhabituels","Le chien en jet-ski et Dog Island","Jet-ski dog & Dog Island", desc="En nageant seul longtemps en eau profonde, on entend des aboiements et un chien vient au secours.", status="probable", sources=["retrobroker-egg"], region="Gambit Bay / Leonida Bay",
  steps=[{"text":"Nager seul environ 5 minutes en eau profonde jusqu'à entendre aboyer."},{"text":"Rester à bord pendant le sauvetage."},{"text":"Sur Dog Island : lunettes Sports Wrap Shades dans une caisse près d'un bateau retourné, et un portefeuille enterré (1 200 $)."}],
  rewards=[R("tenue","Sports Wrap Shades"),R("argent","1 200 $")], kind="easter")
E("ee-vercetti",EE,"Références à la série","Hôtel Ocean View et manoir façon Vercetti","Ocean View Hotel & mansion", desc="Hommages visuels à GTA Vice City.", status="probable", sources=["retrobroker-egg","gmtreks-egg"], region="Vice City", place="Ocean Beach (hôtel) ; Starfish Island (manoir)", related=["tr-in-the-beginning"], kind="easter")
E("ee-gtav-ringtone",EE,"Références à la série","Sonnerie de Michael (GTA V)","Wind Chimes ringtone", desc="La sonnerie « Wind Chimes » de Michael est disponible dans les réglages du téléphone.", status="probable", sources=["gmtreks-egg"], kind="easter")
E("ee-liberty-sign",EE,"Références à la série","Panneau vers Liberty City","Fingerpost to Liberty City", desc="Panneau indicateur à scanner avec WAiNK.", status="probable", sources=["openleonida-egg"], region="Permit Keys", equipment="Bateau", kind="easter")
E("ee-spy-vessel",EE,"Objets inhabituels","Navire espion abandonné","Derelict Spy Vessel", desc="Épave à visiter en bateau.", status="probable", sources=["openleonida-egg"], region="Permit Keys", equipment="Bateau", kind="easter")
E("ee-belleville",EE,"Objets inhabituels","Garage du PNJ « conscient »","Self-aware NPC garage", desc="Maison jaune du nord de Belleville dont le garage contient une météorite et la carte violette Illuminaughty.", status="probable", sources=["gtaboom-coll"], region="Belleville", place="Maison jaune, nord de Belleville", related=["my-meteorite"], kind="easter")

# ===== Aquatique (trésors de Kenton)
AQ="aquatique"; TK="Trésors de Kenton"
for eid, fr, en, wreck, reg in [("aq-golden-pendant","Pendentif en or","Golden Pendant","Nuestra Señora de la Ética Laxa",None),("aq-silver-flask","Flasque en argent","Silver Hip Flask","Urca de Santa Sierra",None),("aq-ceramic-pirate","Pirate en céramique","Ceramic Pirate","Bobcat Dive Site","Watson Bay"),("aq-gold-doubloon","Doublon d'or (sous les trois cabanes)","Gold Doubloon","Sous le groupe de trois cabanes","Watson Bay")]:
    E(eid, AQ, TK, fr, en, desc=f"Un des trésors de Kenton : plonger à l'épave ({wreck}) et le déterrer avec le détecteur de métaux.", status="probable", sources=["gtabase-treasure"], region=reg, place=wreck, equipment="Détecteur de métaux, équipement de plongée", mission="Island Dreams",
      steps=[{"text":f"Plonger sur le site : {wreck}."},{"text":"Utiliser le détecteur de métaux et déterrer l'objet."}], related=["cp-kenton","cp-underwater","tr-boat-accident"], kind="treasure")

# ===== Collections (cartes)
CC="collections"; CA="Cartes à collectionner"
CARDS = [
 ("col-carte-vicki","Carte « Vicki »",None,"Starlet Motel — salle de bain du bureau, à côté des toilettes",PG,["finalboss-ch2"],True,"Ramassée pendant Checking Out ; dernier passage au motel."),
 ("col-carte-victor","Carte « Victor Maravilla »",None,"Starlet Motel — réfrigérateur de la cuisine",PG,["finalboss-ch2"],True,"Ramassée pendant Checking Out ; dernier passage au motel."),
 ("col-carte-mateo","Carte Mateo Caballero (Vice City Flamingos)","Vice City Flamingos","Mini-golf aux dinosaures abandonné, sous l'aérodrome de Kyle (un peu à l'ouest) ; tente-cage au fond, trou n°2, à côté d'un sac à dos","Frogswater",["pushsquare-cards"],False,None),
 ("col-carte-jada","Carte Jada Watts (Jack of Hearts Dancers)","Jack of Hearts Dancers","Petite plage avec un siège de toilettes et une télé posés près du rivage","Bobcat Key",["oslink-cards"],False,None),
 ("col-carte-kadisha","Carte Kadisha Pink (Jack of Hearts Dancers)","Jack of Hearts Dancers","Maison rouge délabrée près de l'autoroute : entrer, tourner à gauche, dernière pièce, sur le lit","VCIA (Vice City)",["oslink-cards"],False,None),
 ("col-carte-lavinia","Carte Lavinia Deep Red (Nine1Nine Dancers)","Nine1Nine Dancers","Bureau de l'entrepôt accessible dans la zone réglementée","Draper Island",["biglead-coll"],False,None),
 ("col-carte-robbie","Carte Robbie Stine Silver (Liberty City Wrath)","Liberty City Wrath","Bâtiment à la grande cheminée au sud de la station 247 Gas West Kalaga : échelle puis porte du bureau","Mount Kalaga",["biglead-coll"],False,None),
 ("col-carte-illuminaughty","Carte violette Illuminaughty",None,"Garage de la maison jaune, nord de Belleville","Belleville",["gtaboom-coll"],False,None),
 ("col-carte-burned-houses","Carte du coffre de la caravane (Burned Houses)",None,"Coffre de la caravane au sud-ouest de Cottonmouth Lake","Pelican Valley",["gtaboom-cards"],False,None),
]
for eid, fr, setname, place, reg, srcs, miss, mcond in CARDS:
    E(eid, CC, CA, fr, None, desc="Carte à collectionner." + (f" Set : {setname}." if setname else "") + " Les sets complets comptent pour le 100 % (15 sets sur 18) et le trophée Don't Touch My Deck (3 sets).", status="probable", sources=srcs, region=reg, place=place, chapter=2 if miss else None, mission="Afternoon Delight" if miss else None,
      missable=miss, missableCond=mcond, spoiler=1 if miss else 0, priority=8 if miss else 2, steps=[{"text":f"Se rendre à : {place}."},{"text":"Ramasser la carte."}], related=["cp-cards","tr-deck"], kind="collectible")
E("col-revente-cartes",CC,CA,"Où vendre ses cartes","Collectors", desc="Certains prêteurs sur gage achètent les cartes, et certains sets valent plus que d'autres.", status="probable", sources=["pushsquare-cards"],
  steps=[{"text":"Pavé tactile > Exploration > Collectors > Pawn Shops : repérer ceux qui achètent des cartes."}], kind="info")

# ===== Propriétés
PR="proprietes"
E("pr-starlet",PR,"Planques","Starlet Motel","Starlet Motel", desc="Planque de Jason et Lucia pendant tout le chapitre 2.", status="confirmee", sources=["mmoso-ch2","gta6game-ch2","vicedex-miss"], region=PG, chapter=2, missable=True, missableCond="Perdue à la fin du chapitre 2 (Checking Out).", spoiler=1, priority=6, related=["mq-fin-ch2"], kind="property")
E("pr-garage-pg",PR,"Garages","Garage de Port Gellhorn","Port Gellhorn Garage", desc="Garage offert via Moses après Daily Driver ; il débloque l'appli Vice City Real Estate.", status="confirmee", sources=["zero1-ch2","mmoso-ch2","gamingpromax-ch2"], region=PG, chapter=2, mission="Daily Driver", spoiler=1, kind="property")
E("pr-little-boxes",PR,"Garages","Acheter les 8 garages","Vice City Real Estate", desc="Huit garages sont à vendre via l'appli (les 4 garages de l'histoire ne comptent pas). Trophée Little Boxes.", status="probable", sources=["gta6bugs-trophy","gtaculture-rare"], chapter=2, mission="Daily Driver", related=["tr-little-boxes"], kind="property")

# ===== Mécaniques
ME="mecaniques"
MECH = [
 ("me-switch","Commandes","Changer de personnage","Maintenir la croix directionnelle droite + R1 (après Coffee Break).",["finalboss-ch2","gta6game-ch2"],"confirmee"),
 ("me-scent","Commandes","Piste olfactive / indices","Cliquer L3 + R3 révèle les pistes (chasse, Skunk Ape).",["finalboss-ch2","retrobroker-egg"],"confirmee"),
 ("me-waink","Applications du téléphone","Appli WAiNK","Scanne véhicules, lieux et curiosités. 100 lieux = trophée You WAiNKer! ; 200 modèles de base sur 277 = ligne du 100 %.",["outputlag-100","gta6bugs-trophy"],"confirmee"),
 ("me-buckme","Applications du téléphone","BuckMe et épargne familiale","Les paiements de missions arrivent sur BuckMe. L'argent placé en Family Savings est protégé au changement de chapitre.",["gtaside-miss","outputlag-miss","gtaboss-ad"],"probable"),
 ("me-saves","Système de jeu","Pas de rejouabilité des missions","Les missions ne peuvent pas être rejouées. 15 emplacements de sauvegarde manuelle + 1 auto : garde une sauvegarde au début et à la fin de chaque chapitre.",["vicedex-miss","outputlag-miss"],"confirmee"),
 ("me-uniques","Système de jeu","Armes uniques permanentes","Une variante unique reste acquise même après mort, arrestation ou abandon, et sert aux deux personnages. Le jeu compte 130 variantes (onglet Variants de la progression).",["libcity-weap","keengamer-weap","gta6fg-weap"],"confirmee"),
 ("me-trackers","Système de jeu","Traceurs de véhicules","Certaines voitures ont un traceur : Moses n'accepte que des véhicules sans traceur. Le Cloneur de clés (chapitre 3) ouvre les voitures de luxe.",["zero1-ch2","gtaculture-rare"],"probable"),
 ("me-safe-codes","Système de jeu","Obtenir un code de coffre","Interroger l'employé ou le receleur pendant un braquage, ou trouver des documents (carte murale…). À défaut, une bombe collante ouvre le coffre, mais attire la police.",["beebom-codes","beatcop-codes","finalboss-ch2"],"confirmee"),
 ("me-focus","Commandes","Combat Focus","Jauge de concentration qui ralentit le combat ; 5 éliminations en une utilisation = trophée Gunslinger.",["gta6bugs-trophy"],"probable"),
 ("me-criminal","Système de jeu","Profil criminel","Tes actions modifient ton profil criminel ; active ses notifications pour suivre le trophée Actions Speak Louder (500 actions).",["gta6bugs-trophy","outputlag-miss"],"probable"),
]
MECH.append(("me-interieurs","Système de jeu","Repérer les bâtiments accessibles","Sur la carte du jeu, les bâtiments où l'on peut entrer sont d'un bleu plus foncé que les bâtiments décoratifs. Le mode Focus révèle aussi les portes utilisables et les entrées sous alarme. Marque ceux que tu visites sur la carte de l'app (appui long).",["gameriv-interiors"],"probable"))
for eid, s, fr, d, srcs, st in MECH:
    E(eid, ME, s, fr, None, desc=d, status=st, sources=srcs, spoiler=0, kind="tip")

# ===== Checklist 100 % (35 lignes)
CP="completion"
C100 = [
 ("Histoire & tâches","cp-story","Terminer l'histoire","Story completion","Toutes les missions principales jusqu'au générique",None,None),
 ("Histoire & tâches","cp-optional","Tâches optionnelles","Optional tasks","100","Missions secondaires, livraisons, marqueurs violets, chaque méditation.",None),
 ("Histoire & tâches","cp-gang-ops","Opérations de gang","Gang operations","39 sur 39","Icônes jaunes ; piller chaque valeur clé. Progression > Gangs.",2),
 ("Histoire & tâches","cp-banks","Braquages de banques","Bank jobs","22 sur 22","Après Credit Check (chapitre 3) ; tiroir-caisse ET coffre.",3),
 ("Histoire & tâches","cp-payday","Agences de prêt sur salaire","Payday loan jobs","7 sur 7","S'ouvrent avec les banques au chapitre 3.",3),
 ("Histoire & tâches","cp-smash","Smash 'N' Grabs","Smash 'N' Grabs","34 sur 35","Prêteurs sur gage et bijouteries ; piller aussi le coffre de l'arrière-boutique.",None),
 ("Histoire & tâches","cp-stickups","Braquages de commerces","Stick Ups","50 sur 91","Supérettes, magasins d'alcool, fast-foods. Carte > Robberies > Stick Ups.",None),
 ("Histoire & tâches","cp-narcotics","Drogue revendue","Narcotics fenced","100 000 $","Vendre à n'importe quel receleur ; le stock invendu ne compte pas.",None),
 ("Histoire & tâches","cp-jewelry","Bijoux revendus","Jewelry fenced","100 000 $","Butin de bijouteries vendu à un receleur.",None),
 ("Histoire & tâches","cp-marked","Billets marqués blanchis","Marked bills fenced","250 000 $","Argent des banques et prêts sur salaire ; nécessite le Dye Pack Jammer (Credit Check).",3),
 ("Histoire & tâches","cp-vaults","Chambres fortes","Vaults hit","8 sur 8","Grandes banques, via une mission optionnelle du chapitre 4.",4),
 ("Histoire & tâches","cp-vehicles-fenced","Véhicules revendus","Vehicles fenced","200 000 $","Commence avec Moses au chapitre 2 ; Pay 'n' Spray et liste de Randy au chapitre 3.",2),
 ("Exploration & activités","cp-kenton","Sets de Kenton","Kenton sets","5 sur 7","Fais les sept : la ligne sous-marine en a besoin. Progression > Personnages > Kenton Rees.",None),
 ("Exploration & activités","cp-cards","Sets de cartes à collectionner","Collectible card sets","15 sur 18","Seuls les sets complets comptent.",None),
 ("Exploration & activités","cp-waink","Lieux WAiNK scannés","WAiNK locations","100","Progression > Collections > WAiNK Locations.",None),
 ("Exploration & activités","cp-underwater","Découvertes sous-marines","Underwater discoveries","33 sur 33","Plongées de Kenton, à partir d'Island Dreams.",None),
 ("Exploration & activités","cp-magazines","Magazines, livres et BD","Magazines, books and comics","30 sur 34","Les échanges de livres comptent, pas les doublons.",None),
 ("Exploration & activités","cp-meditation","Méditations","Meditation spots","15 sur 18","Les spots extérieurs comptent une fois pour Jason et une fois pour Lucia.",None),
 ("Exploration & activités","cp-flamingos","Flamants roses à cocaïne","Cocaine flamingos","100 sur 125","Uniquement ceux au bec noir et blanc ; ceux au bec jaune et noir sont décoratifs.",None),
 ("Exploration & activités","cp-playlists","Playlists uniques","Unique playlists","2 sur 2","Via des affiches scannables.",None),
 ("Exploration & activités","cp-styles","Styles découverts","Discovered styles","70 sur 79","Magazines de tatouage et montres de luxe notamment.",None),
 ("Exploration & activités","cp-races","Courses uniques gagnées","Unique races won","30 sur 40","Carte > Activités > Racing.",None),
 ("Exploration & activités","cp-race-gold","Défis de course en or","Race challenge golds","10 sur 13",None,None),
 ("Exploration & activités","cp-shooting","Stands de tir en or","Shooting range golds","42 sur 42","Acheter le pass à 5 $ à chaque stand.",None),
 ("Exploration & activités","cp-videogames","Jeux vidéo joués","Video games played","4 sur 4","Lancer chaque jeu suffit ; Bang For Your Buck est uniquement en borne d'arcade.",None),
 ("Exploration & activités","cp-pool","Adversaires au billard","Pool opponents","5 sur 7","L'adversaire du Delights disparaît après le chapitre 2 (voir manquables).",None),
 ("Exploration & activités","cp-minigolf","Parcours de mini-golf","Mini golf courses","2 sur 3","Les golfs classiques ne comptent pas.",None),
 ("Exploration & activités","cp-hoops","Paniers de basket","Basketball hoops","90 sur 100","Carte > Exploration > Points d'intérêt.",None),
 ("Exploration & activités","cp-drones","Contre-la-montre de drones","Drone time trials","42 sur 42","Top Fun Drones : 3 courses par lieu, battre le temps des deux premières pour ouvrir la troisième.",None),
 ("Exploration & activités","cp-stunts","Cascades","Stunts","300 sur 397","Quatre types, tout mélange compte.",None),
 ("Exploration & activités","cp-challenges","Défis","Challenges","70 sur 80","Beaucoup se valident seuls : vérifier tard.",None),
 ("Exploration & activités","cp-bret","Target Decks de Bret","Bret's target decks","15 sur 15","Jason uniquement ; tirs propres à la tête ou au cœur.",2),
 ("Découvertes","cp-vehicles","Modèles de véhicules scannés","Base model vehicles","200 sur 277","WAiNK ; bateaux et avions comptent, pas les véhicules remarquables.",None),
 ("Découvertes","cp-weapons","Armes standard","Standard issue weapons","50 sur 66","Tenir chaque arme une fois suffit.",None),
 ("Découvertes","cp-animals","Animaux étudiés","Animals studied","100 sur 255","Aux jumelles ; pas besoin de chasser.",None),
]
for s, eid, fr, en, need, how, ch in C100:
    E(eid, CP, s, fr, en, desc=f"Objectif requis : {need}." + (f" {how}" if how else ""), status="confirmee", sources=["outputlag-100","timesaver-100","redbull-100","vicesplat-100"], chapter=ch, spoiler=0, kind="checklist",
      completion=f"Atteindre {need} dans le menu de progression du jeu.")

# ===== Trophées (55)
TR="trophees"
def tsub(grade, hidden, story):
    if grade in ("Platine","Or"): return "Platine & or"
    if grade == "Argent": return "Argent"
    if story: return "Bronze — histoire"
    return "Bronze — secrets" if hidden else "Bronze — activités"
TROPHIES = [
 ("tr-platinum","Vice Got a Price!","Platine",False,"Obtenir tous les autres trophées.",None,None,False),
 ("tr-long-road","A Long Road","Or",False,"Atteindre 100 % de complétion.","Le plus long ; ta progression actuelle compte déjà.",None,False),
 ("tr-get-off","You Gotta Know When to Get Off","Or",True,"Terminer la dernière mission de l'histoire.","Le jeu libre continue ensuite.",("The End of the Road",5),True),
 ("tr-stunts","Cunning Stunts","Argent",False,"Réaliser 250 cascades.","Tout type compte ; passer sous les ponts est le plus rapide.",None,False),
 ("tr-shootist","The Shootist","Argent",False,"Médaille d'or à tous les défis de stand de tir.","42 médailles d'or au total.",None,False),
 ("tr-strangers","Strangers & Freaks","Argent",False,"Terminer 8 chaînes de missions d'inconnus à travers Leonida.","Le jeu n'indique pas lesquelles comptent : surveille le compteur.",None,False),
 ("tr-deck","Don't Touch My Deck","Argent",False,"Compléter 3 sets de cartes à collectionner.","N'importe quels 3 sets.",None,False),
 ("tr-wainker","You WAiNKer!","Argent",False,"Utiliser WAiNK sur 100 lieux.","Monuments et curiosités.",None,False),
 ("tr-max-withdrawal","Maximum Withdrawal","Argent",False,"Braquer 5 chambres fortes et s'enfuir.","Les chambres fortes s'ouvrent au chapitre 4.",None,False),
 ("tr-paradise","Just Like Paradise","Bronze",True,"Terminer Gone Fishing.","Première mission de Jason.",("Gone Fishing",1),True),
 ("tr-paradise-lost","Paradise Lost","Bronze",True,"Terminer le chapitre 1.",None,("Discharge Time",1),True),
 ("tr-tadm","T**s Ass Drug Money","Bronze",True,"Terminer le chapitre 2.",None,("Checking Out",2),True),
 ("tr-vcbaby","Vice City, Baby!","Bronze",True,"Terminer le chapitre 3.",None,("The Cartel Heist",3),True),
 ("tr-topworld","Top Of The World, Ma","Bronze",True,"Terminer le chapitre 4.",None,("Starting From Zero",4),True),
 ("tr-trust","Trust","Bronze",True,"Terminer Breakfast Run.","Chapitre 2.",("Breakfast Run",2),True),
 ("tr-break-bank","Break the Bank","Bronze",True,"Terminer The Cartel Heist.","Fin du chapitre 3.",("The Cartel Heist",3),True),
 ("tr-family","Family Matters","Bronze",True,"Terminer Child's Play.","Chapitre 4.",("Child's Play",4),True),
 ("tr-dwnfall","DWNFALL","Bronze",True,"Terminer Headliners.","Chapitre 4.",("Headliners",4),True),
 ("tr-hijacked","Hi-Jacked","Bronze",True,"Terminer VCIA Takedown.","Chapitre 4.",("VCIA Takedown",4),True),
 ("tr-snowstorm","Snow Storm","Bronze",True,"Terminer Operation Savage Glory.","Chapitre 5.",("Operation Savage Glory",5),True),
 ("tr-master-none","Master of None","Bronze",False,"Essayer chaque type d'activité une fois.","Neuf types d'activités.",None,False),
 ("tr-top-fun","Top Fun","Bronze",False,"Gagner une course de drones Top Fun à chaque lieu.","14 lieux.",None,False),
 ("tr-cash-kudos","Earn Cash, Not Kudos","Bronze",False,"Gagner 20 courses différentes.","Regagner la même course ne compte pas.",None,False),
 ("tr-tackle","Baited My Tackle","Bronze",False,"Battre Cal à un défi de pêche.","Les quêtes de Cal s'ouvrent après Feng Shui.",None,False),
 ("tr-stick-fiddler","Stick Fiddler","Bronze",False,"Terminer un jeu d'arcade.","Les jeux de la télé à la maison comptent.",None,False),
 ("tr-rehab","Road to Rehabilitation","Bronze",True,"Terminer la dernière mission d'Andy.","Chaîne réservée à Lucia, à partir du chapitre 3.",None,False),
 ("tr-boat-accident","This Was No Boat Accident","Bronze",True,"Terminer la dernière mission de Kenton.","Chasse aux trésors d'épaves ; faisable après l'histoire.",None,False),
 ("tr-lone-rider","The Lone Rider","Bronze",True,"Terminer la dernière mission de Billy.","Commence après Coffee Break.",None,False),
 ("tr-supply","Supply & Demand","Bronze",True,"Terminer la dernière mission de Randy.","Livrer les voitures de sa liste (chapitre 3).",None,False),
 ("tr-spin","Spin On This!","Bronze",True,"Terminer la dernière mission de Tyrone.","Jason uniquement, chapitre 3.",None,False),
 ("tr-pma","Positive Mental Attitude","Bronze",False,"Méditer à chaque spot de Leonida.","Peut-être manquable : méditation du balcon au chapitre 1 (voir manquables).",None,False),
 ("tr-fair-game","Fair Game","Bronze",True,"Chasser un animal unique pour Bret.","Après Coffee Break ; l'animal déclencheur est discuté.",None,False),
 ("tr-one-last","One Last Thing","Bronze",False,"Terminer 50 défis.","Beaucoup se valident en jouant.",None,False),
 ("tr-hot-together","Hot Together","Bronze",False,"Perdre un niveau de recherche 4 étoiles avec ton partenaire.","Les deux personnages, après Coffee Break.",None,False),
 ("tr-retail","Retail Therapy","Bronze",False,"Braquer 3 boutiques d'affilée avec ton partenaire sans perdre la recherche.","Garder le niveau de recherche entre les boutiques.",None,False),
 ("tr-whip","Whip It Good","Bronze",False,"Découvrir 100 véhicules.","Scanner avec WAiNK suffit.",None,False),
 ("tr-gunslinger","Gunslinger","Bronze",False,"Éliminer 5 ennemis en une utilisation de Combat Focus.","Remplir la jauge avant.",None,False),
 ("tr-catch-me","Catch Me If You Can","Bronze",True,"Faire un « départ non programmé » de VCIA.","Voler un jet à une porte d'embarquement ; sauvegarder avant.",None,False),
 ("tr-tank","Challenging Tank","Bronze",True,"Voler un tank à Mile Zero Air Station.","Sauvegarder avant ; l'emplacement de la base est discuté.",None,False),
 ("tr-sneakthief","Sneakthief","Bronze",False,"Braquer une bijouterie sans être repéré.","Avec les boulots de Yasmani (chapitre 3).",None,False),
 ("tr-blitz","A Classic Blitz Play","Bronze",False,"Braquer un fourgon blindé et s'enfuir.","Une source dit qu'une chambre forte compte aussi.",None,False),
 ("tr-goodtime","The Goodtime State","Bronze",False,"Explorer tout Leonida.","L'avion est le plus rapide pour lever le brouillard.",None,False),
 ("tr-pest","Pest Control","Bronze",False,"Braquer une opération illégale de chaque gang.","Neuf gangs ; Kolt & Associates est à Port Gellhorn.",None,False),
 ("tr-in-the-beginning","In The Beginning…","Bronze",True,"Boire un cocktail avec vue à Ocean Beach.","Route rapportée : bar sur le toit de l'hôtel Ocean View.",None,False),
 ("tr-capital","Capital Offense","Bronze",True,"Sortir d'une concession par sa vitrine.","Cloner la clé de la Banshee bleue chez Sunrise Premium Autos (chapitre 3).",None,False),
 ("tr-lets-go-bowling","Let's Go Bowling","Bronze",True,"Braquer le Kingpin Bowling et prendre les trois valeurs.","Tombe une fois la police semée. Faisable dès maintenant.",None,False),
 ("tr-personal-best","Personal Best","Bronze",True,"Force au maximum pour Jason et Lucia.","S'entraîner ensemble en salle.",None,False),
 ("tr-actions","Actions Speak Louder","Bronze",True,"500 actions qui modifient le profil criminel.","Activer les notifications du profil criminel.",None,False),
 ("tr-bad-luck","Bad Luck, I Guess","Bronze",True,"En Lucia, braquer l'agence de prêt de Little Cuba et fuir à pied.","Nécessite le Dye Pack Jammer (Credit Check).",None,False),
 ("tr-truth","The Truth Is Out There","Bronze",True,"Se faire enlever lors de la rencontre OVNI du comté de Kelly.","La nuit, dès le chapitre 2. Faisable dès maintenant.",None,False),
 ("tr-ten-pin","Ten Pin","Bronze",True,"Renverser 10 piétons à coups de pied depuis une moto en une minute environ.","Méthode discutée.",None,False),
 ("tr-dime","Dime on the Dollar","Bronze",False,"Gagner 250 000 $ en blanchissant des billets marqués.","Total cumulé ; les braquages du 100 % comptent.",None,False),
 ("tr-treat","Treat Yo Self","Bronze",False,"Dépenser 100 000 $ dans les magasins.","Armes, modifications et tatouages vident vite le budget.",None,False),
 ("tr-little-boxes","Little Boxes","Bronze",False,"Acheter les 8 garages à vendre.","Les 4 garages de l'histoire ne comptent pas.",None,False),
 ("tr-on-the-spot","On the Spot","Bronze",False,"Enregistrer 10 véhicules dans l'appli Scooter Bros.","S'ouvre avec Moses au chapitre 2.",None,False),
]
assert len(TROPHIES) == 55, len(TROPHIES)
NOW_TR = {"tr-lets-go-bowling":9,"tr-truth":9,"tr-on-the-spot":6,"tr-fair-game":5,"tr-lone-rider":4,"tr-hot-together":5,"tr-retail":4,"tr-pest":4}
for eid, name, grade, hidden, how, tip, story, isStory in TROPHIES:
    chap, ms = (story[1], story[0]) if story else (None, None)
    E(eid, TR, tsub(grade, hidden, isStory), None, name, desc=f"Trophée {grade.lower()}{' caché' if hidden else ''}. {how}", status="confirmee",
      sources=["gta6bugs-trophy","timesaver-trophy","outputlag-trophy","pcgamer-trophy"], chapter=chap, mission=None,
      completion=how, tips=[tip] if tip else [], spoiler=2 if isStory else (1 if hidden else 0), priority=NOW_TR.get(eid,0), kind="trophy",
      missable=(eid=="tr-pma"), missableCond=("Peut-être manquable via la méditation du chapitre 1 ; des joueurs l'ont obtenu sans elle." if eid=="tr-pma" else None),
      keywords=[grade.lower(), "trophee"] + (["cache"] if hidden else []))
    if story:
        ENTRIES[-1]["storyMission"] = mid(story[0])

# ===== Manquables
MQ="manquables"
E("mq-fin-ch2",MQ,"Avant la fin du chapitre 2","Point de non-retour : fin du chapitre 2","Checking Out — point of no return",
  desc="La dernière mission du chapitre 2 fait quitter Port Gellhorn pour de bon : le Starlet Motel cesse d'être ta planque. Prépare tout avant de la lancer.",
  status="confirmee", sources=["vicedex-miss","outputlag-miss","gta6pocket-miss","finalboss-ch2"], region=PG, chapter=2, missable=True, missableCond="Au lancement de la dernière mission du chapitre 2.", spoiler=1, priority=10,
  steps=[{"text":"Avoir 15 000 $ ou plus (obligatoire)."},{"text":"Finir l'enquête des personnes disparues (risque de blocage plus tard)."},{"text":"Ultimate Edition : faire la tâche Mud Club de Wyman (Dominator Buggy)."},{"text":"Récupérer les véhicules en fourrière à Port Gellhorn."},{"text":"Battre l'adversaire au billard du Delights (il disparaît ensuite)."},{"text":"Fouiller le motel pour les cartes à collectionner."},{"text":"Faire une sauvegarde manuelle dédiée."}],
  related=["ar-15000","ms-missing-persons","mq-mud-club-ue","ms-impound","mq-pool-delights","col-carte-vicki","col-carte-victor"], kind="missable")
E("mq-pool-delights",MQ,"Avant la fin du chapitre 2","Adversaire au billard du Delights","Delights pool opponent", desc="L'adversaire de billard du Delights Cabaret disparaît à la fin du chapitre 2. Le 100 % ne demande que 5 adversaires sur 7, mais autant le battre maintenant.", status="probable", sources=["vicedex-miss"], region=PG, place="Delights Cabaret", chapter=2, missable=True, missableCond="Disparaît après Checking Out.", spoiler=1, priority=7, related=["cp-pool"], kind="missable")
E("mq-mud-club-ue",MQ,"Avant la fin du chapitre 2","Tâche Mud Club de Wyman (Ultimate Edition)","Wyman's Mud Club task", desc="Visiter le Mud Club avec Wyman, puis faire la tâche d'exploration vers Paradise Garage pour obtenir le Dominator Buggy '67. Un SMS « Classic Car Collection » suit.", status="a_verifier", sources=["outputlag-miss"], region="Kelly County", chapter=2, missable=True, missableCond="Peut se fermer à la fin du chapitre 2 (rapports de joueurs, non confirmé).", spoiler=1, priority=7, keywords=["ultimate"], related=["ve-dominator-buggy"], kind="missable")
E("mq-ch1-recap",MQ,"Chapitre 1 (passé)","Manquables du chapitre 1 (récapitulatif)","Chapter 1 missables", desc="Perdus à la fin du chapitre 1 : maison de Jason et ses magazines, méditation du balcon, Get Shirley's Rum et Steal the Scooter, argent non placé, Ganado, bonus Ultimate Edition (Enduro, Kayak, Retro Build), H&L .38 de Donnie, lunettes et collier de Lucia. Rien de tout ça n'est requis pour le 100 %, d'après PowerPyx et Vandal.",
  status="confirmee", sources=["allgta-miss","outputlag-miss","gtaside-miss","gta6pocket-miss","powerup-miss"], region="Leonida Keys", chapter=1, missable=True, missableCond="Fin du chapitre 1 — déjà passé pour toi.", spoiler=0,
  divergence="Positive Mental Attitude : PowerPyx le donne potentiellement manquable via la méditation ; GTA6 Pocket rapporte des joueurs qui l'ont obtenu sans elle.", related=["tr-pma"], kind="missable")
E("mq-yago",MQ,"Chapitres suivants","Course chronométrée du chapitre 3","Race Against Yago", desc="Mission à sablier : elle expire. La faire le jour où elle apparaît.", status="probable", sources=["outputlag-miss"], chapter=3, missable=True, missableCond="Expire (icône sablier).", spoiler=1, kind="missable")
E("mq-felipe",MQ,"Chapitres suivants","Tuyau d'Andrea (chapitre 4)","Bad Driver! (Find Felipe)", desc="Suivre le tuyau d'Andrea à Milport dès son arrivée.", status="a_verifier", sources=["outputlag-miss"], chapter=4, missable=True, missableCond="Peut se fermer au début d'une mission ultérieure du chapitre 4.", spoiler=2, kind="missable")
E("mq-shayna",MQ,"Chapitres suivants","Appel de Lucia (chapitre 4)","This is a Free Call From…", desc="Répondre et y aller dès l'appel de Lucia.", status="a_verifier", sources=["outputlag-miss"], chapter=4, missable=True, missableCond="Probablement chronométrée.", spoiler=2, kind="missable")

apply_patches()
apply_french_names()

GUIDE = {
 "schemaVersion": 1,
 "contentVersion": CONTENT_VERSION,
 "generatedAt": VERIF,
 "gameVersion": GAME_VERSION,
 "game": {"title": "Grand Theft Auto VI", "releaseDate": "2026-11-19", "releaseSource": "techradar-date"},
 "categories": CATEGORIES, "subcategories": SUBCATS, "chapters": CHAPTERS, "missions": MISSIONS,
 "sources": [{"id": k, "title": v[0], "url": v[1], "type": v[2], "reliability": v[3], "verifiedAt": VERIF} for k, v in SOURCES.items()],
 "entries": ENTRIES,
 "contentUpdates": [
   {"id": "u-2026-11-28", "date": VERIF, "version": CONTENT_VERSION, "type": "ajout",
    "title": "Première base de connaissances", "summary": f"{len(ENTRIES)} fiches sourcées : chapitre 2 complet, 55 trophées, checklist 100 %, manquables, secrets, véhicules rares, armes uniques."}],
}

# validation
ids = [e["id"] for e in ENTRIES]
assert len(ids) == len(set(ids)), "doublons"
for e in ENTRIES:
    for r in e["relatedEntries"]:
        assert r in ids, (e["id"], r)
out = Path(__file__).resolve().parent.parent / "data" / "guide.json"
out.write_text(json.dumps(GUIDE, ensure_ascii=False, indent=1))
print(f"{len(ENTRIES)} fiches, {len(SOURCES)} sources, {len(MISSIONS)} missions -> {out}")
