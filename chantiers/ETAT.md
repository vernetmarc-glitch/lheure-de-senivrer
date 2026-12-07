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
Étape (07/12, 21 h UTC, fin du passage 8) : **page servie 43/43, publiable** (commit indiqué dans le rapport au
maître et dans le journal de la branche : « paquet du balayage 15 … page servie 43/43 »). Planche
`chantiers/planches/orogenese-4.png`.
- Balayage 14 relevé (`choisir.py`, R14 et R17 inclus) : aucune combinaison verte (balayages 12 à 14 : 965
  combinaisons, meilleures 11/13, R17 rouge partout : Vercors −60 m, sud de Grenoble −149 m). Sur 11 réalisations de
  Grenoble–Turin, 7 avaient un avant-pays proche à −1 à −9 km : le panneau européen tirait encore.
- Levier physique suivant (balayage 15, hypothèse signalée sur la page) : **second détachement du panneau européen
  sous les Alpes occidentales à −10 Ma** (`rupture2_ma`, `rupture2_prof_km` 80, `rupture2_marge_km` 50 dans
  `geodyn.py` : toute lithosphère plongeante à l'est du Briançonnais − 50 km cesse de tirer dès 80 km ; Lippitsch et
  al. 2003, Fox et al. 2015). Coupes Grenoble–Turin et Argentera–Ligurie, physiques B et C, 6 graines : 21/24 calculs
  aboutis ; la physique B donne 2 Grenoble–Turin entièrement émergées (S15Bg195, S15Bg250).
- Choix (`choisir.py S14 S15`) : 576 combinaisons après le tri, 16 à 13/13 ; retenue Argentera S14Cg173,
  Grenoble–Turin S15Bg250, Valais S14Dg184, Grisons S14Cg162 (Téthys fermée à −32 Ma ; villes d'aujourd'hui les moins
  loin du réel). R14 : minimum Belledonne 627 m, Viso 171 m, sud-est 238 m ; R17 : Vercors 872 m, sud 521 m.
- Contrôles du passage : R18 corrigé (le filet du haut de la coupe, porté par le canevas, était lu comme roche par la
  capture arrondie : porté par le panneau, 3 px de nuit) ; **R19 nouveau** (revue d'usage en lecture : « Valais » sous
  la lecture du compteur, « Restes de l'océan » coupé par le bord) montré en échec (18 fautes) puis vert ; **R10
  adapté** : le cadre resserré de −6 et −4 Ma n'a plus de rivage, le rivage est mesuré au même grossissement (≤ 405 km)
  en zoomant à la molette sur la côte de −10 et −8 Ma, même seuil 0,5 km (0,06 et 0,02 km). À relire par le maître.
- Revue d'usage (390 × 844, −84, −35, −12, −8, −5, −2,7, −1 Ma, aujourd'hui, coupe) : chaîne et subalpins émergés,
  noms lisibles et entiers. Vu, non bloquant : à −2,7 Ma le cadre resserré est un beige presque uni (peu de relief
  lisible) ; noms de villes parfois au ras du bord droit ; Lyon dans un golfe à −8 Ma.
- Ce qui manque / connu : la carte est encore chaotique d'un instant à l'autre (98 % de mer à −45 Ma, 0,3 % à −12 Ma,
  14 % à −10 Ma ; pas de Méditerranée au sud de la carte aujourd'hui, invisible car le cadre est alors resserré sur
  Grenoble) ; villes du modèle trop hautes avant le raccord au réel (Grenoble 2 147 m à −2 Ma) ; R4 à tout instant ;
  pas encore la 3D.
- Prochaine étape : publication par le maître ; puis un contrôle des altitudes des villes et de l'avant-pays aux
  instants intermédiaires (−2 Ma) et de la stabilité de la mer d'un instant à l'autre, et un balayage pour les tenir.
- Question au maître : aucune (R10 adapté sans changer de seuil : à confirmer à la relecture).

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
