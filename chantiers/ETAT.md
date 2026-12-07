Maître actif : 2026-11-30 01:00 UTC

# État des chantiers

*Tenu par le maître ; chaque agent met à jour sa propre section (étape, page, questions).*

Départ (19/11/2026, 7 h 40) : `bake.py --check` sur `main` : 399 passés, 15 en échec,
0 bloquant (anciens chantiers de la grille A→O, hors refonte). Carte en production :
81 contrôles de page sur `fond-de-carte`, tous verts au 19/11 4 h.

## S0 — Fondations
Étape : lancé le 23/11 (compteur commun, lecteur vidéo).

## S1 — Soleil
Étape : interrompu le 19/11 (limite d'usage), relancé le 23/11 avec les directives du jour.

## S2 — Planètes et Lune
Étape : à lancer (vague 2).

## S3 — Terre, continents
Étape : données préparées par workflow (19/11) ; relancé le 23/11.

## S4 — Climat et glaces
Étape : attend S3.

## S5 — Vie
Étape : attend S4.

## S6 — Humanité
Étape : lancé le 23/11 (globe de nuit autonome, HYDE 3.3, Black Marble).

## S7 — Alpes
Étape : relief réel et simulation recalculés par workflow (19/11) ; relancé le 23/11.

## S7b — Orogenèse géodynamique
Étape (07/12, 2 h 45 UTC, fin du passage 6) : **page labo servie 37/37 contrôles verts** sur la branche
`chantier/orogenese`, prête à être relue et publiée par le maître. Aucun run en cours.
- Code : `sim/geodyn.py` (2D maison, proposition S7b-1), quatre coupes raccordées en plan (`sim/carte.py`).
  Nouveau : `sim/choisir.py` (assemble la carte en mémoire pour chaque combinaison d'une réalisation par coupe
  et lui applique les contrôles de données de la page : D1–D5b, D8, D9, R1, R4, R9, avec un tri préalable par
  les villes) et `sim/assembler.py` (copie le choix de `sim/choix.json` dans `calculs/`, puis `carte.py`).
  Option physique `kd_mer` : transport des sédiments sous la mer (diffusion implicite, 200 m²/an, Yuan et al. 2019).
- Balayages : 9 et 10 relevés (une seule coupe Grenoble–Turin, S10k70g85, gardait Grenoble et Lyon à terre ;
  meilleure combinaison 10/11). Balayage 11 (32 coupes, `kd_mer`, graines 96–129, run 47729341934, 31 finies) :
  8 combinaisons à 11/11. Retenue : Argentera S11k70g129, Grenoble–Turin S10k70g85, Valais S11k70g107,
  Grisons S10k70g52 — Téthys fermée à −31 Ma, moyenne miocène 2 227 m, sommet miocène 6 117 m, Lyon 667 m,
  Grenoble 987 m, Zurich 483 m aujourd'hui ; Grenoble à terre à −6, −4, −2 Ma.
- Revue d'usage du 07/12 (390 × 844), montrées en échec puis corrigées : R11 maille de 4 km visible à l'arrêt
  dans le cadre resserré (rapport 1,43 → 1,03 ; carte lissée par B-spline cubique à l'arrêt, bilinéaire en
  lecture) ; R12 « Bientôt les glaciers » affiché aujourd'hui (deux textes de fin : glaciations, aujourd'hui) ;
  R13 « Briançonnais » et « Téthys » l'un sur l'autre de −45 à −36 Ma (étiquettes posées par aire décroissante).
  Carte : fondu doux aux bouts des traces (coupure franche à ±230 km supprimée).
- Ce qui manque / connu :
  - R4 n'est mesuré qu'à −60, −30 et 0 Ma ; à tout instant, 10 instants dépassent (P99 jusqu'à 480 m, entre −46
    et −22 Ma) : sillons rectilignes où les traces convergent côté Adria et au-delà des bouts de l'arc (visible à
    −15 Ma au sud de Turin). Le corriger en limitant l'exactitude des traces côté Adria casse D8 (P90 > 300 m).
    Piste : coupes supplémentaires aux deux bouts (Ligurie, Tauern) ou traces suivant l'arc.
  - Physique fragile à 10 km : selon la graine, l'avant-pays européen s'enfonce jusqu'à −20 km (toute la colonne
    descend, perte lente de marqueurs 120 k → 113 k) ; la sélection écarte ces tirages, la cause reste à instruire
    (bilan de masse aux bords, surface suivie contre matière).
  - Coupe affichée en mailles de 5 km, quelques cases isolées au-dessus de la surface ; pas encore la 3D.
- Prochaine étape : instruire l'enfoncement d'ensemble (bilan de masse) ; coupes aux bouts de l'arc ; R4 à tout
  instant comme contrôle quand il pourra passer.
- Planche : `chantiers/planches/orogenese-3.png` (page servie à −60, −35, −24, −15, −5 Ma et aujourd'hui ; coupes).
- Question au maître : aucune.

## S8 — Glaciers
Étape : données Seguinot 2018 préparées, contrôles écrits (0/8 sur page vide) ; relancé le 23/11.

## Questions au maître
(aucune)

## Journal du maître
- 19/11 7 h 40 : vague 1 lancée ; 19/11 ≈ 8 h : tous les agents arrêtés par la limite d'usage hebdomadaire.
- 23/11 5 h 50 : directives de Marc (références visuelles, styles, vidéo, compteur) ; vague 1 relancée, S0 et S6 lancés.
- 23/11 ≈ 7 h 30 : limite de 5 h atteinte (remise à 10 h 40). Publiés : compteur et vidéo (S0), puis glaciers (S8, 10/10). 11 h 45 : reprise de S7, S3, S1 ; S6 et S8 au réveil suivant.
- 23/11 soir : publiés S7 passage 3, S6 passages 2 et 3, S8 passage 3. Limite de 5 h atteinte vers 18 h (remise 21 h 40). 22 h 20 : reprise S7b, S3, et S6 passage 4 (civilisations, N38–N39). S1 : run Phantom 45160564099 toujours en cours.
- 24/11 7 h 30 UTC : les réveils de la nuit ne se sont pas déclenchés (conversation inactive) ; reprise de S6 (passage 4), S3b, S1 (run Phantom en échec à 2 h 42) ; S7b attend son run 45271157024 ; maître de secours créé.
- 24/11 midi : publiés S6 passage 4 (civilisations) et S3b étape 1 (Terre 540 Ma → 0, 17/17). S1 : runs Phantom relancés (sklearn manquait). Retour de Marc 13 h 44 sur S6 (fond teinté + front lichen sous les points).
