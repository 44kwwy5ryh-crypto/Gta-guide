# Contenu v1.2 — exécuté dans l'espace de noms de build_guide.py (E, R, src, SOURCES, mid…).
# Tout est paraphrasé en français depuis les sources citées. Rien n'est inventé : champ inconnu = None.

SOURCES.update({
 "keengamer-walk": ("KeenGamer — walkthrough de tous les chapitres", "https://www.keengamer.com/articles/guides/gta-6-walkthrough-all-chapters-and-story-missions-in-order/", "guide", "moyenne"),
 "powerpyx-walk": ("PowerPyx — walkthrough complet", "https://www.powerpyx.com/gta-6-full-walkthrough-all-missions/", "guide", "haute"),
 "mythras-ch3": ("GamerTagMythras — chapitre 3 et braquage", "https://gamertagmythras.com/blog/gta-6/gta-6-chapter-3-walkthrough", "guide", "moyenne"),
 "insider-ch3": ("Insider Gaming — missions du chapitre 3", "https://insider-gaming.com/gta-6-chapter-3-mission-list-in-order/", "presse", "moyenne"),
 "game8-ch3": ("Game8 — chapitre 3", "https://game8.co/games/GTA-6/archives/639173", "guide", "moyenne"),
 "egw-ch3": ("EGamersWorld — chapitre 3", "https://egamersworld.com/blog/gta-6-chapter-3-complete-guide-to-miss-nothing-bfwcwXK1b-", "guide", "faible"),
 "detonated-weap": ("Detonated — variantes d'armes uniques", "https://detonated.com/gta-6-weapon-variant-locations", "guide", "moyenne"),
 "6cheats-weap": ("6Cheats — armes légendaires", "https://www.6cheats.com/en/guides/gta-6-unique-legendary-weapons-locations", "guide", "faible"),
 "space4games-weap": ("Space4Games — armes uniques", "https://space4games.com/en/games-en/gta-6-unique-weapons-locations-stats/", "guide", "faible"),
 "metaforge-weap": ("MetaForge — armes uniques", "https://metaforge.app/gta-6/gta-6-unique-weapons-locations", "carte communautaire", "moyenne"),
 "screenrant-weap": ("Screen Rant — armes uniques", "https://screenrant.com/gta-6-unique-weapons-locations/", "presse", "haute"),
 "gamehaus-weap": ("The Game Haus — armes uniques", "https://thegamehaus.com/gta-6/all-gta-6-unique-weapons-locations-how-to-find-them/2026/11/23/", "presse", "moyenne"),
 "meowdb-weap": ("MeowDB — armes uniques", "https://meowdb.com/gta6/unique-weapons", "base de données", "moyenne"),
 "gtascoop-egg": ("GTAScoop — easter eggs et secrets", "https://gtascoop.com/guides/gta-6-easter-eggs-and-secrets/", "guide", "moyenne"),
 "gtaside-egg": ("GTASide — easter eggs", "https://gtaside.com/tips/gta6/easter-eggs/", "guide", "moyenne"),
 "clutchbase-egg": ("ClutchBase — secrets", "https://clutchbase.app/gta6/guides/gta-6-secrets-easter-eggs", "guide", "faible"),
 "egwnews-egg": ("EGW News — easter eggs", "https://egw.news/gaming/news/38689/how-to-find-every-easter-egg-and-secret-in-gta-6-yd5GkFzZU", "presse", "moyenne"),
 "ombrix-egg": ("Ombrix — secrets", "https://ombrix.org/guide/secrets.html", "guide", "faible"),
 "gta6wiki-egg": ("GTA6Wiki.eu — 72 easter eggs", "https://gta6wiki.eu/easter-eggs/", "guide", "faible"),
 "gtabase-egg": ("GTABase — carte des 121 easter eggs", "https://www.gtabase.com/gta-6/map/?feature=easter-eggs", "carte communautaire", "haute"),
 "powerpyx-sf": ("PowerPyx — Strangers & Freaks", "https://www.powerpyx.com/gta-6-all-strangers-freaks-side-missions/", "guide", "haute"),
 "lootmapped-side": ("LootMapped — missions secondaires", "https://lootmapped.com/gta-6/walkthrough/side-missions/", "guide", "moyenne"),
 "alcast-sf": ("AlcastHQ — Strangers & Freaks", "https://alcasthq.com/gta-6-strangers-and-freaks/", "guide", "moyenne"),
 "outputlag-side": ("Outputlag — missions secondaires", "https://outputlag.com/guides/gta-6-side-missions-strangers-freaks/", "guide", "moyenne"),
 "retrobroker-sf": ("RetroBroker — Strangers & Freaks", "https://retrobroker.com/en-US/us/blog/gta-6-strangers-and-freaks-walkthrough", "guide", "moyenne"),
 "gta6vibe-sf": ("GTA6Vibe — Strangers & Freaks", "https://gta6vibe.app/guides/gta-6-strangers-and-freaks/", "guide", "faible"),
})

PROG_DONE = "L'arme apparaît dans Progression > Variants (menu du jeu)."

# ---------------------------------------------------------------- missions principales (ch. 1, 3, 4, 5)
def story(chap_label, titleEn, objective, steps=None, character=None, rewards=None, tips=None, warnings=None, srcs=("keengamer-walk",), status="probable", completion=None, missable=False, mcond=None):
    m = next(x for x in MISSIONS if x["titleEn"] == titleEn)
    ch = int(m["chapterId"][2:])
    prev = [x for x in MISSIONS if x["chapterId"] == m["chapterId"] and x["order"] == m["order"] - 1]
    E(f"mp-{m['id']}", "missions-principales", chap_label, None, titleEn, desc=objective, status=status, sources=list(srcs),
      chapter=ch, character=character, spoiler=2, steps=[{"text": t} for t in (steps or [objective])], rewards=rewards or [],
      tips=tips, warnings=warnings, kind="story", missable=missable, missableCond=mcond,
      completion=completion or "La mission se termine (écran de fin de mission) et la suivante se débloque.")
    ENTRIES[-1]["storyMission"] = m["id"]
    ENTRIES[-1]["requiredMissions"] = [prev[0]["id"]] if prev else []

C1 = "Chapitre 1 — Just Like Paradise"
for t, o, c in [
 ("Prologue", "Lucia suit la gardienne jusqu'à la séance de conseil, puis joue le flashback du braquage.", "Lucia"),
 ("Gone Fishing", "Récupérer les colis dans l'avion de Donnie, le sauver des Kingfishers, puis revoler jusqu'à la marina de Brian.", None),
 ("Gear Up", "Acheter une arme longue.", None), ("Just a Scratch", "Faire réparer le Ganado de Jason.", "Jason"),
 ("Lab Fees", "Récupérer le loyer chez le locataire de Brian.", None), ("Unwanted Attention", "Retrouver Cal et partir vers Hamlet.", None),
 ("Pipework", "Boulot de plomberie et récupération de loyer pour Mandy.", None), ("Hey Arnold!", "Retrouver Brian et Cal, puis traquer le courtier.", None),
 ("Island Dreams", "Première plongée pour Kenton (débloque la chasse aux trésors).", None), ("Feng Shui", "Aider Cal à déménager des meubles.", None),
 ("Coming Home", "Retrouver Lucia à sa sortie de prison.", None), ("Buck Me", "Mettre en place les comptes bancaires (BuckMe).", None),
 ("Clean Up After Donnie", "Récupérer le colis au point de dépôt de Donnie.", None),
 ("Down to Earth", "Vol de contrebande avec Lucia : larguer les colis sur les balises en mer.", "Lucia"),
 ("Clear Skies", "Accompagner Donnie sur un boulot impliquant un groupe de bikers.", None),
 ("Day Release", "Retrouver Mattia et Kat et les suivre pendant leur soirée.", None),
 ("Swamped", "Réunion avec Brian et Lorrie au sujet des Kingfishers.", None),
 ("Don Gone", "Enquêter sur la disparition de Donnie dans sa caravane.", None),
 ("Recalibration", "Retrouver Cal ; événements menant au boulot de Mattia.", None),
 ("Tourist Trap", "Récupérer le sac au casier du Visitor Center, survivre à la confrontation avec les agents, fuir en bateau.", None),
 ("Home Sweet Home", "En Lucia, gérer les conséquences.", "Lucia"),
 ("Discharge Time", "Retrouver Jason ; transition vers le chapitre 2.", "Jason")]:
    story(C1, t, o, character=c, warnings=["Avant cette mission : sauvegarde manuelle et au moins 5 000 $ placés dans Family Savings, sinon l'argent liquide est perdu."] if t == "Tourist Trap" else None,
          tips=["Le lendemain, parle à Lucia pour accepter la méditation du balcon (uniquement au chapitre 1)."] if t == "Down to Earth" else None)

