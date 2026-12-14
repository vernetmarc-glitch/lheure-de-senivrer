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
Étape (passage 2) : **10 contrôles sur 12 verts**, page pas encore publiable (C4, C5 :
segment Merdith seulement). Planche : `chantiers/planches/terre-2.png` (aujourd'hui,
66, 250, 540 Ma, 1 Ga, caméra automatique).

Fait au passage 2 :
- D-46 : C3 mesure le bloc continental (croûte > -200 m) : 96–100 % de 320 à 200 Ma, vert ;
  les terres émergées (71–82 %) restent affichées comme indicateur non bloquant.
- D-47 : frise à la vraie proportion (4,5 %), inchangée.
- Caméra automatique : le point subsolaire de juin, tourné d'au plus 30° vers le barycentre
  des continents (latitude bornée -20°/55°), suivi en douceur, libéré 8 s par le doigt.
  Nouveau contrôle C12 (≥ 60 % des terres visibles éclairées) : 95, 96, 97, 78, 96, 79 % à
  0, 66, 250, 540, 700 Ma et 1 Ga. (C12 a été écrit en même temps que la caméra : il n'a
  pas été montré en échec sur l'ancienne vue — il l'aurait été : 20 % à 1 Ga au premier essai.)
- Segment Merdith (1 Ga → 540 Ma) : cumul pondéré des morceaux (tampons flottants 32 bits
  quand le mélange flottant existe), poids continus (croûte qui naît, croûte qui s'enfonce
  en plateau à -200 m) : plus de bascule de visibilité ; empreinte des points corrigée près
  des pôles. C4 est rejoué 5 fois.

Ce qui reste rouge (tout dans le segment Merdith, que S3b remplacera, D-49) :
- C5 : 3,0 % de surface émergée perdue entre 540 et 540,5 Ma — le nuage Merdith, ramené
  au présent puis reporté à 540 Ma, a 2,7 % de terres de moins que le PaleoDEM de 540 Ma
  (pixels de terre qu'aucun pixel actuel n'atteint) ; vers 593 Ma ≈ 2,5 % (morceaux
  superposés qui changent de poids ensemble). Le segment PALEOMAP (540 → 0) passe.
- C4 : 4 passes sur 5 vertes (0,12–0,15 %), une à 0,47 % (vers 545 Ma) : même zone.

