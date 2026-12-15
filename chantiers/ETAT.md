Maître actif : 2026-12-15 09:45 UTC (maître de la semaine ; objectif 6 publié ; semaine au PLAFOND)

# État des chantiers

*Tenu par le maître ; chaque agent met à jour sa propre section (étape, page, questions).*

Départ (19/11/2026, 7 h 40) : `bake.py --check` sur `main` : 399 passés, 15 en échec,
0 bloquant (anciens chantiers de la grille A→O, hors refonte). Carte en production :
81 contrôles de page sur `fond-de-carte`, tous verts au 19/11 4 h.

## S0 — Fondations
Étape : lancé le 23/11 (compteur commun, lecteur vidéo).

## S1 — Soleil
**Republié le 14/12, ≈ 2 h 15 UTC (maître de secours)** : labo/soleil, **21/21 contrôles revérifiés par le maître**
sur la page servie (af7a48f = page de 0ab26de). Nouveau : les sillons se creusent pendant la lecture (P12 : fondu
croisé entre les 10 instants FARGO3D 0 → 79 910 ans, étalés de 0,3 à 1 Ma, hypothèse signalée) ; plus de disque
creux après l'effondrement (P13 : relais du disque dès 20 000–100 000 ans, vide central 6 UA). Planche `soleil-5.png`.
Revue d'usage 390 × 844 de l'agent, aucune erreur JS. Données c5–c8 : rien de calculé au-delà de 171 235 ans.
Connu : petit vide de ≈ 8 UA autour de l'étoile à 0,1–0,3 Ma (bord de la grille FARGO3D). Prochaine étape : lecture
plus lente pendant le creusement (≈ 3 s aujourd'hui) ; grille descendant vers 1 UA si le vide gêne.

## S2 — Planètes et Lune (`chantier/planetes`)
**Republié le 14/12, ≈ 6 h UTC (maître de secours)** : labo/planetes, **25/25 contrôles revérifiés par le maître** sur
la page servie (0c1a5a0). Accrétion toujours g64 (l'étape 3 du run 47962387406 l'a seulement prolongé à 36 Ma ;
Terre 0,971 M⊕ à 1,061 UA). p2/p3 : aucune Vénus ni aucun Mars plus juste dans un calcul terminé → ni l'une ni l'autre
nommée. Revue d'usage → P16 (nombres du récit = ceux de la page), P17 (lectures sur une ligne à 390 px), P18 (Terre et
Lune visibles pendant le chapitre de la Lune), montrés en échec (9bbd085) puis verts. Cadre de l'impact 5 → 9 R⊕.
Planche `planetes-3.png`. PROMEUT retiré du workflow : plus de promotion silencieuse dans `donnees/`.
Connu : ≈ 1,5 % des particules SPH perdues par la boîte de codage → Théia tronquée 40 min avant le choc, bout du bras
coupé droit à 1 h 20. Assembleur corrigé ; run 49217494526 (variante c, ≈ 5 h 30) dépose dans `sim/theia/sorties/c`.
Run 49216465774 (ensemble REBOUND graines 69–100, fin ≈ 21 h UTC) dépose dans `sim/ensemble-69-100/`.
Prochaine étape : promouvoir Théia c (`sim/promouvoir_theia.py c`), batterie complète, vérifier qu'aucun bord droit
ne reste ; puis, si un calcul 69–100 passe D02–D04 avec Vénus et Mars plus justes, le promouvoir et les nommer.
Les artefacts SPH theia-a/b/c du run 47831845916 expirent le 14/12 vers 19 h UTC.

## S3 — Terre, continents
Étape : passage 2 (23/11) ; la suite est S3b, même page.

