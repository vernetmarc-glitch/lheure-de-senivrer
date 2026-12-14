Maître actif : 2026-12-07 12:57 UTC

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

## S2 — Planètes et Lune
Étape (14/12, ≈ 5 h 30 UTC, agent S2, passage 3) : page `labo/planetes` **25/25 contrôles verts sur la page servie**
(serveur local, branche `chantier/planetes`) ; **prête à publier**, meilleure que la version en ligne (12eb137).
Planche `chantiers/planches/planetes-3.png`.
- Données : `donnees/accretion.*` est toujours **g64** (l'étape 3 du run 47962387406 l'a seulement prolongé de 33,9 à
  36,0 Ma : Terre 0,971 M⊕ à 1,061 UA, mêmes corps, même Théia) ; batterie refaite dessus : 22/22 avant ce passage.
- Ensemble 37–68 exploité (bilan `sim/ensemble/bilan.txt`) : **aucun autre calcul ne passe** (Terre 0,9–1,1 M⊕ à
  0,85–1,15 UA, ménage ≥ 80 %) ; les Vénus proches des vraies (g54 : 0,96 M⊕ à 0,74 UA ; g63) viennent de calculs
  arrêtés à 12–16 Ma avec la ceinture pleine. Donc rien de nouveau à nommer : seuls Terre et Théia sont nommées.
- Revue d'usage sur téléphone 390 × 844 (film joué, arrêts à 15 Ma, 35 Ma, 4,41 Ga, aujourd'hui) → trois contrôles,
  montrés en échec (22/25, 9bbd085) puis corrigés : **P16** les nombres du récit sont ceux de la page tant qu'il reste
  à l'écran (« Il ne reste que sept planètes rocheuses » à côté de « 6 mondes rocheux » ; « dix-huit heures et
  demie » à côté de « 18 h 41 » → « quelques planètes », « dix-huit heures trois quarts » tiré du modèle) ;
  **P17** les lectures courtes tiennent sur une ligne (« 31,4 rayons de la / Terre » → « 31 rayons terrestres »,
  « 1 UA — 150 millions de km ») ; **P18** la Terre et la Lune se voient pendant tout le chapitre de la Lune (Terre
  presque noire à 4,41 Ga → croûte éclairée, luminance ≥ 0,34).
- Finition : cadre de l'impact serré au contact (5 R⊕), qui s'ouvre avec le bras (9 R⊕ à 3,5 h).
- Défaut vu, pas encore corrigé sur la page : le codage SPH publié coupait 1,5 % des particules (99,5e centile) :
  Théia tronquée à −40 min, bout du bras à bord droit. Assembleur corrigé (boîte jusqu'à 20 R⊕) ; **variante c
  refaite**, run 49217494526 (≈ 5 h 30, dépôt dans `sim/theia/sorties/c`, sans promotion).
- **Nouvel ensemble d'accrétion** graines 69–100 (modèle de l'anneau), run 49216465774 (3 × 5 h 20, dépôts dans
  `sim/ensemble-69-100/`, **sans promotion** dans `donnees/`) : pour une Vénus et un Mars plus proches des vrais.
Prochaine étape : le maître revérifie 25/25 et publie ; après le run 49217494526, `python3
app/public/labo/planetes/sim/promouvoir_theia.py c`, rejouer la batterie (P02, P10, P13 dépendent du calcul) et
regarder qu'aucun bord droit ne reste ; après le run 49216465774 (≈ 21 h UTC), si un calcul passe D02–D04 avec une
Vénus et un Mars plus justes, le promouvoir à la main, batterie complète, puis nommer Vénus/Mars.

## S3 — Terre, continents
Étape : passage 2 (23/11) ; la suite est S3b, même page.

## S3b — Terre en mécanique des roches (`chantier/terre-mecanique`)
**Publié le 07/12 (maître de secours)** : labo/terre, 540 Ma → aujourd'hui, 28/28 contrôles revérifiés
par le maître sur la page servie (46ada17) ; planche terre-5. Remplace la publication du 24/11 (17/17).
Prochaine étape (relancé le 07/12 7 h 30) : étape 2, 1,8 Ga → 540 Ma (13/17 à l'essai) ; défauts vus à la
revue d'usage du 07/12 à transformer en contrôles (carreaux pâles des mers peu profondes à 445 Ma, fenêtres
rouges répétées du patchwork des sols, brume des verts en vue rapprochée).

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
Étape (07/12) : page servie 37/37, revérifiée par le maître. **Publication retenue par la revue d'usage
du maître (07/12, 7 h UTC)** : dans le cadre resserré, à −5 Ma, de la mer à −843 m et −704 m à 35–70 km
à l'est et au nord-est de Grenoble (Belledonne, Beaufortain) — les Alpes occidentales internes et les massifs
cristallins externes sont émergés depuis l'Oligocène ; à −2,7 Ma, encore un bras de mer au sud de Grenoble.
Aucun contrôle ne le voit (R9 ne sonde que Grenoble et Lyon). Noms des villes blancs sur relief clair
(beige) peu lisibles à −2,7 Ma. → Deux contrôles à écrire, montrés en échec, puis la correction (relancé le
07/12 7 h 30).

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