C3 = "Chapitre 3 — TADM, bienvenue à Vice City"
CH3 = [
 ("Welcome to Vice City", "Jason", "Rencontrer Dre'Quan et Boobie au Jack of Hearts, puis emménager.", ["Rejoindre le Jack of Hearts et parler à Dre'Quan et Boobie.", "S'installer à l'appartement 201 de Bayside."], [R("lieu","Appartement Bayside 201 (planque)"), R("trophee","T**s Ass Drug Money")]),
 ("Dealer's Choice", "Jason", "Vendre la marchandise avec Dre'Quan, puis le conduire à Southside.", ["Rejoindre Dre'Quan et faire les ventes.", "Au choix : « Pure » (vente facile) ou « Cut » (les acheteurs deviennent agressifs).", "Conduire Dre'Quan à Southside."], [R("argent","≈ 1 500 $ (Game8)")]),
 ("Meet the Heders", "Jason puis Lucia", "Dîner avec Brian et Lori, puis voler une voiture dans un conteneur SCOOP jaune.", ["Se changer à l'appartement, rejoindre Brian et Lori sur le toit de l'Effluvia.", "Passer sur Lucia (L2 + Carré) et voler la voiture dans le conteneur jaune."], [R("equipement","Cut-off Tool (disqueuse)")]),
 ("Dubious Provenance", "Jason et Lucia", "Faire estimer la statue chez Halifax à Capri, puis le retrouver.", ["Apporter la statue à l'antiquaire Benedict Halifax à Capri.", "Le pister ensuite."], [R("vehicule","'32 Hustler"), R("objet","Une planque d'argent")]),
 ("Mami Knows Best", "Lucia", "Aider Mia à vider et vendre une maison (Peacock Bay / Hamlet selon les sources).", ["Rejoindre Mia.", "Nettoyer la maison ; abattre l'alligator dans la piscine.", "Dégrader les biens du gang M7."], []),
 ("South Leonida Real Estate", "Lucia", "Suite avec Mia : filature, visites, fusillade finale.", ["Filature à travers la ville.", "Visites de propriétés.", "Gagner la fusillade finale."], [R("argent","2 000 $ versés quelques jours (en jeu) plus tard")]),
 ("Tyrone", "Jason", "Rencontrer Tyrone à La Perle, qui envoie chercher Charles.", ["Retrouver Tyrone à La Perle."], []),
 ("Here, Kitty Kitty", "Jason", "Retrouver Charles (pot-de-vin de 20 $ ou reçu), puis le poursuivre dans un camp de La Perle.", ["Obtenir l'info : payer 20 $ ou trouver le reçu.", "Poursuivre Charles dans le camp de La Perle."], [R("autre","Tyrone devient receleur ; ses missions s'ouvrent")]),
 ("Car Service", "Lucia", "Voler une Schafter V12 dans une casse gardée et la livrer à Raul.", ["Entrer dans la casse gardée (monter sur la camionnette pour prendre de la hauteur).", "Voler la Schafter V12 et la livrer."], [R("argent","3 000 $"), R("autre","Randy devient acheteur")]),
 ("Top Billing", "Jason et Lucia", "Soirée avec les Real Dimez, puis suivre Roxy jusqu'à une fête.", ["Soirée avec les Real Dimez.", "Suivre Roxy (la perdre fait partie du scénario).", "Couper le courant au boîtier électrique."], []),
 ("Boobie Time", "Jason", "Conduire Boobie, récupérer son sac volé par des voleurs en jet-ski, le déposer au smoke shop.", ["Faire la tournée de Boobie.", "Rattraper les voleurs en jet-ski et récupérer le sac.", "Le conduire au smoke shop."], [R("autre","Yasmani devient receleur (paie mieux les bijoux)")]),
 ("First Impressions", "Jason et Lucia", "Ouvrir un garage sur Waxman Island, récupérer Raul, survivre à une poursuite.", ["Ouvrir le garage de Waxman Island avec le code 2404.", "Récupérer Raul.", "Semer la police (viser pneus et jambes pour un profil criminel plus clément)."], [R("argent","3 000 $")]),
 ("Caught Slipping", "Jason et Lucia", "Poursuivre deux cambrioleurs près de l'appartement, puis aller à Big House Storage.", ["Tirer dans les jambes des voleurs tôt.", "Aller à Big House Storage."], []),
 ("Crosstown Traffic", "Jason et Lucia", "Suivre un bateau et un métro, confronter un frère Guardia, détourner le bateau.", ["Jason : retrouver le technicien de Raul aux docks de La Perle.", "Lucia : rater le train, filer à la station suivante avant lui et monter.", "Détourner le bateau ; fouiller les compartiments (fusils d'assaut, gilets)."], [R("argent","3 000 $")]),
 ("Credit Check", "Jason et Lucia", "Braquer trois agences Fleeca avec l'équipe de Raul.", ["Braquer les trois agences avec l'équipe."], [R("equipement","Dye Pack Jammer (requis pour les billets marqués)"), R("argent","6 000 à 9 000 $ selon les sources")]),
 ("Steal the Zorrusso for Randy", "Au choix", "Installer le Key Cloner, cloner la clé de la Zorrusso, semer son traceur, la livrer à Randy.", ["Installer le Key Cloner.", "Cloner la clé de la Zorrusso.", "Semer le traceur et livrer à Randy."], [R("equipement","Key Cloner"), R("mission","Randy's Wish List")]),
 ("Sinfrontera National Bank", "Au choix", "Repérer la banque cible.", ["Faire le repérage de la banque."], [R("mission","Début de la préparation du braquage")]),
 ("Security Expert", "Au choix", "Trouver Nicole.", ["Retrouver Nicole."], []),
 ("Ride or Die", "Jason", "Aider Dre'Quan à récupérer la voiture de DWNPLY au magasin Eris et au salon VIP.", ["Au videur, choisir « Show Shoes ».", "Les baskets sont gratuites si on bouscule le revendeur."], []),
 ("Company Property", "Jason puis Lucia", "Charger des caisses d'armes avec Pilot Pete, sortir des hangars, protéger la cargaison.", ["Charger les caisses.", "Sortir des hangars en combattant.", "Protéger TOUTE la cargaison : elle sert pendant le braquage."], []),
 ("The Missing Link", "Lucia puis Jason", "Rencontrer Andrea, contacter Monty, passer la séance photo, interroger Monty.", ["Rencontrer Andrea et contacter Monty.", "Prendre le pistolet de Monty dans la salle photo.", "Interroger Monty sans le descendre jusqu'au bout ; obtenir toutes les réponses (utile pour un braquage parfait)."], [R("arme","Monty's 1922")]),
 ("Safe Word", "Jason puis Lucia", "Voler un coffre sur un tournage à Peacock Estates et apprendre à le percer avec Nicole.", ["Voler le coffre sur le plateau.", "S'entraîner à percer le coffre (essais illimités)."], [R("argent","Argent"), R("arme","Gil's Kalinga .50")]),
 ("Cooties", None, "Aider au tournage d'un clip pour les artistes de Dre'Quan.", None, [R("arme","Bae-Luxe's Bat (selon KeenGamer)")]),
 ("Bricked Up", "Jason et Lucia", "Raid sur Venture Apartments pour Boobie, puis le retrouver au Jack of Hearts.", ["Se garer hors de la zone rouge avant.", "Ressortir avec le sac rouge de Boobie."], [R("argent","3 500 $ si le sac rouge est récupéré")]),
 ("Hidden Charges", "Jason et Lucia", "Poser des charges sur les antennes relais est, sud et ouest.", ["Poser les trois charges (chacune ajoute du temps pendant le braquage)."], []),
 ("The Cartel Heist", "Jason et Lucia", "Le braquage de la Sinfrontera National Bank, fin du chapitre 3.", ["Faire exploser les charges des antennes : le chrono démarre.", "Hall : assommer un garde au signal de Karim, regrouper les clients au centre.", "Lucia : tenir le garde de la salle de sécurité, ne l'assommer qu'une fois l'alarme coupée.", "Jason : nettoyer les gardes de l'ascenseur, monter au toit pour le terminal de secours.", "Coffre : méthode d'entraînement, mais les deux indicateurs bougent ; suivre le câble et marteler pendant que Nicole perce.", "Ensacher d'abord les piles du centre (les plus chères)."], [R("argent","120 000 $ ou plus"), R("trophee","Break the Bank")]),
]
for t, c, o, st, rw in CH3:
    story(C3, t, o, steps=st, character=c, rewards=rw, srcs=("mythras-ch3", "keengamer-walk", "insider-ch3", "game8-ch3"), status="confirmee",
          warnings=["Sauvegarde avant : pas de rejouabilité. Gardez toute la cargaison de Company Property et posez les 3 charges."] if t == "The Cartel Heist" else None,
          completion=("Limite d'un peu moins de 11 minutes avec les 3 charges (12 selon Game8). 10 millions ensachés à temps = fuite discrète." if t == "The Cartel Heist" else None))

C4 = "Chapitre 4 — Vice City, baby"
for t, o, c in [("Ocean Beach","Début du chapitre et installation à Vice City.",None),("Another Life","Événements personnels de Lucia.","Lucia"),("Company Cars","Rencontrer le concierge et obtenir des véhicules pour les prochains boulots.",None),("Lawyer Up","Rencontrer Abe Gonzalez et remplir les objectifs juridiques.",None),("Party Hard","Assurer la sécurité d'une fête de célébrité.",None),("Heavy Lifting","Mission de livraison.","Jason et Lucia"),("Photo/Shoot","Séance photo promotionnelle avec Dre'Quan.",None),("Making Gainz","Mission fitness liée au plan de Raul.","Lucia"),("Watch It","Mission du propriétaire de boîte de nuit avec Dre'Quan.",None),("Cash Injections","Suite avec Nate et les contacts du braquage.","Lucia"),("Amateur Hour","Confronter le réalisateur avec Cisco.","Lucia"),("Dirty Work","Boulot de Raina et préparation de l'aéroport.",None),("Too Much Baggage","Repérer l'aéroport en bagagiste.","Jason"),("Adventures in Babysitting","Protéger Andrés à la boîte de nuit.",None),("Fresh Evidence","Aider Dre'Quan à voler des preuves de chantage.",None),("Power Play","Recueillir des infos et préparer la suite du VCIA Takedown.",None),("Child's Play","Sauver Rafa de ses ravisseurs.",None),("Headliners","Soirée de lancement et concert des Real Dimez au VYB.",None),("Close Surveillance","Observer des cibles avec le drone espion.","Jason"),("Delivery Method","Mission d'infiltration de Jason.","Jason"),("Team Building","Mission avec l'équipe de Kordell.","Lucia"),("Fully Catered","Voler le véhicule de traiteur pour l'opération à l'aéroport.",None),("VCIA Takedown","Le braquage de l'aéroport.",None),("Sunset","Gérer les suites du braquage avec Jason et Lucia.","Jason et Lucia"),("Starting From Zero","Derniers événements du chapitre 4.",None)]:
    story(C4, t, o, character=c, rewards=[R("arme","Francisco's LMG 6 (à récupérer pendant la mission)")] if t == "VCIA Takedown" else None)

