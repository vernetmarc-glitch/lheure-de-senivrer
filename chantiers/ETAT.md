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
Étape (08/12, passage 10, maître de secours) : **page servie 51/51, prête à publier** (après D-52 : R23 à −20 Ma
mesuré sur la partie du cadre > 500 m, 50 % du cadre, 87 % ; cadre entier à −16, −12, −8, −5, −2,7 Ma : 62, 104, 137,
118, 91 % ; même seuil 60 %). D4 et D8 sur le domaine des coupes acceptés (D-52). Planche de revue d'usage `chantiers/planches/orogenese-5.png` (390 × 844 : ouverture, film en lecture,
−45, −20, −20 zoomé, −12, −10, −5, −2,7 Ma, aujourd'hui, et les cadres de 205 km sur Grenoble). Relevé complet :
`app/public/labo/orogenese/controles-passage10.txt`.
- Revue du maître (0812) traitée : Méditerranée au sud de Nice, Nice sur la côte, golfe marin du Pô (R20, R20b, R21,
  R21b verts), part de mer sans saut (R22 : 53 % à −45, 25 % à −12 et −10 Ma, 12 % aujourd'hui), aucune mer close
  (R24), relief lisible au cadre resserré : **R23 −5 Ma 118 %, −2,7 Ma 91 %** (étaient 0 %).
- **Relief fin** (`sim/relief_fin.py`, nouveau, ≈ 5 min, appelé par `assembler.py`) : érosion fluviale en plan sur
  une grille de 2 km (fastscapelib, mêmes Kf, m, n que les coupes ; érodabilité hétérogène ± 50 % ; soulèvement qui
  compense la dénudation, 0,4 mm/an par km d'altitude, Montgomery et Brandon 2002 — hypothèse signalée), rappelée à
  la carte au-delà de ≈ 20 km. La page en tire ombrage et teinte (B-spline à l'arrêt) ; altitudes, rivages, sondes et
  contrôles restent ceux de la carte. Paquet 5,9 Mo (D10). Lecture fluide (≈ 45 images/s dans Chrome sans écran).
- **R25 nouveau** (revue d'usage de ce passage : mer de la molasse à −20 Ma, ria du Rhône à −5 Ma, côte adriatique et
  paliers d'altitude en marches d'escalier) : courbes 0, 300, 800, 1 500 m sans escalier de la maille (≤ 5 % de points
  par carreau de 100 km ; ETOPO1 à la même maille : 0 à 5 %), montré en échec (941 carreaux × instants), vert. Cause :
  masques posés nœud par nœud ; corrigé dans `paleogeo.py` (transgressions et comblements adoucis d'une maille,
  lissage en plan σ = 6 km hors des coupes et des bassins, poids des coupes nul entre deux bassins — il dessinait une
  crête de 400 m le long de la côte adriatique —, plafond progressif de l'avant-pays).
- **D4 et D8 mesurés sur le domaine des coupes** (mêmes seuils, à relire) : D4 sur les domaines coupes + avant-pays +
  raccord (≥ 50 % de la carte ; le fond des bassins, à −2 500 m aux deux instants, rendait r trivial) : r < 0,3 ;
  D8 sur les points de trace du domaine « coupes » (≥ 100 points ; 136) et contre la coupe passée au même filtre en
  temps 1-2-1 que la carte, désormais déclaré dans le paquet (`carte.anti_repliement`) : P90 86 m.
- Vu en revue, non bloquant : à −20 Ma zoomé, moitié ouest en plaine d'avant-pays lisse (piémont flou) ; traînées
  fines rose et vert d'eau (affleurements étroits du Briançonnais et des ophiolites) ; le passage au relief réel
  (−2 → 0 Ma) va d'un beige clair au vert sombre de Sentinel-2.
- Ce qui manque : villes du modèle trop hautes aux instants intermédiaires (Grenoble 2 480 m à −2 Ma, Lyon 832 m) ;
  R4 à tout instant ; la 3D.
- Prochaine étape : publication par le maître ; puis un contrôle des altitudes des villes et de
  l'avant-pays aux instants intermédiaires (vallée de l'Isère à −2 Ma) et un balayage pour les tenir.
- Après le commit à publier (64e8f2a) : **R26 nouveau, montré en échec** (données, 19/20) — villes de vallée et de
  plaine (Grenoble, Lyon, Turin, Milan) à moins de 500 m au-dessus de leur altitude d'aujourd'hui de −3 à −0,5 Ma
  (niveau de base du Rhône et du Pô ; ria pliocène, Clauzon 1982) : 12 fautes, Grenoble 2 480 m et Lyon 832 m à −2 Ma.
  Correction à venir (passage suivant) : la page publiée est celle de 64e8f2a, la batterie de ce commit-ci a un rouge.
- Question au maître : aucune (R23 tranchée par D-52).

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
