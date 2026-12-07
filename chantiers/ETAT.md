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
Étape (07/12, 15 h UTC, passage 7 en cours) : publication **retenue** (revue d'usage du maître, 7 h : mer sur
Belledonne à −5 Ma). Page servie **39/42** : rouges R14, R17 (données : le paquet publié est encore celui du
balayage 11) et R18 corrigé depuis (à revérifier en fin de passage). Balayage 14 en cours sur les machines GitHub.
- Contrôles nouveaux (montrés en échec, puis corrigés quand c'est la page) :
  - R14 (passage 6) chaîne émergée de −12 Ma à aujourd'hui (massifs externes, zone interne, sud-est de Grenoble).
  - R16 lecture du compteur (« temps arrêté ») et échelle de la carte lisibles sur relief clair (2,29 → 6,44) : liseré.
  - R17 chaînes subalpines (Chartreuse, Vercors, Bauges, Dévoluy) et sud/sud-ouest de Grenoble émergés depuis
    −6 Ma — le « bras de mer au sud de Grenoble » à −2,7 Ma vu par le maître, que R14 (sud-est) ne voyait pas.
  - R18 coupe bornée par sa surface calculée (1 470 px de roche dressée au-dessus, 100–300 px d'air dessous → 0).
  - R2 (rouge depuis l'ancre mobile) : une étiquette qu'on cache, si sa place d'avant tombe sur une ville, s'efface
    d'un coup au lieu d'un fondu. Vert.
- Physique : `apport_m_an` (apport axial, Molasse et Pô) commence à −34 Ma (`apport_debut_ma`) : appliqué dès −84 Ma
  (balayage 12) il comblait la Téthys et la « fermait » vers −55 à −70 Ma. Balayage 13 (48 coupes) : fermetures
  −30 à −41 Ma ; meilleure combinaison (H55b Argentera, S13Ag162 Grenoble, S13Bg162 Valais) R14 vert (chaîne ≥ 261 m,
  sud-est ≥ 90 m) mais R17 rouge (Vercors −33 m, sud de Grenoble −150 m à −5/−4 Ma) et D5 (sommet 6 804 m).
  Nouveau levier, `plaine_europe_m` (balayage 14) : après la fin de la Molasse marine (≈ 14 Ma), l'apport comble
  l'avant-pays européen (côté européen du Briançonnais) jusqu'au niveau de base du fleuve axial (300 m), pas
  jusqu'à la mer ; hypothèse signalée sur la page.
- Ce qui manque / connu : R4 à tout instant (sillons côté Adria) ; physique fragile à 10 km (l'avant-pays proche
  monte et descend de 1 à 2 km d'un million d'années à l'autre selon la graine) ; pas encore la 3D.
- Prochaine étape : relever le balayage 14 (`choisir.py`, R14 et R17 inclus), assembler, page servie verte, planche 4.
- Planche : `chantiers/planches/orogenese-3.png` (la 4 viendra avec le paquet vert).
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