C5 = "Chapitre 5 — Top of the World, Ma"
for t, o, c in [("Bird in the Hand","Voler le véhicule nécessaire à l'opération suivante.","Jason et Lucia"),("Taking Liberties","Suivre le couple pendant la préparation du plan.","Jason et Lucia"),("VC Baby","Répondre à un appel à l'aide et remplir ses objectifs.",None),("Doggie Bag","Suivre les marqueurs et trouver la contrebande.",None),("Operation Savage Glory","Récupérer la cargaison.",None),("Protective Custody","Dernière série de missions avant la fin.","Jason et Lucia"),("The End of the Road","Dernière mission de l'histoire.",None)]:
    story(C5, t, o, character=c, tips=["Garde une sauvegarde manuelle séparée avant la fin."] if t == "The End of the Road" else None)

# ---------------------------------------------------------------- armes uniques
# (suffixe, nom, type, prix, comment l'obtenir, région, chapitre, priorité, sources en plus, statut, mission, perso)
W = [
 ("assassin-nipper","Assassin Nipper .38","Pistolet compact silencieux",None,"Résoudre l'énigme du bateau espion, puis fouiller la trappe au sol de l'épave, au sud-est des Permit Keys.","Permit Keys",None,3,["6cheats-weap"],None),
 ("low-point-nipper","Low Point Nipper .38","Pistolet compact",None,"Toit de l'agence de prêt sur salaire de Little Cuba, près des climatiseurs. En Lucia (l'arme de son prologue). Dès le chapitre 3.","Vice City (Little Cuba)",3,2,["gtascoop-egg"],None),
 ("turnt-nipper","Turnt Nipper .38","Pistolet compact",None,"Siège d'un paramoteur écrasé suspendu dans un arbre, à la pointe nord de Bobcat Bight.","Leonida Keys",None,3,["detonated-weap","6cheats-weap"],None),
 ("zodiac-nipper","Zodiac Nipper .38","Pistolet compact",None,"Piller l'opération illégale « Ocean Beach Lab ».","Vice City (Ocean Beach)",None,2,["detonated-weap","6cheats-weap"],None),
 ("quarter-mile-es9","Quarter Mile ES9","Pistolet militaire",None,"Piller Chatfield Storage & Logistics, sur Waxman Island.","Waxman Island",None,2,["detonated-weap","6cheats-weap"],None),
 ("guardian-es18","The Guardian ES18","Pistolet en rafale",None,"Coffre du bureau du fond du Saber Shipping Yard, Little Cuba (code 8046).","Vice City (Little Cuba)",None,2,["detonated-weap","screenrant-weap"],None),
 ("ptt-youngins-k17","PTT Youngin$ K17","Pistolet",None,"Piller l'opération illégale du Kamar Devon Community Center, Southside.","Vice City (Southside)",None,1,["detonated-weap"],None),
 ("san4san-k17","San4San K17","Pistolet",None,"Piller Sound4Sound Studio, Stockyard.","Vice City (Stockyard)",None,1,[],None),
 ("stoner-k17","Stoner K17 MCD","Pistolet",None,"Table de nuit de la chambre 115 du Big Day Motel, au nord d'Ambrosia.","Ambrosia",None,2,[],None),
 ("patriarch-drx","The Patriarch DRX","Pistolet",None,"Sous l'eau, à côté d'une voiture immergée, au sud-ouest du Kalaga Reservoir.","Mount Kalaga",None,2,[],None),
 ("brainwasher-1922","Brainwasher 1922","Pistolet",None,"Terminer le « Brainwashing Program » dans le site noir de l'IAA (voir la fiche « Énigme du lavage de cerveau »).","North Mariana County",None,3,["gtascoop-egg"],None),
 ("deadringer-1922","Deadringer 1922","Pistolet",None,"Au sol d'un mobile home sur la rive sud de la rivière Moreau.","Moreau",None,2,[],None),
 ("money-bag-1922","Money Bag 1922","Pistolet",None,"Sur le canapé du même mobile home de la rivière Moreau.","Moreau",None,2,[],None),
 ("marthas-1922","Martha's 1922 (Bonnie & Clyde)","Pistolet",None,"Dans la cheminée de l'Outlaw's Cabin abandonnée, au nord de Moreau.","Moreau",None,3,["gtascoop-egg"],None),
 ("russos-1922","Russo's 1922","Pistolet",None,"Coffre du bunker du président Russo, sur Sharktooth Island (code du coffre 2975, voir la fiche du bunker).","Sharktooth Island",None,3,["meowdb-weap","gtascoop-egg"],None),
 ("black-eagle-kalinga","Black Eagle Import Kalinga .50","Pistolet lourd",None,"Coffre du bureau de l'entrepôt Black Eagle (à côté du magasin), Balsero. Le code est sur l'ordinateur du bureau.","Balsero",None,2,["metaforge-weap"],None),
 ("convict-kalinga","Convict Kalinga .50","Pistolet lourd",None,"Passage souterrain effondré sous une grange au nord de la prison d'État de Leonida.","Leonida (prison d'État)",None,2,[],None),
 ("cargo-hl38","Cargo H&L .38","Revolver",None,"Conteneur SCOOP jaune, port de Vice City.","Vice City (port)",None,1,[],None),
 ("lyles-hl38","Lyle's H&L .38 (Bonnie & Clyde)","Revolver",None,"Coffre d'une voiture dans une grange abandonnée de Bonanza.","Bonanza",None,3,["gtascoop-egg"],None),
 ("ride-free-hl38","Ride Free H&L .38","Revolver",None,"Piller la planque de bikers sur la rive sud du Lake Leonida.","Lake Leonida",None,1,[],None),
 ("couch-potato","Couch Potato Mustang .357","Revolver",None,"Canapé suspendu à un arbre devant un mobile home de Tanglewood Lane, Port Gellhorn : tirer dans les cordes, puis s'asseoir sur le canapé.","Port Gellhorn",2,9,["metaforge-weap"],None),
 ("kingfishers-akulus","Kingfishers Akulus","Revolver lourd",None,"Opération illégale du Sunrise RV Park, au nord de Cottonmouth Lake, dans la caravane.","Pelican Valley",None,4,["space4games-weap"],None),
 ("swamp-bait-akulus","Swamp Bait Akulus","Revolver lourd",None,"Cabane de chasseur endommagée au bord de l'eau, dans le marais au sud-ouest de Hamlet : au milieu du bazar, à quelques pas du corps.","Pelican Valley",None,5,["screenrant-weap","6cheats-weap"],None),
 ("chromium-w10","Chromium W-10","Pistolet-mitrailleur",None,"Piller la Trap House de La Perle.","Vice City (La Perle)",None,1,[],None),
 ("little-friend-w10","Little Friend W-10 (Scarface)","Pistolet-mitrailleur",None,"Sunlite Motel, Shore Drive, Ocean Beach : marcher sur la coursive de l'étage pour déclencher une fusillade, puis entrer dans l'appartement 3C taché de sang.","Vice City (Ocean Beach)",None,4,["gtascoop-egg"],None),
 ("marabunta-type9","Marabunta Grande Type 9","Pistolet-mitrailleur",None,"Piller la culture de cannabis au nord-est du Lake Tallaloko.","Lake Tallaloko",None,1,[],None),
 ("conspiracist-type9","Conspiracist Type 9","Pistolet-mitrailleur",None,"Armurerie souterraine sous un mobile home près du Griffin Shooting Range, Balsero.","Balsero",None,3,["gta6fg-weap"],None),
 ("chronic-vatra","Chronic Vatra","Pistolet-mitrailleur",None,"Piller la culture industrielle de cannabis, North Mariana County.","North Mariana County",None,1,[],None),
 ("double-cross-vatra","Double Cross Vatra","Pistolet-mitrailleur",None,"Au fond de la mer, à l'ouest de Bobcat Key.","Leonida Keys",None,2,[],None),
 ("kolt-vatra","Kolt & Associates Vatra","Pistolet-mitrailleur",None,"Piller l'opération illégale du June Warehouse, Port Gellhorn.","Port Gellhorn",2,8,[],None),
 ("furry-dw9","Furry DW-9","Pistolet-mitrailleur",None,"Lié à une rencontre aléatoire avec un « furry », Mirimar Drive, Crosstown.","Vice City (Crosstown)",None,1,[],None),
 ("crabshack-vf5","Crabshack VF5","Pistolet-mitrailleur militaire",None,"Avant-poste de recherche abandonné au sud-ouest de Pelican Valley (Gullet Marsh). Voir la fiche « Avant-poste de Pelican Valley » pour les codes.","Pelican Valley",None,6,["6cheats-weap","space4games-weap","gtascoop-egg","clutchbase-egg"],None),
 ("guardia-vf5","Guardia Brothers VF5","Pistolet-mitrailleur",None,"Piller la Saber Shipping Facility, Balsero.","Balsero",None,1,[],None),
 ("scrapper-vf5c","Scrapper VF5C","Pistolet-mitrailleur",None,"Étage supérieur du La Cascara Motel, Port Gellhorn, pendant le braquage de Kolt & Associates.","Port Gellhorn",2,9,["space4games-weap"],None),
 ("cpd-moreland","CPD Moreland 850","Fusil à pompe",None,"Rencontre secrète « By Invitation Only » à Capri : se faire arrêter sur la place centrale, laisser les policiers corrompus t'enfermer dans leur cage, s'échapper et prendre le fusil dans le coffre ouvert d'une voiture de police.","Capri",None,3,["gtascoop-egg"],None),
 ("san4san-gorse","San4San Gorse 425","Fusil à pompe court",None,"Piller Parlor Apartments, Rockridge.","Vice City (Rockridge)",None,1,[],None),
 ("smuggler-gorse","Smuggler Gorse 425","Fusil à pompe court",None,"Dans le sable à côté d'un bateau de contrebandier échoué, sur la petite île la plus au nord des Permit Keys.","Permit Keys",None,3,["6cheats-weap"],None),
 ("dirty-drifter","Dirty Drifter","Fusil à pompe",None,"Coffre d'une voiture bleue prise dans une coulée de boue au bord de la route côtière, Bonanza.","Bonanza",None,2,[],None),
 ("marabunta-hobo","Marabunta Grande Hobo","Fusil à pompe",None,"Entrepôt derrière Hamlet Pawn.","Hamlet",None,2,[],None),
 ("final-chapter-shortstraw","Final Chapter Shortstraw","Fusil à pompe",None,"Piller le Hog Stars Garage, Ambrosia.","Ambrosia",None,1,[],None),
 ("throttler-verro","Throttler Verro","Fusil à pompe",None,"Piller le labo de méthamphétamine Farm Fix, Belville.","Belville",None,1,[],None),
 ("hostile-super400","Hostile Super400","Fusil à pompe",None,"Piller la base radar de Mill Station, Grassrivers.","Grassrivers",None,1,[],None),
 ("final-chapter-kvga","Final Chapter KVGA-12","Fusil à pompe",None,"Piller Irons Building Supply, Ambrosia.","Ambrosia",None,1,[],None),
 ("hellspawn-comshot","Hellspawn Comshot 12","Fusil à pompe",None,"Vaincre Satan dans la rencontre « Circles of Hell » (voir la fiche) et prendre le fusil à côté du trône en bois.","Port Gellhorn / Kelly County",None,6,["gtascoop-egg"],None),
 ("unpacked-comshot","Unpacked Comshot 12","Fusil à pompe",None,"Derrière la porte de la salle de bain de l'étage d'une maison sur la côte nord-ouest de Key Lento.","Leonida Keys",None,2,[],None),
 ("clunker-556","Clunker 556","Fusil d'assaut",None,"Mallette d'arme à Brooks Boatworks, nord de Port Gellhorn.","Port Gellhorn",2,8,[],None),
 ("cockroach-556","Cockroach Xtreme 556","Fusil d'assaut",None,"Derrière une pile de papier toilette dans le garage du Sunrise Motel, Tequesta.","Vice City (Tequesta)",None,1,[],None),
 ("cold-war-556","Cold War 556","Fusil d'assaut",None,"Bunker souterrain de Big Pine, North Mariana County (récompense du bunker présidentiel).","North Mariana County",None,3,["gtascoop-egg"],None),
 ("grx-556","GRX 556","Fusil d'assaut",None,"Piller le Leonida Carrier Warehouse, Balsero.","Balsero",None,1,[],None),
 ("kolt-556","Kolt & Associates 556","Fusil d'assaut",None,"Mallette près d'un coffre dans la planque (stash house) de Kolt & Associates, nord de Port Gellhorn.","Port Gellhorn",2,8,[],None),
 ("kingpin-heathen","Kingpin Heathen","Fusil d'assaut",None,"Pièce aux deux coffres du Vespucci Mansion, Vespucci Island.","Vespucci Island",None,2,[],None),
 ("polilla-vfg1","La Polilla Negra VF-G1","Fusil d'assaut",None,"Piller la planque de La Polilla Negra à Watson Bay.","Watson Bay",None,2,[],None),
 ("drug-mule-kz59","Drug Mule KZ-59","Fusil d'assaut",None,"Sous un hors-bord coulé au large de la côte nord des Riquezas Keys.","Riquezas Keys",None,2,[],None),
 ("polilla-kz59","La Polilla Negra KZ-59","Fusil d'assaut",None,"Piller le Palmer Fishing Warehouse, Watson Bay.","Watson Bay",None,1,[],None),
 ("marabunta-kz59","Marabunta Grande KZ-59","Fusil d'assaut",None,"Piller la casse Nova Auto Junkyard, Hamlet.","Hamlet",None,1,[],None),
 ("san4san-kz59","San4San KZ-59","Fusil d'assaut",None,"Piller Janjak's Garage, La Perle.","Vice City (La Perle)",None,1,[],None),
 ("guardia-fra","Guardia Brothers FRA","Fusil d'assaut",None,"Piller Casa Guardia, Little Cuba.","Vice City (Little Cuba)",None,1,[],None),
 ("kingfishers-w22","Kingfishers W-22","Carabine",None,"Mallette sur le comptoir de la cuisine, dans la cabane principale de l'opération « Fishing Shacks », Wetman Bay (Pelican Valley).","Pelican Valley",None,3,["gamehaus-weap","6cheats-weap"],None),
 ("redneck-w22","Redneck W-22","Carabine",None,"Wagon de train jaune abandonné au bord de la rivière, Moreau.","Moreau",None,2,[],None),
 ("copperheads-w14","Copperheads W-14","Carabine",None,"Conteneur de matériel de sport, Millport.","Millport",None,1,[],None),
 ("black-eagle-m306","Black Eagle Import M306 TMR","Carabine",None,"Zone de stockage grillagée dans l'entrepôt Black Eagle, Balsero, en jouant Lucia.","Balsero",None,2,[],None),
 ("hunters-laird","Hunter's Laird 350","Fusil de précision",None,"Terminer la rencontre « accident de chasse » au bord de la route, Grassrivers, près de Hamlet.","Grassrivers",None,2,[],None),
 ("kingfishers-laird","Kingfishers Laird 350","Fusil de précision",None,"Piller le Manatee Motel, Gullet Marsh.","Pelican Valley",None,2,[],None),
 ("twins-laird","Twin's Laird 350","Fusil de précision",None,"Sous une plateforme de chasse dans les bois à l'est du Kalaga Reservoir.","Mount Kalaga",None,2,[],None),
 ("cruel-huntsman","Cruel Huntsman's SM-69","Fusil de précision de chasse",None,"Passerelle en bois devant la cabane de chasseur en ruine du marais de Pelican Valley (même cabane que le Swamp Bait Akulus).","Pelican Valley",None,5,["6cheats-weap"],None),
 ("fib-sm69","FIB SM-69","Fusil de précision",None,"Toit d'un gratte-ciel entre deux hôpitaux, Washington Beach, après la mission associée.","Vice City (Washington Beach)",None,1,[],None),
 ("iaa-sms01","IAA SMS-01","Fusil de précision",None,"Toit des Aichi Condominiums, Northside Avenue, Washington Beach, après la mission associée.","Vice City (Washington Beach)",None,1,[],None),
 ("internal-affairs","Internal Affairs FF-SR","Fusil de précision",None,"Héliport d'un gratte-ciel de Northside Avenue, Washington Beach, après la rencontre associée.","Vice City (Washington Beach)",None,1,[],None),
 ("island-poacher","Island Poacher FF-50","Fusil de précision",None,"Survivre à la rencontre de chasse sur Hyde Island et ramasser le fusil du chasseur.","Hyde Island",None,2,[],None),
 ("mercenary-lmg","Mercenary LMG 6","Mitrailleuse",None,"Conteneur SCOOP jaune, partie nord du terminal du port de Vice City.","Vice City (port)",None,2,[],None),
 ("buntosaurus","Buntosaurus Bat","Batte",None,"Cage de frappe du Dino Golf, Frogswater.","Frogswater",None,2,[],None),
 ("cursed-knife","Cursed Knife","Couteau",None,"Terminer l'easter egg du bateau fantôme lié au phare St. Lucia, Little Hardin Island.","Little Hardin Island",None,3,[],None),
 ("explorers-knife","Explorer's Knife","Couteau",None,"Grottes inondées de l'Emerald River, accessibles par Selkie Hole.","Emerald River",None,2,[],None),
 ("shark-knife","Shark Knife","Couteau",None,"Ravin sous-marin au nord des Saint Attaway Islands, près d'une cage à requins coulée.","Saint Attaway Islands",None,2,["detonated-weap"],None),
 ("soldiers-knife","Soldier's Combat Knife","Couteau de combat",None,"Char à moitié immergé entre Bobcat Bight et Bobcat Key.","Leonida Keys",None,2,[],None),
 ("tallaloko-knife","Tallaloko Knife","Couteau",None,"Chambre verrouillée à l'étage de l'Evergreen Cabin, rive ouest du Lake Tallaloko (récompense de l'énigme des Quatre Cavaliers).","Lake Tallaloko",None,3,["gtascoop-egg"],None),
]
for suf, name, typ, price, how, reg, ch, prio, extra, st in W:
    srcs = ["keengamer-weap"] + extra
    E(f"wu-{suf}", "armes", "Armes uniques", name, None, desc=f"{typ} unique (variante). Gratuite : à trouver dans le monde.", status=st or ("confirmee" if extra else "probable"),
      sources=srcs, region=reg, place=None, chapter=ch, spoiler=0, priority=prio,
      steps=[{"text": how}, {"text": "Ramasser l'arme."}], completion=PROG_DONE, rewards=[R("arme", name)], kind="weapon",
      tips=["Une arme unique reste acquise pour toujours et sert aux deux personnages."])

