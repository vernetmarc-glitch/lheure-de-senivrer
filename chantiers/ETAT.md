Maître actif : 2026-11-30 01:00 UTC

# État des chantiers

*Tenu par le maître ; chaque agent met à jour sa propre section (étape, page, questions).*

Départ (19/11/2026, 7 h 40) : `bake.py --check` sur `main` : 399 passés, 15 en échec,
0 bloquant (anciens chantiers de la grille A→O, hors refonte). Carte en production :
81 contrôles de page sur `fond-de-carte`, tous verts au 19/11 4 h.

## S0 — Fondations
Étape : lancé le 23/11 (compteur commun, lecteur vidéo).

## S1 — Soleil
Étape : 6ᵉ passage (14/12, 1 h–2 h UTC). **21/21 contrôles verts** sur la page servie (19 anciens + P12, P13 ;
aucun seuil desserré). **Page publiable** (branche `chantier/soleil`, voir le dernier commit « ÉTAT » de la branche ;
page = commit `0ab26de`). Planche : `chantiers/planches/soleil-5.png` (12 instants ; rang 2 = le creusement).
Dernière page publiée : `main`, page de 58d7527 (07/12, 19/19).

- **Revue du maître du 07/12 → deux contrôles, écrits et montrés en échec d'abord (commit `fbe0bed`, 19/21)** :
  - **P12** — les sillons se creusent pendant la lecture : contraste anneau/sillon (profil azimutal déprojeté, en UA)
    autour des trois orbites (13,2 ; 32,3 ; 68,8 UA) < 2 à 0,3 Ma, ≥ 2 à 1 Ma, croissant à chaque pas
    (0,3 ; 0,42 ; 0,6 ; 0,8 ; 1 Ma). Échec sur la page publiée : disque absent à 0,3 Ma, puis figé (log C 0,77 → 0,81).
  - **P13** — pas de disque creux après l'effondrement (0,1 ; 0,2 ; 0,3 Ma) : vide central ≤ 15 UA, ≥ 50 % des pixels
    éclairés entre 15 et 100 UA. Échec sur la page publiée : vide de 124 UA, 2 % éclairés à 0,3 Ma.
- **Ce qui a changé** :
  - Le disque à planètes (FARGO3D) **relaie l'effondrement de 20 000 à 100 000 ans** (au lieu de 0,3 → 0,7 Ma) : le
    calcul d'effondrement se vide au centre dès ≈ 70 000 ans (< 50 UA : 1 360 points à 36 000 ans, 14 à 108 000 ans —
    viscosité numérique, puits de 10 UA). P13 : vide central 6 UA, 100 % éclairés aux trois âges.
  - **Fondu croisé entre les 10 instants du calcul** (0 → 79 910 ans, celui que la page montrait figé), étalés
    **linéairement en âge de 0,3 à 1 Ma** (sur le curseur logarithmique, le début, où les sillons s'ouvrent vite,
    reçoit autant de place que l'approfondissement lent). P12 : C = 0,88/0,90/0,93 à 0,3 Ma → 5,59/11,12/4,20 à 1 Ma,
    log C moyen −0,04 → 0,39 → 0,69 → 0,78 → 0,81. À 1 Ma l'image est exactement celle du 07/12 (P07, P09 inchangés).
  - Hypothèse signalée dans la note des sources : « sillons du calcul (80 000 ans) étalés de 0,3 à 1 Ma » — le calcul
    pose les planètes à leur masse finale (MassTaper ≈ 1 700 ans) ; de vraies planètes grossissent pendant des
    centaines de milliers d'années.
  - Récit : « Le jeune Soleil se contracte… » dès 100 000 ans ; « …des planètes encore enfouies grossissent et creusent
    leurs sillons… » de 0,33 Ma ; « Un million d'années. Les anneaux sont tracés, comme autour de la jeune étoile
    HL Tauri, du même âge. » de 0,95 Ma.
- **Données c4 → c8** : les étapes c5–c8 n'ont rien calculé de plus (journaux identiques, « Skipping ») ; les 20
  instants publiés vont toujours de 0 à 171 235 ans. Au-delà de 80 000 ans, contrastes de 1e7 à 1e10 dans Σ_poussière
  (filets plus minces que HL Tauri) : **rien ne justifie d'aller au-delà**, le stade de 80 000 ans reste l'état à 1 Ma.
- **Revue d'usage 390 × 844 (toucher émulé, dpr 2)** : ouverture (nuage lisible à 1,5 s, prête en 10,7 s sous rendu
  logiciel), toucher du curseur à 0,3 / 1 / 3 Ma (τ du disque 0 / 79 910 / 79 910 ans), zoom avant à 1 Ma, lecture de
  0,25 à 1,2 Ma (on voit les anneaux se dessiner ; compteur à 240 000–360 000 ans/s ; ≈ 3 s de lecture pour le
  creusement). **Aucune erreur JS.** P08 : 0,9 ms par image.
- **Connu, non corrigé** : à 0,1–0,3 Ma un petit vide noir de ≈ 8 UA entoure l'étoile — bord intérieur de la grille
  FARGO3D (8 UA), pas un objet physique ; il est sous le seuil de P13 (15 UA). À reprendre si le maître le juge gênant
  (étendre la grille vers 1 UA coûterait un nouveau calcul, pas de peinture).
- **Prochaine étape** : (1) le maître peut publier (21/21) ; (2) ralentir la lecture pendant le creusement (≈ 3 s
  aujourd'hui) si l'on veut qu'on le savoure — vitesse du curseur variable selon le récit, l'aiguille du compteur
  le montrera ; (3) bord intérieur du disque (ci-dessus).

### Passage du 07/12 (résumé)
P09 passé au vert par le calcul seul (140 orbites, 79 910 ans) ; instant du disque figé à 8,0e4 ans ; revue d'usage
390 × 844 ; D01 36,7 Mo. Planche `soleil-4.png`. Détails dans l'historique git de ce fichier.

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