Question au maître : pour publier sans attendre S3b, appliquer C4 et C5 au seul segment
publié avec des reliefs (540 Ma → aujourd'hui) et afficher le segment 1 Ga → 540 Ma comme
« raccord provisoire » ? C'est restreindre un contrôle, donc à décider par Marc ;
recommandation : oui, S3b reprendra ce segment avec Cao et al. 2024.

Prochaine étape : S3b (Cao 2024, couche mince + FastScape) sur ce globe ; si l'on garde
Merdith d'ici là, combler les terres du PaleoDEM de 540 Ma non atteintes par le nuage.

## S3b — Terre en mécanique des roches (branche `chantier/terre-mecanique`)
**Passage 8 (14/12, 1 h UTC, maître de secours) : plage 1,8 Ga → aujourd'hui publiable, 34/34 sur
la page servie** (batterie complète, `"publie": 1800` dans le manifeste ; commit 8c7dd4a, journal
`controles/batterie-1412-1800.txt`, `dernier-resultat.json` ; C4 cinq passes 0,138 %, pire à
1 205 Ma). Montré en échec d'abord : `controles/echec-s3b-1412-avant.txt` (C19 650 Ma 17 %, C33
600 Ma 4,0 %, C34 1,6–1 Ga 17–21 %). Aucun seuil ni aucune mesure touchés. Planche
`chantiers/planches/terre-9.png` (1,6 / 1,4 / 1,2 / 1 Ga, 650 Ma en vue rapprochée à 2 km/point,
600 Ma, 540 Ma, aujourd'hui).

Ce qui marche (passage 8) :
- C34 (1600 1,3 %, 1400 0,5 %, 1200 0,4 %, 1000 1,0 % ; aujourd'hui 3,8 %) : diagnostic d'abord —
  les segments droits venaient surtout des bords de **date de naissance** des polygones de Cao
  (60 %), puis des bords de plaque et de croûte. `prepa/meca/bords.py` : chaque pixel de la
  première couche de points prend la croûte, la naissance et le relief mécanique du pixel décalé
  d'un champ fractal (fBm, H = 0,6, 40–1 000 km, 55 km par composante) ; la croûte seule suit la
  plaque de la source ; les points du PaleoDEM de 540 Ma gardent leur rotation PALEOMAP (et ne
  changent de plaque de Cao que si la paire existe déjà) : raccord de 540 Ma intact (C4, C5).
  Appelé par le workflow juste après `mecanique.py` (commit poussé en [skip ci] : données
  produites localement par le même script sur la sortie du run 48015568460 ; manifeste
  `segments.C.bords`). C18 reste dans la fourchette (900 Ma 1,176, 1600 Ma 1,180).
- C33 (600 Ma 1,9 %, seuil 2 %) : les hautes terres de 600 Ma sont la croûte de la mécanique
  plafonnée à 70 km (5 166 m, pas le PaleoDEM). Plafond doux dans la page (hypothèse, signalée
  dans le code) : au-dessus de 3 000 m, l'élévation de la mécanique tend vers 4 800 m (croûte
  inférieure qui flue au-delà de ≈ 60 km, Clark & Royden 2000 ; Tibet ≈ 5 km). C14 intact
  (panafricain 4 928 m, Grenville 4 267 m, Nuna 4 602 m).
- C19 (650 Ma 124 %) : réponse du maître appliquée — `terre.vueRapprochee` écarte les terres
  sous les glaces de l'époque (mêmes latitudes que le rendu, `glaces`/`glacesNord`) ; à 650 Ma
  elle se pose sur des terres libres de glace vers 8° de latitude. Règle uniforme, aussi
  aujourd'hui : la vue rapprochée d'aujourd'hui ne va plus sur le Groenland, sa référence passe
  de 8,9e-5 à 1,15e-4 ; 66 Ma est donc à 63 % (seuil 60 %), 445 Ma à 74 %.

Ce qui manque : marges minces (C33 600 Ma 1,9 % pour 2 % ; C19 66 Ma 63 % pour 60 %) ; à 600 Ma,
quelques bords droits du PaleoDEM de 540 Ma encore visibles (hors du domaine de C34) ; coutures
entre blocs de même âge à 1,55–1,45 Ga à revoir ; l'avant-1,8 Ga (Vaalbara, Ur, Kenorland,
Archéen) pas commencé.

Prochaine étape : le maître revérifie 8c7dd4a et publie labo/terre sur 1,8 Ga → aujourd'hui ;
ensuite l'avant-1,8 Ga (C17 : terres émergées < 15 % à 3,5, 3,0, 2,7 Ga).