SHOP = [
 ("mahi-nipper","Mahi Nipper .38","1 160 $","Chuck's Tackle & Shot, Key Lento (après Gear Up)","Leonida Keys"),
 ("sand-storm-es9","Sand Storm ES9","1 470 $","Big Shots, Hamlet","Hamlet"),
 ("silver-1922","The Silver 1922","2 210 $","Big Shots, Hamlet","Hamlet"),
 ("nite-raptor","Nite Raptor K17","2 050 $","Black Eagle, Balsero","Balsero"),
 ("rogue-alpha","Rogue Alpha DRX","4 410 $","Quickscope, centre de Vice City","Vice City"),
 ("iron-oak-wcr","Iron & Oak WCR-1","1 260 $","Iron & Oak, Stockyard","Vice City (Stockyard)"),
 ("honky-tonk","Honky Tonk Mustang .357","3 780 $","Phil's Ammu-Nation, Southside (en vitrine)","Vice City (Southside)"),
 ("moneymaker","Moneymaker W-10","1 557 $","Tequesta Guns & Ammo","Vice City (Tequesta)"),
 ("neon-sunset","Neon Sunset Type 9","2 310 $","Vice City Firearms, Salton","Vice City (Salton)"),
 ("spangled-vatra","Spangled Vatra","2 520 $","Jackson Firearms, Balsero","Balsero"),
 ("dazzler","Dazzler DW-9","3 680 $","Iron & Oak, Stockyard","Vice City (Stockyard)"),
 ("watcher-pro","Watcher Pro Moreland 850","1 470 $","Tactical Outlet Guns, Belville","Belville"),
 ("basher-gorse","Basher Gorse 425","1 790 $","Pawn & Gun, Port Gellhorn","Port Gellhorn"),
 ("darknite-drifter","Darknite Drifter","2 420 $","Gellhorn Outfitters, Port Gellhorn","Port Gellhorn"),
 ("backdoor-hobo","Backdoor Hobo","2 502 $","Zenon's Pawn Shop, La Perle","Vice City (La Perle)"),
 ("woodhatch","Woodhatch Longshot","2 990 $","Woodhatch, Capri","Capri"),
 ("nitepower","Nitepower AZ1200","4 830 $","Black Eagle, Balsero","Balsero"),
 ("bruiser","Bruiser Super400","5 930 $","Vice City Gun & Pawn, Rockridge","Vice City (Rockridge)"),
 ("star-spangled","Star Spangled 556","3 050 $","Phil's Ammu-Nation, Southside","Vice City (Southside)"),
 ("vice-heathen","Vice City Heathen","5 150 $","Prestige Firearms, Ocean Beach","Vice City (Ocean Beach)"),
 ("little-cuba-hind","Little Cuba Hind","3 570 $","Martez Empeños, Little Cuba","Vice City (Little Cuba)"),
 ("mossy","Mossy Mediator","1 890 $","Barrage Gun Supply, Southwind","Southwind"),
 ("fincredible","Fincredible Laird 350","2 000 $","Guns Aplenty!, Watson Bay","Watson Bay"),
 ("firebreak","Firebreak SM-69","3 890 $","Rusty Willis Jr. Hunting Supplies, Lummox County","Lummox County"),
]
for suf, name, price, shop, reg in SHOP:
    pg = reg == "Port Gellhorn"
    E(f"wb-{suf}", "armes", "Armes à acheter", name, None, desc=f"Variante unique vendue {price}.", status="confirmee" if suf in ("backdoor-hobo","honky-tonk","iron-oak-wcr","sand-storm-es9") else "probable",
      sources=["keengamer-weap"] + (["screenrant-weap"] if suf in ("backdoor-hobo","honky-tonk","iron-oak-wcr") else []) + (["detonated-weap"] if suf == "sand-storm-es9" else []),
      region=reg, place=shop, money=int(price.replace(" ", "").replace("$", "")), chapter=2 if pg else None, spoiler=0, priority=5 if pg else 1,
      steps=[{"text": f"Aller à : {shop}."}, {"text": f"Acheter l'arme ({price})."}], completion=PROG_DONE, rewards=[R("arme", name)], kind="weapon")