## S3b — Terre en mécanique des roches (`chantier/terre-mecanique`)
**Republié le 14/12, ≈ 2 h 45 UTC (maître de secours)** : labo/terre, **1,8 Ga → aujourd'hui, 34/34 contrôles
revérifiés par le maître** sur la page servie (6c73418 = page de 8c7dd4a ; C4 cinq passes 0,138 %, pire à 1 205 Ma).
Montrés en échec d'abord (`controles/echec-s3b-1412-avant.txt`), puis verts sans toucher seuil ni mesure : C34 (bords
de croûte de Cao déplacés par un champ fractal, `prepa/meca/bords.py`, hypothèse de forme), C33 (plafond doux des
hautes terres vers 4 800 m, hypothèse signalée dans le code ; C14 intact), C19 selon la réponse du maître (vue
rapprochée posée sur les terres libres de glace, aussi aujourd'hui : plus sur le Groenland). Planche `terre-9.png`.
Marges minces à surveiller : C33 600 Ma 1,9 % pour 2 % ; C19 66 Ma 63 % pour 60 %. Défauts hors contrôles : bords
droits du PaleoDEM de 540 Ma encore visibles à 600 Ma ; coutures entre blocs de même âge à 1,55–1,45 Ga.
Passage 9 (14/12, 5 h–5 h 40 UTC, arrêté par la limite d'usage de 5 h, sans rapport) : avant 1,8 Ga en hypothèse
(océan de magma, cratons de Hasterok et al. 2022, Vaalbara, Ur, Kenorland, continents surtout immergés), C35–C37,
C17 renforcé, C4 et C15 étendus, montrés en échec (bcc67c0). Batterie complète sur la page servie non refaite.
Prochaine étape : finir la batterie (34 + nouveaux), planche terre-10 ; puis coutures de 1,5 Ga.

## S4 — Climat et glaces
Étape : attend S3.

## S5 — Vie
Étape : attend S4.

## S6 — Humanité
**Passage 12 (S6b passage 3) publié le 15/12 ≈ 9 h 40 UTC : 51/51** (46 anciens + C47–C51, montrés en échec d'abord, `controles-echec-passage12.txt`), batterie complète relancée d'un seul tenant par le maître sur la page servie (commit 3f1da67 de chantier/humanite). Jonction faite : PaleoDEM 0 Ma et Blue Marble de labo/terre (sha256 vérifiés), ponts de terre (Béringie, Sonde, Sahul, Doggerland à 21 ka), terres ajoutées sous les humains 0,45 %. Réponse du maître à la question de l'agent : référence Cliopatria de C18 figée sur v0.2.1 (correctif d'environnement, ni seuil ni mesure). Reste : côte à la grille de labo/terre (~28 km) ; `prepa/jonction.py` hors workflow (C48 signale tout changement de labo/terre) ; repli de C46 (`villes_reference.csv`) à réparer ; C6 parfois instable sous swiftshader. Planche `humanite-10.png`.
Passage 9 publié (34/34, noms d'avant 1800 francisés ; dossier identique sur `main` et la branche, constaté le
07/12). Question ouverte de l'agent : HYDE 3.3 inaccessible (page anti-robots d'Utrecht) ; HYDE 3.2.1 gardé,
rien ne bloque. Prochaine étape : jonction avec le globe de S3.

## S7 — Alpes
Étape : passage 3 publié (23/11).

## S7b — Orogenèse géodynamique (`chantier/orogenese`)
**Publié en ligne : page de 64e8f2a (08/12, 51/51).** Passage 12 (14/12, branche 48cf19e) : **53/54, D4 rouge, non
publiable.** R26 vert (Grenoble 372 m, Lyon 327 m à −2 Ma) et R27 vert (ria du Rhône jusqu'à Lyon à −5 Ma, Clauzon
1982) par `sim/vallees.py` (Rhône, Saône, Isère sur leur tracé d'aujourd'hui, incision 80 m/Ma, hypothèse affichée) ;
R28 nouveau (R4 à tout instant), vert. Planche `orogenese-6.png`.
**Bloqué — question posée à Marc le 14/12 (changer une mesure ou desserrer un seuil lui revient)** : D4 (relief à
−20 Ma décorrélé du relief final, r < 0,3) ne passait que parce que la carte d'aujourd'hui mettait 5 km d'altitude
dans les vallées (Grenoble 5 129 m). Vallées justes → r = 0,34. Aucune vallée réaliste ne tient 0,3. Recommandation
de l'agent, reprise par le maître : mesurer D4 sur la forme du relief (altitude moins sa moyenne sur 20 km), même seuil
0,3 (r = 0,05 ; publié 0,09) ; à défaut, seuil 0,4 sur l'altitude.
Passage 13 (14/12, 5 h–5 h 40 UTC, arrêté par la limite d'usage de 5 h, sans rapport) : R29 (avant-pays du Rhône,
13 lieux ETOPO1) montré en échec (Bourg-en-Bresse 842 m à −2 Ma) puis vert sur les données (avant-pays plafonné) ;
R30 (mesuré sur le relief dessiné) ; grands affluents alpins creusés dans le relief fin (2e6c837). Batterie complète
sur la page servie non refaite. Prochaine étape : batterie complète, planche orogenese-7, section d'ÉTAT de la branche.

## S8 — Glaciers
Étape : données Seguinot 2018 préparées, contrôles écrits (0/8 sur page vide) ; relancé le 23/11.

## Questions au maître
(aucune)

## Journal du maître
- 15/12 ≈ 9 h 45 UTC (maître de la semaine) : **S6b passage 3 publié** (labo/humanite, 51/51 d'un seul tenant, jonction avec le globe de labo/terre). Registre à 3 967 000 (≈ 90 %) : **statut PLAFOND**, point d'avancement écrit dans PROGRAMME.md et envoyé à Marc.
- 15/12 ≈ 6 h 30 UTC (maître de la semaine) : **S9 passage 3 publié** (labo/integration, 27/27 + 81/81 revérifiés par le maître sur la page servie ; commit 6ecb314 de chantier/integration) : on sort d'une scène en pinçant (transition inverse, saut d'échelle ≤ 1,93 %/image) ; entre 5 000 et 500 al, plus de brouillard orangé (disque fin de 60 000 étoiles d'après Bland-Hawthorn et Gerhard 2016 + HYG, couches à opacité 1, voile ≤ 0,1 % du ciel hors plan). Reste : voile TNG50 au-dessus de 8 000 al ; poussière du disque. Planche `integration-4.png`. **S2** : ensemble REBOUND 101–132 lancé (run 49463086099 ; modèles anneau-queue, anneau-queue-eejs, anneau-eejs ; 60 Ma en 4 étapes, fin ≈ 16/12 02:30 UTC ; sorties `app/public/labo/planetes/sim/ensemble-mars-101-132/`, branche chantier/planetes) ; promotion le 21/12 si D02–D04 passent avec Vénus et Mars plus justes que g64.
- 19/11 7 h 40 : vague 1 lancée ; 19/11 ≈ 8 h : tous les agents arrêtés par la limite d'usage hebdomadaire.
- 23/11 5 h 50 : directives de Marc (références visuelles, styles, vidéo, compteur) ; vague 1 relancée, S0 et S6 lancés.
- 23/11 ≈ 7 h 30 : limite de 5 h atteinte (remise à 10 h 40). Publiés : compteur et vidéo (S0), puis glaciers (S8, 10/10). 11 h 45 : reprise de S7, S3, S1 ; S6 et S8 au réveil suivant.
- 23/11 soir : publiés S7 passage 3, S6 passages 2 et 3, S8 passage 3. Limite de 5 h atteinte vers 18 h (remise 21 h 40). 22 h 20 : reprise S7b, S3, et S6 passage 4 (civilisations, N38–N39). S1 : run Phantom 45160564099 toujours en cours.
- 24/11 7 h 30 UTC : les réveils de la nuit ne se sont pas déclenchés (conversation inactive) ; reprise de S6 (passage 4), S3b, S1 (run Phantom en échec à 2 h 42) ; S7b attend son run 45271157024 ; maître de secours créé.
- 24/11 midi : publiés S6 passage 4 (civilisations) et S3b étape 1 (Terre 540 Ma → 0, 17/17). S1 : runs Phantom relancés (sklearn manquait). Retour de Marc 13 h 44 sur S6 (fond teinté + front lichen sous les points).
- 30/11 6 h 30 UTC : limite hebdomadaire levée ; le maître de la conversation reprend la main (le maître de secours avait pris la main à 1 h UTC). Retours de Marc : étiquettes des civilisations (24/11 19 h 59) et finesse de la Terre (30/11 7 h 30).
- 30/11 matin : publiés S6 passages 7–8 (32/32). Limite 5 h de 8 h 10 à 12 h 30 ; 12 h 45 reprise S6 (noms d'avant 1800), S3b (fidélité), S7b (D2, D5, R1, R3). S1 : disque à 2 165 ans simulés seulement, P09 en attente.
- 07/12 1 h UTC : maître de secours ; S7b, S3b, S1 relancés (fin vers 2 h 45, ÉTAT de main non mis à jour).
- 07/12 7 h UTC : maître de secours. Revérifiés : S3b 28/28 → **labo/terre publié** ; S7b 37/37 mais retenu
  par la revue d'usage (mer sur Belledonne à −5 Ma) ; S1 18/19 (P09). S7b, S3b, S1 relancés.
- 07/12 13 h UTC : maître de secours. **labo/soleil publié** (19/19 revérifiés). S6 passage 9 déjà en ligne.
  S3b sans commit depuis la relance de 7 h 30 ; S7b : R14 rouge, balayage 12 déposé à 8 h 18. Relancés : S7b, S3b, S2.
- 07/12 18 h 57 UTC : maître de secours (ligne d'en-tête seulement ; rien d'autre consigné).
- 08/12 1 h UTC : maître de secours. **labo/terre republié** (S3b, 31/31 revérifiés). S7b 43/43 revérifiés
  mais encore retenu par la revue d'usage (pas de Méditerranée à −12 Ma, mer qui saute, cadres resserrés
  sans relief lisible). S2 attend son run. Relancés : S7b, S3b, S2.
- 08/12 7 h UTC : maître de secours. Relancés S7b, S3b, S2. Publiés : **labo/planetes** (première mise en ligne,
  22/22), **labo/terre** (34/34, 540 Ma → 0), **labo/orogenese** (première mise en ligne, 51/51 après D-52 : R23 à
  −20 Ma sur la chaîne). Tout revérifié par le maître sur la page servie. Réponse à S3b sur C19 : contrôle inchangé, vue rapprochée posée hors des glaces.
- 14/12 1 h UTC : maître de secours (aucun maître depuis le 08/12 9 h 30). Relancés S7b, S3b, S1. Publiés :
  **labo/soleil** (21/21, sillons qui se creusent) et **labo/terre** (34/34, 1,8 Ga → aujourd'hui), revérifiés par le
  maître sur la page servie. S7b bloqué sur D4 (question à Marc). Prochain passage : S2 en priorité, puis S7b (avant-pays), S3b (avant 1,8 Ga).
- 14/12 5 h UTC : maître de secours. Relancés S2, S7b, S3b ; S7b et S3b arrêtés par la limite de 5 h (remise 5 h 50)
  avant leur rapport, travail poussé. Publié : **labo/planetes** (25/25 revérifiés par le maître sur la page servie,
  0c1a5a0). Prochain passage : S3b et S7b (finir la batterie), puis S2 (Théia c, ensemble 69–100).
