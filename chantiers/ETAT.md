Maître actif : 2026-12-08 00:57 UTC

# État des chantiers

*Tenu par le maître ; chaque agent met à jour sa propre section (étape, page, questions).*

Départ (19/11/2026, 7 h 40) : `bake.py --check` sur `main` : 399 passés, 15 en échec,
0 bloquant (anciens chantiers de la grille A→O, hors refonte). Carte en production :
81 contrôles de page sur `fond-de-carte`, tous verts au 19/11 4 h.

## S0 — Fondations
Étape : lancé le 23/11 (compteur commun, lecteur vidéo).

## S1 — Soleil
**Publié le 07/12, 13 h UTC (maître de secours)** : labo/soleil, 19/19 contrôles revérifiés par le maître sur
la page servie depuis `main` (branche 58d7527, données du disque C à l'étape c3 ; instant du disque figé à
8,0e4 ans simulés, P09 : 3 anneaux). Planches `soleil-4.png` et `soleil-revue-maitre-0712.png` (revue d'usage
390 × 844 : ouverture, 0,3 / 1 / 3 Ma, zoom, lecture ; aucune erreur JS).
Run 47732188653 (étapes c4–c8) toujours en cours : annulation refusée au bac à sable ; sans effet sur la page
publiée (il ne dépose que sur la branche). Prochaine étape : animer le creusement des sillons (fondu croisé
entre instants 0 → 80 000 ans) ; à 0,3 Ma, transition effondrement → disque encore creuse (anneau de points
épars autour d'un vide).

## S2 — Planètes et Lune (`chantier/planetes`)
Étape (07/12, 20 h UTC) : page labo/planetes 14/18 sur la page servie ; les 4 rouges (D02, D03, D04, P08)
attendent l'accrétion REBOUND retenue (run 47900938837, étape 2 : e2 (b) et (c) encore en cours à 1 h UTC le
08/12, a et d finis). Théia SPH (variante c) sur la page. Planche planetes-1. Détail dans la section de la branche.

## S3 — Terre, continents
Étape : passage 2 (23/11) ; la suite est S3b, même page.

## S3b — Terre en mécanique des roches (`chantier/terre-mecanique`)
**Publié le 08/12, 1 h 30 UTC (maître de secours)** : labo/terre, 540 Ma → aujourd'hui, **31/31 contrôles
revérifiés par le maître** sur la page servie (454f204 ; C4 cinq passes 0,147 %). Ajoute C29–C31 (carreaux
pâles des mers peu profondes, fenêtres rouges répétées, brume des verts) et C15/C11 remis au vert. Planches
`terre-6.png` et `terre-revue-maitre-0812.png` (revue d'usage 390 × 844 : ouverture, 500, 300, 66 Ma,
aujourd'hui, zoom et glisser, 250 Ma zoomé, lecture ; aucune erreur JS).
Prochaine étape : étape 2, 1,8 Ga → 540 Ma : C4 (fantômes du raccord Cao → PALEOMAP 540–700 Ma, pistes dans
la section de la branche), Rodinia (C13 58 %), Grenville (C14) ; puis caméra et relief lisible ; puis avant 1,8 Ga.

## S4 — Climat et glaces
Étape : attend S3.

## S5 — Vie
Étape : attend S4.

## S6 — Humanité
Passage 9 publié (34/34, noms d'avant 1800 francisés ; dossier identique sur `main` et la branche, constaté le
07/12). Question ouverte de l'agent : HYDE 3.3 inaccessible (page anti-robots d'Utrecht) ; HYDE 3.2.1 gardé,
rien ne bloque. Prochaine étape : jonction avec le globe de S3.

## S7 — Alpes
Étape : passage 3 publié (23/11).

## S7b — Orogenèse géodynamique (`chantier/orogenese`)
Étape (08/12, 1 h 30 UTC) : page servie **43/43 revérifiée par le maître** (4745782, balayage 15). R10 adapté
(rivage mesuré au même grossissement sur la côte de −10/−8 Ma, même seuil) : accepté, ce n'est pas un
desserrement. La mer sur Belledonne de −5 Ma a disparu (R14, R17). **Publication encore retenue par la revue
d'usage du maître** (planche `orogenese-revue-maitre-0812.png`) :
1. À −12 Ma (cadre de 800 km), presque toute la carte est émergée : **Nice à l'intérieur des terres, pas de
   Méditerranée au sud** (le bassin liguro-provençal est ouvert depuis ≈ 20 Ma), plaine du Pô émergée autour de
   Milan (golfe marin du Pô jusqu'au Pliocène–Pléistocène ancien), un petit lac bleu isolé. Faux à l'œil.
2. La mer saute d'un instant à l'autre (98 % à −45 Ma, 0,3 % à −12, 14 % à −10 Ma) : visible en lecture.
3. Dans les cadres resserrés (−20 Ma zoomé, −5, −2,7 Ma), un beige presque uni à rayures pâles parallèles et
   traînées roses : ni beau ni lisible comme relief (pas d'ombrage de vallées) ; à −20 Ma zoomé, une tache
   bleue elliptique isolée.
→ Contrôles à écrire, montrés en échec, puis la correction : mer liguro-provençale au sud de Nice de −20 Ma à
aujourd'hui (et Nice sur la côte) ; golfe du Pô marin aux instants où la littérature le place (citer la source) ;
part de mer sans saut > 5 points entre deux instants de 0,5 Ma hors événement signalé ; relief lisible dans le
cadre resserré (énergie de l'ombrage 2–20 km comparable au relief réel de S7, comme C19 de S3b).
Ensuite : altitudes des villes aux instants intermédiaires (Grenoble 2 147 m à −2 Ma).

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