for suf, name, how, ch, miss, ch_char in [
 ("mister-mangrove","Mister Mangrove Laird 350","Obtenu pendant « Help Kirk Find Mr. Mangrove » (troisième mission de Kirk), en Lucia, de nuit, dès le chapitre 2.",2,None,"Lucia"),
 ("montys-1922","Monty's 1922","À prendre dans la salle photo pendant The Missing Link (chapitre 3).",3,"The Missing Link",None),
 ("gils-kalinga","Gil's Kalinga .50","Ouvrir le coffre d'entraînement pendant Safe Word (chapitre 3).",3,"Safe Word",None),
 ("bae-luxe-bat","Bae-Luxe's Bat","Obtenue pendant Cooties (chapitre 3).",3,"Cooties",None),
 ("petes-kz59","Pete's KZ-59","Sur la table de la pièce à la porte rouge, Sundown Private Airfield, pendant la chaîne de Pilot Pete (chapitre 4).",4,None,"Jason"),
 ("franciscos-lmg","Francisco's LMG 6","À récupérer pendant VCIA Takedown (chapitre 4).",4,"VCIA Takedown",None)]:
    E(f"wm-{suf}", "armes", "Armes de mission", name, None, desc="Variante unique liée à une mission." + (" Manquable si tu ne la ramasses pas pendant la mission." if miss else ""), status="probable",
      sources=["keengamer-weap"] + (["mythras-ch3"] if suf == "montys-1922" else []), chapter=ch, character=ch_char, spoiler=1 if not miss else 2,
      steps=[{"text": how}], completion=PROG_DONE, rewards=[R("arme", name)], kind="weapon", priority=7 if suf == "mister-mangrove" else 0,
      missable=bool(miss), missableCond="À ramasser pendant la mission : pas de rejouabilité." if miss else None)
    if miss:
        ENTRIES[-1]["storyMission"] = mid(miss)