**Passage 7 (08/12, maître de secours, 1 h 30 puis 7 h UTC).** Publié sur main : 454f204 (540 Ma →
aujourd'hui, 31/31).
**Plage 540 Ma → aujourd'hui : page publiable, 33/33 sur la page servie** (batterie complète,
C4 cinq passes 0,124 %, commit a689b6a, `controles/batterie-0812-540.txt`, `dernier-resultat.json`) ;
C34, ajouté ensuite, y est hors plage (vérifié seul). Plus belle et plus juste que 454f204 : terres
au jour (C32), côtes sans îlots clignotants, plateaux aux couleurs des sols, neige selon la latitude.
**Plage 1,8 Ga → aujourd'hui (essai local `"publie": 1800`) : 31/33 + C34 rouge, pas publiable**
(`controles/batterie-0812-essai1800-apres.txt`, `echec-usage-0812b-avant.txt`).
Planche `chantiers/planches/terre-8.png` (essai 1,8 Ga : 1,6 Ga, 1 Ga, 750, 600, 540, 250 Ma,
445 Ma à 2,3 km/point, aujourd'hui).

Ce qui marche (passage 7, tout dans la page ou les données, aucun seuil touché) :
- C4 (1,8 Ga) : raccord Cao → PALEOMAP refait (981839a). Longitude de référence refaite
  (`prepa/longitude.py`, mesures gardées dans `prepa/intermediaires/longitude-F.npy`,
  `--reprendre` refait le chemin sans navigateur) : chemin qui met au jour le plus de terres, chaque
  pas de 2,5° pénalisé de 0,05, lissé sur 40 Ma. Le premier chemin (≤ 1°/Ma, pénalité 0,004)
  faisait tourner le globe à 0,8°/Ma : les coutures fines glissaient d'un point par demi-Ma
  (fantômes 600 Ma 0,46 %). Puis anticrénelage : élévation lue en B-spline en vue d'ensemble, part
  de mer continue dans le couvert végétal (des forêts s'allumaient), côtes sur une empreinte de
  deux points (îlots de la plate-forme cimmérienne à 252,5 Ma), mer des pixels de côte jamais plus
  claire que celle de 150 m. Pire : 252,5 Ma 0,124–0,126 % (seuil 0,2).
- C32 vert (1600 Ma 86 % pour 89 % possibles ; 450 Ma 45/52). C20 vert (1600 Ma ΔE 6,3).
- C15 : l'empreinte de deux points mêlait turquoise et sable (côtes vertes 1,4 % à 500 Ma) ;
  corrigé par la mer de côte (0,5 %).
- Neige : limite climatique selon la latitude (Hermes 1955, Charlesworth 1957 : 4,8 km à
  l'équateur, 5,5 km vers 20–30°, 4,2 km à 40°, 2,8 à 50°), relevée de 1 200 m au cœur des
  plateaux secs (Tibet, Altiplano) ; surfaces des hauts plateaux aux couleurs des sols nus.
- Mécanique : vitesse de déformation, étalement et largeur des zones de déformation réglables
  (`MECA_EPS`, `MECA_KAPPA`, `MECA_LISSAGE`) ; hypsométrie au bilan.

Ce qui manque pour la plage 1,8 Ga :
- C33 (600 Ma 4,0 %) : ce ne sont plus des plateaux gris mais de la neige vraie sur des chaînes de
  5 à 7 km entre 35 et 48° S (juin = hiver austral), étroites (pourtour à 280 km : 300 m en
  médiane). La mécanique met 6–7 % des terres au-dessus de 4 500 m à 600 Ma (Terre actuelle
  ≈ 1,5 %) ; une partie vient du relief du PaleoDEM de 540 Ma porté en arrière (effacement
  540–640 Ma). Balayages (runs 48010413454, 48015568460, `journal-balayage.txt`) : EPS, KAPPA,
  LISSAGE 3–4°, H_MAX 65 n'y changent presque rien (6,7 → 3,7 % au mieux) et LISSAGE 3° casse C14
  (Grenville). Pistes : effacement du PaleoDEM plus court au-dessus de 4 km ; effondrement des
  racines sous convergence (DV_PORTE).
- C19 (650 Ma 17 %) : la caméra suit désormais les terres au jour ; à 650 Ma (début du Marinoen
  dans la page) les lieux de la vue rapprochée sont sous l'inlandsis, lisse à 2–20 km comme
  l'intérieur de l'Antarctique. Voir la question ci-dessous.
- C34 (nouveau, revue d'usage de ce passage) : à 1,6–1 Ga, trapèzes d'océan profond aux bords
  droits au milieu des continents (polygones de croûte de Cao) : 17–21 % des bords de croûte en
  segments droits de 500 km, aujourd'hui 3,8 % (seuil 2 fois aujourd'hui). Pour mémoire 250 Ma
  14 %, 540 Ma 9 % (bords lisses du PaleoDEM). Piste : bords de croûte déplacés d'un champ fractal
  porté par la croûte (comme les côtes, C18) dans `mecanique.py` ou dans la page.
- Coutures claires et droites entre blocs, visibles en lecture à 1,55–1,45 Ga (même cause).

Question au maître (C19, Marinoen) : pendant les glaciations « boule de neige », la terre est sous
un inlandsis dont la surface est lisse à 2–20 km (réaliste) ; C19 exige 60 % du relief
d'aujourd'hui « à toutes les époques » et passait à 650 Ma par hasard de caméra. Recommandation :
C19 mesure le relief des terres sans glace (lieux choisis hors des glaces de l'époque) ou prend
625 Ma au lieu de 650 Ma. C'est un changement de contrôle : décision du maître ou de Marc. En
attendant, la plage 1,8 Ga reste en essai.

Prochaine étape : le maître vérifie et publie a689b6a (540 Ma → aujourd'hui, 33/33 + C34 hors
plage) ; puis C34 (bords fractals), C33 (hautes terres de 600 Ma), réponse sur C19 ; puis
l'avant-1,8 Ga.

**Passage 6 (07/12 soir) : page publiable, commit 454f204, 31/31 contrôles verts** sur la page
servie, plage 540 Ma → aujourd'hui, batterie complète (C4 cinq passes : 0,147 %) :
`controles/dernier-resultat.json`, journal `controles/batterie-0712-soir.txt`. Planche
`chantiers/planches/terre-6.png` (540 Ma ouverture, 470 Ma, 445 Ma mer peu profonde à 2,2 km/point,
aujourd'hui, 300 Ma). Corrigé dans la page, aucun seuil ni définition touchés :
- C15 (470 Ma 1,1 %) : la profondeur B-spline de C29, tirée vers le haut par la terre voisine,
  donnait à toutes les côtes le turquoise de la mer la plus mince ; les points mêlés terre/mer
  viraient au vert-gris (a* ≈ -5, 100 % à moins de 2 texels d'une mer). La part de mer d'un point
  de côte reprend la profondeur de ses propres échantillons ; au large la B-spline reste (C29
  inchangé). 540/500/470 Ma : 0,4/0,8/0,8 %.
- C11 (60,2° pour 58,8°) : sur processeur graphique logiciel chargé (2 cœurs partagés), chaque
  image de lecture recalculait l'état (2–3 s) et l'aiguille, amortie à 50 ms par image, ne se
  posait pas avant la fin de l'attente. En lecture, un calcul d'état de plus de 100 ms n'est refait
  qu'une image sur deux en durée ; l'aiguille se pose en ≈ 7 s même chargé. Sans effet sur un
  appareil où le calcul tient dans une image.

**Passage 5 (07/12, maître de secours) : page publiable, commit 3c5ebe3, 28/28 contrôles verts**
sur la page servie, plage 540 Ma → aujourd'hui (`controles/dernier-resultat.json`). Planche
`chantiers/planches/terre-5.png` (540 Ma vue d'ouverture, 445 Ma, aujourd'hui, Bretagne à 1 km,
300 Ma, 300 Ma à 1 km, fonds marins de 66 Ma à 1 km). Meilleure que la page publiée le 24/11
(57fa02e, 17/17) : tout le passage 4 (retour de Marc du 30/11 : C18–C26) plus la revue du 07/12.

Passage 4 (30/11–01/12, section non tenue alors) : côtes fractales (C18), relief 2–20 km en vue
rapprochée (C19), sol nu aux couleurs des déserts actuels (C20), végétation Blue Marble (C21),
neige et glaces des glaciations (C22), frise et récits sans chevauchement (C23), vue rapprochée
stable qui suit la croûte en lecture (C24), compteur lisible sur la neige (C25), finesse de la
Terre réelle à ≈ 1 km par tuiles Blue Marble 500 m (C26, workflow `chantier-terre-fin.yml`).
Au relancement, 25/26 : C4 rouge (0,249 % vers 252,5 Ma).

Passage 5 (revue d'usage sur téléphone 390 × 844), montré en échec d'abord
(`controles/echec-usage-0712-avant.txt`) :
- C4 : le scintillement venait des couleurs de surface (textures de 0,25°, sans pyramide, plus
  fines qu'un point du globe) → pyramides et niveau de détail fixé par l'échelle de la vue : 0,136 %.
- C27 (nouveau) : éventails de rayons sur la croûte aujourd'hui polaire (Antarctique, Groenland :
  patchwork équirectangulaire étiré près du pôle), très visibles sur la vue d'ouverture à 540 Ma →
  patchwork relu dans un repère tourné au-delà de 42° (`prepa/sols.py`) : alignement +0,14 → -0,03.
- C28 (nouveau) : en vue rapprochée du passé, fonds marins et côtes en carreaux de la grille,
  coutures de plaques en marches d'escalier → relief lu en un lieu déplacé d'un champ fractal porté
  par le globe (≈ 150 km, ≈ 10 km d'écart type), choix des texels de couleur décalé (≈ 60 km) ;
  nul aujourd'hui (photographie réelle intacte). 66 Ma : 0,346 → 0,173 (seuil 0,27).

Ces trois défauts de la revue du 07/12 (carreaux pâles à 445 Ma, fenêtres rouges répétées,
brume des verts) sont devenus C29, C30, C31 (95f37f4) ; revue d'usage du maître sur 95f37f4 :
propres. Reflet du Soleil sur la mer à 540/445 Ma : jugé juste, gardé.

Étape 2 (1,8 Ga → 540 Ma, mécanique des roches) : construite, **pas encore publiable**.
- Workflow `chantier-terre-mecanique.yml` : Cao et al. 2024 (Zenodo 13628813) lu par
  pyGPlates, topologies résolues tous les 2 Ma (19 min, en cache) ; mécanique (2 min) :
  couche mince pondérée par la croûte (couplage 0,05 des marges actives), isostasie d'Airy,
  érosion FastScape réécrite sur HEALPix (la roue pip de fastscapelib n'a pas HEALPix),
  racines relaxées en 80 Ma (hypothèse), épaisseur 20–75 km. Diagnostic :
  `donnees/diagnostic-mecanique.json` (> 2 000 m : 1,9 Mkm² à 1,6 Ga, 10,5 à 1 Ga, 18,8 à 600 Ma).
- Page : segment C (nuage de points, relief mécanique interpolé par morceau de croûte,
  raccord Cao → PALEOMAP de 620 à 540 Ma). Activé par `"publie": 1800` dans le manifeste.
- Essai à 1,8 Ga (`controles/essai-plage-1800.txt`) : 13/17. Rouges : C4 fantômes 0,15–0,48 %
  vers 575 Ma (raccord des rotations) ; C5 saut de 7,4 % vers 1 788,5 Ma (naissance de
  croûte au début du modèle) ; C13 Rodinia 58 % (Nuna 80 % : vert) ; C14 Grenville monte à
  4 749 m mais ne s'abaisse que de 615 m en 150 Ma (seuil 800).
- Relevé du 07/12 soir (essai local `publie: 1800`, non poussé ; page 454f204) : **C5 vert**
  (0,94 %, le saut de 1 788,5 Ma a disparu depuis l'essai) ; **C4 toujours rouge** : 0,396 % à
  575 Ma (5 passes identiques). Profil des fantômes (vue lon 10°, lat 15°) : 552 Ma 0,16 %,
  565 0,29 %, 575 0,40 %, 600 0,75 %, 620 0,49 %, 640 0,07 %, 660 0,46 %, 680 0,11 %, 700 et
  720 0,02 % : confinés à la fenêtre du raccord des rotations Cao → PALEOMAP (540–700 Ma), où la
  rotation médiane des morceaux monte à 0,7–1,5°/Ma (0,39 à 541 Ma, 0,23 à 701 Ma). Les points
  isolés sont dans les intérieurs : les couleurs, lues à la position actuelle moyennée des points
  déposés, scintillent quand les morceaux glissent vite sur la grille. Essai écarté : donner la
  position actuelle au point le plus proche (poids k⁸) aggrave (575 : 0,58 %, 600 : 0,96 %).
  Pistes : raccord étalé sur 260 Ma (vitesse du raccord ÷ 1,6 au pic, ÷ 3,5 à 575 Ma ;
  `RACCORD` et `t <= 750` dans `prepa/meca/mecanique.py`, workflow ≈ 30 min) ; ou retirer du
  raccord sa part commune (rotation d'ensemble ajustée sur les terres) et n'étaler que le reste.
- Avant 1,8 Ga (Vaalbara, Ur, Kenorland, Archéen immergé) : pas commencé ; frise « à venir ».
- Planche `chantiers/planches/terre-3.png` : page en essai à 1,8 Ga (2,7 Ga montre la borne
  1,8 Ga) ; les continents protérozoïques, au limbe et sans relief lisible, ne sont pas
  encore beaux.

Prochaine étape : publier 454f204 (labo/terre, 31/31) ; puis l'étape 2 : C4 (raccord 700–540 Ma, pistes ci-dessus), Rodinia
(croûte immergée qui coupe le bloc : épaisseur initiale, croûte juvénile), relaxation un
peu plus rapide pour Grenville ; puis la caméra et le relief lisible ; puis l'avant-1,8 Ga.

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