# ---------------------------------------------------------------- secrets, énigmes, lieux secrets
MY_SRC = ["gtascoop-egg"]
SECRETS = [
 ("se-pelican-outpost","Énigmes & codes","Avant-poste de recherche de Pelican Valley","Pelican Valley outpost","Avant-poste de recherche sur les crabes abandonné, au sud-ouest de Pelican Valley (Gullet Marsh). Une petite énigme à codes ouvre le hangar à bateaux.","Pelican Valley",
  ["Allumer le disjoncteur à l'extérieur du bâtiment principal.","Sur l'ordinateur, mot de passe : CLEAVES.","Ouvrir le grand coffre avec le code 0072 : argent + une note avec 0212.","Taper 0212 sur le clavier du hangar à bateaux.","Prendre le Crabshack VF5 (à côté d'un corps)."],"Le hangar s'ouvre et le Crabshack VF5 rejoint ton arsenal.",[R("argent","Argent du coffre"),R("arme","Crabshack VF5")],["space4games-weap","clutchbase-egg"],"confirmee",None,None,6),
 ("se-manifest-tower","Énigmes & codes","Antenne de Manifest Canyon → Crawler de Nancy","Manifest Canyon cell tower","Un écran dans l'antenne relais finit par afficher un code qui ouvre un garage près de Grayson.","Kelly County",
  ["Visiter l'antenne de Manifest Canyon, repartir, dormir plusieurs fois, revenir.","Lire le code sur l'écran (rapporté : 6156).","L'utiliser sur le garage de Nancy près de Grayson."],"Le garage s'ouvre ; le Crawler est à toi gratuitement.",[R("vehicule","Crawler de Nancy")],[],"probable",None,None,4),
 ("se-firewatch","Énigmes & codes","Cabane de la tour de guet (Mount Kalaga)","Firewatch tower shed","Une cabane au pied de la tour de guet a un clavier ; le code est en haut de la tour.","Mount Kalaga",
  ["Monter tout en haut de la tour de guet.","Lire le post-it dans la cabine (rapporté : 69185).","Taper le code à la cabane du pied de la tour : un carnet avec un croquis."],"La porte s'ouvre et le carnet est lisible.",[],["clutchbase-egg"],"probable","Le code pourrait varier selon les parties (ClutchBase le cite pour une partie précise).",None,1),
 ("se-red-apple","Énigmes & codes","Garage du verger Red Apple → Applesauce Bobcat","Red Apple Orchard garage","Garage verrouillé dans un verger.",None,
  ["Monter au grenier de la grange du verger Red Apple.","Lire le code sur un magazine (rapporté : 360782).","Ouvrir le garage."],"Le garage s'ouvre.",[R("vehicule","Declasse Applesauce Bobcat")],[],"probable",None,None,2),
 ("se-vanessa-growler","Énigmes & codes","Ordinateur portable → Growler de Vanessa","Vanessa's Growler","Énigme du chapitre 3 liée à l'appartement de Bayside.","Vice City (La Perle)",
  ["Avant de quitter l'appartement Bayside (chapitre 3), ouvrir l'ordinateur portable : mot de passe « Muffins, Queen, 15 ».","Aller au garage de Del Rio Boulevard, La Perle, et taper 92665."],"Le garage s'ouvre.",[R("vehicule","Growler de Vanessa")],[],"probable",None,3,3),
 ("se-marbelle","Lieux secrets & bunkers","Hôtel Marbelle (clin d'œil à Silent Hill)","Marbelle Hotel","Un hôtel dans le brouillard façon Silent Hill.",None,
  ["Entrer par la porte de derrière.","Passer la porte qui s'ouvre toute seule.","Prendre l'« Old Note » sur le toit.","Ouvrir le coffre du rez-de-chaussée : 955214."],"Le coffre s'ouvre et le brouillard se dissipe.",[R("argent","Quelques milliers de dollars"),R("objet","Une montre")],[],"probable",None,None,3),
 ("se-tallaloko-cabin","Lieux secrets & bunkers","Cabane du Lake Tallaloko (les Quatre Cavaliers)","Lake Tallaloko cabin","Énigme par e-mails autour d'une cabane.","Lake Tallaloko",
  ["Lire les e-mails de Zanda Burg et Marcus Fielding.","Taper 7304 sur le clavier de la cabane, rive ouest."],"La porte s'ouvre.",[R("argent","Coffret de 67 200 $"),R("arme","Tallaloko Knife")],[],"probable",None,None,5),
 ("se-1010-murals","Énigmes & codes","Les 5 fresques « 1010 » → Cheetah","1010 murals","Chasse aux fresques dans la ville.","Vice City (Salton)",
  ["Photographier les 5 fresques « 1010 » avec l'appareil photo du téléphone.","L'indice mène à Southside Storage, Salton : taper 1010."],"Le box s'ouvre.",[R("vehicule","Cheetah personnalisée (enregistrement payant)")],[],"probable",None,None,3),
 ("se-final-flush","Énigmes & codes","The Final Flush (Dr. Merle)","The Final Flush","Mission secrète des « No Flushers » ; compte pour Strangers & Freaks.","Corsair Key / Tequesta / Hamlet",
  ["Scanner avec WAiNK l'affiche des toilettes hommes de Corsair Key et répondre TRUTH.","De nuit, retrouver Dr. Merle au Frank's Waffles de Tequesta.","Le suivre jusqu'à la station d'épuration de Hamlet.","S'asseoir dans la chambre toxique."],"Message de fin et bonus permanent.",[R("autre","Endurance maximale permanente")],["lootmapped-side","powerpyx-sf"],"confirmee",None,None,5),
 ("se-backrooms","Lieux secrets & bunkers","Les Backrooms","Backrooms","Clin d'œil à la légende internet des Backrooms.","Lake Tallaloko",
  ["En Jason, utiliser l'objet « ??? » dans le conteneur du Lake Tallaloko.","S'échapper grâce à l'invite pour sauter vers le bas."],"Retour au monde normal avec le bonus.",[R("autre","Endurance maximale permanente"),R("tenue","Un tatouage")],[],"probable",None,None,4),
 ("se-satan","Lieux secrets & bunkers","Combat contre Satan (Circles of Hell)","Circles of Hell","Une maison de métalleux qui mène à un combat de boss caché.","Port Gellhorn",
  ["Entre minuit et 4 h, aller à la maison Circles of Hell au nord de Port Gellhorn.","Répondre « Rock On » aux métalleux.","Partir avec leur ami jusqu'au feu de camp au nord de Kelly County.","Fixer les flammes ; vaincre Satan.","Prendre le fusil à côté du trône en bois."],"Satan est vaincu et le fusil ramassé.",[R("arme","Hellspawn Comshot 12")],[],"probable",None,None,8),
 ("se-presidential-bunker","Lieux secrets & bunkers","Bunker du président Russo et site noir de l'IAA","President's bunker","Chaîne d'indices qui mène au bunker du président et à un site secret de l'IAA.","Waning Sands / Sharktooth Island",
  ["Parler à Jose Bermudez au mémorial Friends of Freedom.","Suivre ses indices jusqu'à l'abri au nord de Waning Sands : porte 010317.","Coffre du président : 2975. Trappe : 085355."],"Le coffre et la trappe s'ouvrent.",[R("arme","Cold War 556"),R("vehicule","Char Hauners Ridgway (site noir de l'IAA)")],[],"probable",None,None,4),
 ("se-brainwashing","Énigmes & codes","Énigme du lavage de cerveau (site noir)","Brainwashing puzzle","Suite du bunker présidentiel.",None,
  ["Dans le site noir, appuyer sur le deuxième bouton de la salle de contrôle.","S'asseoir dans le fauteuil de la pièce sombre.","Clavier : 090607. Connexion : « President Russo 0612 ».","Choisir « Break the Cycle »."],"Le programme se termine sur « Break the Cycle ».",[R("autre","Bonus de concentration (Focus)"),R("arme","Brainwasher 1922")],[],"probable",None,None,3),
 ("se-frampton-bunker","Lieux secrets & bunkers","Bunker de Frampton Island","Frampton Island bunker","Porte à flanc de colline avec clavier.","Frampton Island",
  ["Taper 3612 sur le clavier de la porte."],"La porte s'ouvre (rien d'utile à l'intérieur).",[],[],"probable",None,None,0),
 ("se-capri-ritual","Lieux secrets & bunkers","Rituel démoniaque de Capri","Capri Ritual Altar","Entrepôt non signalé sur la carte, avec un pentagramme au sol et la silhouette d'un corps.","Capri",
  ["Aller au nord de Capri, près de Tortoise Lake, et entrer dans l'entrepôt."],"Tu vois le pentagramme.",[],["gtaside-egg","ombrix-egg"],"confirmee",None,None,1),
 ("se-teddy-factory","Lieux secrets & bunkers","Usine de nounours","Teddy bear factory","Entrepôt au sud-est de Hamlet qui vaut environ 20 000 $ au total.","Hamlet",
  ["Aller à l'entrepôt au sud-est de Hamlet et fouiller."],"Butin récupéré.",[R("argent","≈ 20 000 $ au total")],[],"probable",None,None,3),
 ("se-parrot","Lieux secrets & bunkers","Cachette du perroquet (Three Sheets Liquor)","Three Sheets parrot vent","Argent caché près de la cage du perroquet.","Leonida Keys",
  ["Escalader la clôture latérale de Three Sheets Liquor, Key Lento.","Fouiller la bouche d'aération près de la cage."],"Argent ramassé.",[R("argent","≈ 1 300 $")],[],"probable",None,None,2),
 ("se-pet-cemetery","Lieux secrets & bunkers","Cimetière d'animaux","Pet cemetery","Clin d'œil à Simetierre.","Grayson",
  ["Près de Grayson, trouver le chat fantôme à la boutique d'appâts.","Scanner le magazine (tatouage Zombie Deer).","Suivre le chat jusqu'aux tombes."],"Tu arrives aux tombes.",[R("tenue","Tatouage Zombie Deer")],[],"probable",None,None,1),
 ("se-big-house-cup","Objets inhabituels","Gobelet drogué de Big House Storage","Big House Storage cup","Boire dans le gobelet derrière le volet bleu : tu te réveilles en chute libre avec un parachute.","Vice City",
  ["Trouver le gobelet derrière le volet bleu de Big House Storage et boire."],"Réveil en chute libre.",[],[],"probable",None,None,0),
 ("se-pennywise","Objets inhabituels","L'ascenseur aux ballons (Ça)","Pennywise lift","Un ascenseur rempli de ballons : jump scare garanti.","Vice City (Ocean Beach)",
  ["Bâtiment Haymarket, Ocean Beach : entrer dans l'ascenseur aux ballons."],"Jump scare.",[],[],"probable",None,None,0),
 ("se-mario-block","Objets inhabituels","Bloc « ? » de Mario","Mario ? block","Clin d'œil à Mario.","Lummox County",
  ["À la papeterie de Lummox County, utiliser le bang posé sur la bâche violette.","Le bloc « ? » lâche deux casquettes J et L."],"Les casquettes sont à toi.",[R("tenue","Casquettes J et L")],["thegta6map-egg"],"probable",None,None,2),
 ("se-carve-jl","Objets inhabituels","Graver J+L","Carve J+L","Moment romantique sans récompense.","Ambrosia",
  ["Emmener Jason et Lucia au banian d'Ambrosia et utiliser l'invite « Carve »."],"Les initiales sont gravées.",[],[],"probable",None,None,0),
 ("se-sunlite-3c","Lieux secrets & bunkers","Sunlite Motel, appartement 3C (Scarface)","Sunlite Motel 3C","Référence à la scène de la tronçonneuse de Scarface.","Vice City (Ocean Beach)",
  ["Shore Drive, Ocean Beach : marcher sur la coursive de l'étage du Sunlite Motel.","Gagner la fusillade, entrer dans le 3C."],"Fusillade gagnée, arme ramassée.",[R("arme","Little Friend W-10")],[],"probable",None,None,3),
 ("se-ufo-ambrosia","OVNI","Deuxième OVNI (chaise sur un toit d'Ambrosia)","Second UFO fly-past","Un second passage d'OVNI observable depuis une chaise sur un toit d'Ambrosia.","Ambrosia",
  ["S'asseoir sur la chaise du toit à Ambrosia (horaire non documenté)."],"L'OVNI passe.",[],[],"probable",None,None,1),
 ("se-kalaga-van","Énigmes non résolues","Camping vide de Mount Kalaga","Abandoned campsite van","Un van peint abandonné sur un camping désert : son propriétaire semble avoir été enlevé.","Mount Kalaga",
  ["Aller au camping vide de Mount Kalaga et examiner le van."],None,[],[],"probable",None,None,0),
]
for sid, subn, fr, en, desc, reg, steps, comp, rw, extra, st, div, ch, prio in SECRETS:
    cat = "easter-eggs" if subn == "Objets inhabituels" else "mysteres"
    E(sid, cat, subn, fr, en, desc=desc, status=st, sources=MY_SRC + extra, region=reg, chapter=ch, spoiler=0, priority=prio,
      steps=[{"text": t} for t in steps], completion=comp, rewards=rw, divergence=div, kind="secret")

# ---------------------------------------------------------------- véhicules cachés & de films
VH = [
 ("ve-thrax-node","Véhicules cachés (codes)","Truffade Thrax d'Andrew Node","Andrew Node's Thrax","Starfish Island",["Scanner dix étiquettes « No Flusher » dans les toilettes de Vice Beach.","Taper le code de garage 8554013 à Starfish Island.","Lever la porte et partir."],"Enregistrement : 70 000 $.",["gtaculture-rare"],"confirmee"),
 ("ve-tommy-bike","Véhicules cachés (codes)","Moto de Tommy Vercetti (portail de 2002)","Tommy Vercetti's motorbike","Key Lento / Hamlet",["Utiliser la tour Badger R&D à Key Lento.","Actionner les interrupteurs des 12 sous-stations LPL dans l'ordre de la triche LIFEISPASSINGMEBY.","Entre 19 h et 6 h, entrer dans le réacteur 2 de la centrale T.H. Power Station, à l'est de Hamlet."],"Récompense : la chemise et la moto de Tommy.",["thegta6map-egg"],"probable"),
 ("ve-dom-charger","Voitures de films","Charger de Dom (Fast & Furious)","Dom's Charger","Grayson",["Derrière une maison près des voies ferrées de Grayson : la voiture est déverrouillée."],None,[],"probable"),
 ("ve-dom-chevelle","Voitures de films","Chevelle de Dom (Fast & Furious)","Dom's Chevelle","Capri",["Garage au bout de la route côtière ouest de Capri (cul-de-sac)."],None,[],"probable"),
 ("ve-ghostbusters","Voitures de films","Break de SOS Fantômes","Ghostbusters wagon","Capri",["Maison d'Halloween de Fortuna St, Capri : monter dans la voiture."],"Entrer dedans débloque la livrée « Spooked Out ».",["ombrix-egg"],"probable"),
 ("ve-christine","Voitures de films","Christine (Stephen King)","Christine","North Leonard County",["Garage face à une ferme, nord de Leonard County : Devanity rouge et blanche, plaque P05 ESD."],None,[],"probable"),
 ("ve-jurassic","Voitures de films","Explorer de Jurassic Park","Jurassic Park Explorer","Millport",["Millport : véhicule à la plaque RAWWRR (verrouillé)."],None,[],"probable"),
]
for vid, subn, fr, en, reg, steps, note, extra, st in VH:
    E(vid, "vehicules", subn, fr, en, desc="Véhicule spécial ou clin d'œil." + (f" {note}" if note else ""), status=st, sources=["gtascoop-egg"] + extra, region=reg,
      spoiler=0, priority=3, steps=[{"text": t} for t in steps] + [{"text": "Pour la garder : la faire enregistrer (Scooter Bros / Moses)."}],
      completion="Le véhicule est dans ton garage ou enregistré dans Scooter Bros.", kind="vehicle")

# ---------------------------------------------------------------- missions secondaires (chaînes)
SM = "missions-secondaires"; CHN = "Chaînes de missions"; ODD = "Inconnus & excentriques"
SIDE = [
 ("sm-kirk-effigies",ODD,"Kirk 2 : effigies dans les arbres","Search for Tree Effigies","Trouver 3 effigies dans les arbres de Pelican Valley.",None,None,["Après le SMS de Kirk, trouver les 3 effigies en bois dans les arbres de Pelican Valley (piste olfactive L3+R3)."],[],"Compte pour Strangers & Freaks.",["gta6vibe-sf","powerpyx-sf"]),
 ("sm-kirk-mangrove",ODD,"Kirk 3 : Mr. Mangrove","Help Kirk Find Mr. Mangrove (Advanced Skunk Apeonomics)","Dernière mission de Kirk, près de Cottonmouth Lake. Lucia uniquement, de nuit, à partir du chapitre 2.",2,"Lucia",["Attendre le SMS de Kirk (chapitre 2 ou plus tard).","De nuit, en Lucia, le retrouver près de Cottonmouth Lake."],[R("arme","Mister Mangrove Laird 350")],"Clôt la chaîne de Kirk (compte pour Strangers & Freaks).",["gta6vibe-sf","powerpyx-sf","lootmapped-side"]),
 ("sm-cal-fish",ODD,"Cal : pêcher un plus gros poisson","Catch A Bigger Fish","Défi de pêche avec Cal.",None,"Jason",["Après Feng Shui, partir en bateau des quais du Rusty Anchor vers Gambit Bay.","Pêcher un poisson-perroquet (stoplight parrotfish) de plus de 2 livres."],[R("trophee","Baited My Tackle"),R("autre","Bonus de concentration (Focus)")],"Ne compte pas pour Strangers & Freaks ; faisable plus tard.",["lootmapped-side","powerpyx-sf"]),
 ("sm-kenton",ODD,"Kenton : plongées aux trésors","Search the Dive Sites / Maritime Dispute","Plonger sur les épaves pour Kenton (7 sets) ; la dernière mission arrive au chapitre 3.",None,None,["Après Island Dreams, prendre l'équipement de plongée et le détecteur de métaux.","Plonger sur les épaves et rapporter les trouvailles à la boutique de Kenton, Key Lento.","Chapitre 3 : Maritime Dispute (passer à la boutique de Kenton)."],[R("argent","Argent par objet et par set"),R("trophee","This Was No Boat Accident")],"Les 7 sets rendus et Maritime Dispute terminée.",["lootmapped-side","powerpyx-sf","alcast-sf"]),
 ("sm-billy-mall-rats",CHN,"Billy : Mall Rats","Mall Rats","Boulot de Billy derrière le Malibu, à Ocean Beach. À faire seul.",3,"Jason",["Aller seul derrière le Malibu, Ocean Beach."],[R("argent","12 000 $")],None,["lootmapped-side","powerpyx-sf"]),
 ("sm-yago-race",CHN,"Yago 1 : course de rue","Join a Street Race","Après Dealer's Choice, une course apparaît à Salton via la conversation de groupe de Manuel.",3,None,["Louer une voiture (600 à 900 $).","Gagner la course."],[R("argent","Jusqu'à 3 000 $")],"Compte pour Strangers & Freaks (chaîne de Yago).",["lootmapped-side","gta6vibe-sf","powerpyx-sf"]),
 ("sm-yago-mentor",CHN,"Yago 2 : coacher Yago","Bumper to Bumper","Quelques jours (en jeu) après la course, au restaurant de Yago à Little Cuba.",3,"Jason",["Aller au restaurant de Yago, Little Cuba, et le coacher."],[R("argent","500 $")],None,["lootmapped-side"]),
 ("sm-yago-race-against",CHN,"Yago 3 : course contre Yago (MANQUABLE)","Race Against Yago","Mission chronométrée : une icône sablier « Limited Time » apparaît à Salton plusieurs jours après la mission 2.",3,"Jason",["Dès que le sablier apparaît, parler à Santiago.","Choisir la deuxième course (« Freeway Run »), louer une voiture et finir."],[R("argent","3 800 $ pour la 1re place")],"Si le sablier expire, la mission est perdue.",["retrobroker-sf","powerpyx-sf"]),
 ("sm-yago-brother",CHN,"Yago 4 : Brother to Brother","Brother to Brother","Dernière mission de Yago.",3,"Jason",[],[],"Clôt la chaîne de Yago.",["powerpyx-sf"]),
 ("sm-andy",CHN,"Andy : la chaîne Cellerica","Climbing the Cellerichain → Puff Puff Pass","Chaîne de 5 étapes réservée à Lucia, à partir du chapitre 3 (vers Car Service et Top Billing). Commence par un SMS menant à la nouvelle maison d'Andy à Belville.",3,"Lucia",["Climbing the Cellerichain (3 parties).","Pay the Cellerica Fee.","Peach! (initiation Cellerica).","Read the Label (récupérer le van Cellerica).","Puff Puff Pass (rendez-vous à l'entrepôt)."],[R("trophee","Road to Rehabilitation")],"Ne compte pas pour Strangers & Freaks.",["powerpyx-sf","lootmapped-side"]),
 ("sm-tyrone-labs",CHN,"Tyrone : labos Kitty Litter","Take Out Kitty Litter / Spin On This","Après Here, Kitty Kitty : raid sur des labos (marqueurs violets) dans Vice City.",3,"Jason",["Le premier labo est une caravane avec de la fumée rose et deux gardes.","Détruire tous les labos.","Finale : Spin On This."],[R("argent","≈ 2 000 à 2 500 $ par labo"),R("trophee","Spin On This!")],None,["lootmapped-side","powerpyx-sf"]),
 ("sm-randy",CHN,"Randy : la liste de voitures","Randy's Wish List","Voler les voitures de sport demandées par Randy et les livrer à son garage, ouest de Vice City. Inclut Dale Mamba, Mansion Thrax, Delivery Day et Collect the Tempesta.",3,None,["Débloqué après « Steal the Zorrusso for Randy » (Key Cloner).","Voler chaque voiture de la liste et la livrer.","Dernières étapes : Delivery Day, puis récupérer la Tempesta."],[R("trophee","Supply & Demand (après 16 voitures)"),R("argent","Souvent des dizaines de milliers de dollars par voiture")],None,["lootmapped-side","powerpyx-sf","outputlag-side"]),
 ("sm-yasmani",CHN,"Yasmani : bijouteries, distributeurs, prêts et banques","Yasmani's Jobs","Série de braquages proposés par téléphone au chapitre 3 (bijouteries, ATM, prêts sur salaire, banques, Gold Blammer), puis That's Where the Money Is… et Tail the Security Van.",3,None,["Bijouteries : Richardson Jewelry, Donovan Banks & Co, Casa de Empeño, puis revendre à Yasmani.","Enchaîner les boulots suivants à mesure qu'il appelle."],[R("equipement","Snap Gun"),R("autre","Un receleur ; ouvre les chambres fortes au chapitre 4")],None,["powerpyx-sf","lootmapped-side","powerpyx-walk"]),
 ("sm-audacity",CHN,"Papa Audacity : l'homme cascadeur","The Unknown Stuntman → The Audacity","Chaîne de cascades qui commence à un marqueur « ? » d'Ocean Beach (chapitre 3).",3,None,["The Unknown Stuntman.","Trial by Tire.","Quit Your Job, Sell Your House.","AudaCity Stunts.","Catching a Whale.","The Audacity (soirée de lancement)."],[R("autre","Ouvre les défis de cascades")],"Compte pour Strangers & Freaks.",["powerpyx-sf","lootmapped-side"]),
 ("sm-dodos",ODD,"Dodos Rising (militants)","Dodos Rising","Quatre missions militantes, à tout moment : sauver les chimpanzés, libérer l'orque, arrêter le site de fracturation, rencontrer le contact.",None,None,["Bring Out the Chimp.","Sisters of the Sea.","Twin Flames.","Dodo Rise."],[],None,["powerpyx-sf"]),
 ("sm-freddie",ODD,"Freddie : tester ses défenses","Retest Freddie's Defenses","Mission de Freddie, à tout moment.",None,None,[],[],"Compte pour Strangers & Freaks.",["powerpyx-sf"]),
 ("sm-scarlet",ODD,"Scarlet Sun","Scarlet Sun (Return to Scarlet)","Mission de Scarlet, à tout moment.",None,None,[],[],None,["powerpyx-sf"]),
 ("sm-pete",CHN,"Pilot Pete : The Last Mile","The Last Mile / Pete's Deliveries","Chapitre 4, après Pool Day, Jason uniquement. Commence dans le hangar de Sundown Private Airfield (Leonard County).",4,"Jason",["Passer la porte rouge jusqu'à l'arrière-salle du hangar.","The Last Mile: Passing the Torch (récupérer l'avion de Pete).","Backseat Pilot, puis les livraisons Southpoint Airfield et Avery Allen & Co."],[R("argent","12 000 $ (première mission), puis ≈ 20 000 $ par livraison"),R("arme","Pete's KZ-59")],"Compte pour Strangers & Freaks.",["lootmapped-side","powerpyx-sf"]),
 ("sm-shayna",CHN,"Shayna : appel de la prison (MANQUABLE)","This is a Free Call From…","Lucia uniquement, chapitre 4, chronométrée.",4,"Lucia",["Répondre à l'appel et y aller immédiatement."],[],"Ne compte pas pour Strangers & Freaks.",["powerpyx-sf","lootmapped-side"]),
 ("sm-eddie",ODD,"La fête d'Eddie Acosta","Attend Eddie Acosta's Party","Invitation au chapitre 4 après Pool Day.",4,None,["Accepter l'invitation et aller à la fête."],[],"Ne compte pas pour Strangers & Freaks.",["powerpyx-sf","lootmapped-side"]),
]
for sid, subn, fr, en, desc, ch, chr_, steps, rw, comp, srcs in SIDE:
    sp = 2 if (ch or 0) >= 4 else (1 if ch else 0)
    E(sid, SM, subn, fr, en, desc=desc, status="confirmee" if len(srcs) > 1 else "probable", sources=srcs, chapter=ch, character=chr_, spoiler=sp,
      steps=[{"text": t} for t in steps], rewards=rw, completion=comp or "La mission se termine et le contact te recontacte pour la suite.",
      missable=("MANQUABLE" in fr), missableCond=("Mission chronométrée : elle expire si tu attends." if "MANQUABLE" in fr else None), kind="side",
      priority=7 if sid in ("sm-kirk-mangrove", "sm-kirk-effigies") else (2 if not ch or ch <= 2 else 0))

# ---------------------------------------------------------------- corrections de fiches existantes (appliquées à la fin)
def apply_patches():
    by = {e["id"]: e for e in ENTRIES}
    mp = by["ms-missing-persons"]
    mp.update(titleFr="Le tueur en série de Port Gellhorn (Alvan)", titleEn="Gellhorn's Missing Tourists / Missing Person")
    mp["verificationStatus"] = "probable"
    mp["walkthroughSteps"] = [{"text": t} for t in ["Dès le chapitre 2, étudier les avis de disparition du Starlet Motel.", "Dans l'entrepôt en face du garage de Moses, photographier les trois photos des casiers.", "Signaler chaque corps au numéro de signalement (tip line).", "Suite : « Missing Person (Return to the Trophy Room) »."]]
    mp["rewards"] = [R("tenue", "Les lunettes du tueur")]
    mp["completionConditions"] = "Les deux missions d'Alvan sont terminées (compte pour Strangers & Freaks)."
    mp["sources"] += ["gtascoop-egg", "powerpyx-sf"]
    mp["divergence"] = "Les sources ne détaillent pas toutes les étapes après les photos."
    k = by["ms-kirk"]; k["titleFr"] = "Kirk 1 : chasse au Skunk Ape"; k["subcategoryId"] = "missions-secondaires--inconnus-excentriques"
    k["walkthroughSteps"] = [{"text": t} for t in ["Lire un prospectus « Have you seen Skunk Ape? » (Key Lento) ou celui du bar Skeeter's à Hamlet : le numéro de Kirk s'ajoute.", "L'appeler : il attend le soir à Pelican Valley, près de Thorp Adventures.", "Y aller de nuit et le suivre."]]
    k["rewards"] = [R("argent", "1 000 $")]; k["completionConditions"] = "Kirk te paie ; la mission 2 (effigies) arrive par SMS."
    k["relatedEntries"] = ["sm-kirk-effigies", "sm-kirk-mangrove", "my-skunk-ape"]; k["sources"] += ["outputlag-side", "powerpyx-sf"]
    p = by["my-portal-2002"]; p["verificationStatus"] = "probable"; p["sources"] += ["gtascoop-egg"]
    p["walkthroughSteps"] = by["ve-tommy-bike"]["walkthroughSteps"][:3]; p["rewards"] = [R("tenue", "Chemise de Tommy Vercetti"), R("vehicule", "Moto de Tommy")]
    p["description"] = "Énigme de 12 sous-stations qui ouvre un portail vers Vice City 2002."; p["divergence"] = None
    u = by["my-ufo"]; u["completionConditions"] = "Tu te réveilles trois jours plus tard ; trophée The Truth Is Out There débloqué."
    u["walkthroughSteps"] = [{"text": t} for t in ["Chapitre 2 ou plus, seul, de nuit (idéalement après 2 h).", "Routes rurales à l'est de Port Gellhorn, à quelques centaines de mètres du Starlet Motel.", "Trouver la voiture abandonnée aux phares clignotants, allumer la lampe torche, suivre la piste dans les bois.", "Se laisser enlever."]]
    u["sources"] += ["egwnews-egg", "lootmapped-side"]; u["tips"] = ["L'OVNI n'apparaît pas toutes les nuits : reviens une autre nuit si rien ne se passe."]
    s2 = by["my-ufo-suite"]; s2["divergence"] = "Code du clavier : GTASide le donne fixe (2-3-4-1) ; GTAScoop et d'autres le disent variable (2341, 2134, 2314). Utilise celui de TON rêve."
    s2["sources"] += ["gtaside-egg", "gtascoop-egg"]
    th = by["ve-thrax"]; th["divergence"] = "Deux Thrax différentes : une sur remorque à Boone Speedway (GTAScoop) et celle d'Andrew Node à Starfish Island (fiche séparée, mieux documentée)."
    th["relatedEntries"] = ["ve-thrax-node"]
    # conditions de réussite par défaut, quand la source l'établit clairement
    for e in ENTRIES:
        if not e.get("completionConditions"):
            if e["kind"] == "weapon": e["completionConditions"] = PROG_DONE
            elif e["kind"] == "vehicle": e["completionConditions"] = "Scanné avec WAiNK (Progression > Véhicules) ; enregistré si tu veux le garder."
            elif e["kind"] == "collectible": e["completionConditions"] = "L'objet apparaît dans Progression > Collections."
            elif e["kind"] == "treasure": e["completionConditions"] = "L'objet est rapporté à Kenton et compté dans son set."

# ---------------------------------------------------------------- noms français officiels des missions (v1.3)
SOURCES.update({
 "dexerto-fr": ("Dexerto FR — toutes les missions de GTA 6", "https://www.dexerto.fr/gta/toutes-missions-gta-6-1664376/", "presse", "haute"),
 "redbull-fr": ("Red Bull FR — liste complète des missions", "https://www.redbull.com/ca-fr/gta-6-liste-complete-des-missions", "presse", "haute"),
})
FR_NAMES = {
 "ch1": ["Prologue","Partie de pêche","Aux armes","Juste une égratignure","Frais de labo","Attention indésirable","Plomberie","Hé, Arnold !","Island Dreams","Feng Shui","Enfin libre","Buckme","Nettoyer après Donnie","Terre à terre","Ciel dégagé","Permission de sortie","Bourbier","ByeBye Don","Recalibrage","Piège à touristes","Home Sweet Home","Sortie d'hôpital"],
 "ch2": ["Y a quoi dans le sac ?","Traque ambulance","Nouvelle adresse","Virées entre filles","Moses","Véhicule quotidien","Et moi Dunk !","Course matinale","Pause café","Délits et délices","Heurts de départ"],
 "ch3": ["Bienvenue à Vice City","Came de choix","Rencontre avec les Herder","Origine douteuse","Mami a toujours raison","Urgence immobilière","Tyrone","Litière cachotière","Service de voiture","En vedette","Boobie Time","Premières impressions","La main dans le sac","Crosstown Traffic","Enquête de solvabilité","Voler la Zorrusso pour Randy","Sinfrontera National Bank","Experte en sécurité","Conduire ou mourir","En bonne compagnie","Le chaînon manquant","Un plan bien monté","Cooties","Une banlieue came","Explosifs cachés","Le coup du cartel"],
 "ch4": ["Ocean Beach","Une autre vie","Voitures de fonction","Avocat","Fête de cristal","Poids lourd","Shooting photo","Prise de masse","Montre en main","Afflux de liquidités","Amat'heure","Sale boulot","Bagage encombrant","Babysitting nocturne","Nouvelles pièces à conviction","Mise à sac musclée","Jeu d'enfant","Têtes d'affiche","Surveillance rapprochée","Méthode de livraison","Une équipe en béton","Restauration complète","Trafic aérien","La dernière chevauchée","Repartir de zéro"],
 "ch5": ["Vol de coucou","En quête de liberté","VC Baby","Flair marin","Opération Savage Glory","Garde préventive","La fin du chemin"],
}
CH_FR = {"ch1": "Just Like Paradise", "ch2": "Paradise Lost", "ch3": "TADM, bienvenue à Vice City", "ch4": "Vice City, baby", "ch5": "Top of the World, Ma"}
_SKIP_TEXT = {"Moses", "Tyrone", "Sunset", "Buck Me", "Prologue", "Ocean Beach", "Cooties", "VC Baby", "Feng Shui", "Island Dreams", "Home Sweet Home", "Boobie Time", "Crosstown Traffic", "Sinfrontera National Bank"}

def apply_french_names():
    import re as _re
    en2fr = {}
    for ch in CHAPTERS:
        names = FR_NAMES[ch["id"]]
        assert len(names) == len(ch["missionIds"]), ch["id"]
        ch["titleFr"] = CH_FR[ch["id"]]
        for mid_, fr in zip(ch["missionIds"], names):
            m = next(x for x in MISSIONS if x["id"] == mid_)
            m["titleFr"] = fr
            if fr != m["titleEn"] and m["titleEn"] not in _SKIP_TEXT:
                en2fr[m["titleEn"]] = fr
    by_m = {m["id"]: m for m in MISSIONS}
    for e in ENTRIES:
        if e.get("kind") == "story" and e.get("storyMission") in by_m:
            e["titleFr"] = by_m[e["storyMission"]]["titleFr"]
            for s in ("dexerto-fr", "redbull-fr"):
                if s not in e["sources"]: e["sources"].append(s)
    pats = sorted(en2fr, key=len, reverse=True)
    rx = _re.compile("|".join(_re.escape(p) for p in pats))
    sub = lambda t: rx.sub(lambda mo: f"« {en2fr[mo.group(0)]} »", t) if isinstance(t, str) else t
    for e in ENTRIES:
        for k in ("description", "completionConditions", "prerequisites", "missableConditions", "divergence", "locationName"):
            e[k] = sub(e.get(k))
        if e.get("kind") != "story" and e.get("titleFr"): e["titleFr"] = sub(e["titleFr"])
        e["tips"] = [sub(t) for t in e.get("tips") or []]
        e["warnings"] = [sub(t) for t in e.get("warnings") or []]
        for st in e.get("walkthroughSteps") or []: st["text"] = sub(st["text"]); st["warning"] = sub(st.get("warning")) if st.get("warning") else st.get("warning")
        for r in e.get("rewards") or []: r["value"] = sub(r.get("value"))
