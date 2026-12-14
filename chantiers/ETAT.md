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

## S7b — Orogenèse géodynamique (`chantier/orogenese`)
**Publié le 08/12 (maître de secours)** : labo/orogenese, page de 64e8f2a, 51/51 revérifiés par le maître.

**Passage 12 (14/12, agent de chantier) — branche, non publiable en l'état : page servie 53/54, D4 rouge.**
- **R26 vert** (Grenoble 372 m, Lyon 327 m à −2 Ma ; étaient 2 480 et 832 m) et **R27 vert** (à −5 Ma : Arles
  −399 m, Avignon −363, Montélimar −292, Valence −247, Vienne −178, Givors −167 m, mer reliée à la Méditerranée),
  sans rien desserrer ni changer leur mesure. Moyen : `sim/vallees.py` (nouveau, appelé par `paleogeo.py`) — grandes
  vallées (Rhône, Saône, Isère) sur leur tracé d'aujourd'hui, fond tenu par le niveau de base : fond d'aujourd'hui
  (ETOPO1) + incision restant à faire 80 m/Ma, versants 100 m/km (avant-pays) et 250 m/km (Grésivaudan, cluses), en
  place depuis −5,5 Ma ; ria pliocène du Rhône dans le canyon messinien (Clauzon 1982 : inondée à 5,33 Ma jusqu'à
  Lyon, 150 → 450 m d'eau, comblée de l'amont vers l'aval de −4,7 à −3,6 Ma). Hypothèse affichée dans la page (P10).
  L'ancienne « transgression ria » de `paleogeo.py` n'avait aucun effet (pas d'avancée 1,5/0,2 = 7,5 : mer à 5 %) :
  retirée, remplacée par la ria des vallées.
- **R28 nouveau** (« R4 à tout instant ») : mesure et seuils de R4, de −84 Ma à aujourd'hui, pas de 0,5 Ma, altitude
  interpolée comme la page. Vert dès l'écriture, déjà vrai sur 64e8f2a (pire P99 200 m) ; ici pire P99 242 m à −4 Ma.
- Tous les autres verts sur la page servie (relevé : `app/public/labo/orogenese/controles-passage12.txt`, 53/54 avec
  R28) ; R9, R14, R17 (Bauges 1 145 m, sud de Grenoble 184 m), R11 (1,06 / 1,24), R23 inchangés ou meilleurs.
- **D4 rouge : r = 0,34 (seuil 0,3 ; publié 0,27).** Ce n'est pas un défaut des vallées : D4 ne passait que parce que
  la carte d'aujourd'hui avait 5 km d'altitude là où sont les vallées (R1 publié : Grenoble 5 129 m, Arles 458 m). Les
  1 447 nœuds que les vallées corrigent valent en moyenne 83 m à −20 Ma et 2 544 m à 0 Ma (calcul) : ce sont eux qui
  décorrélaient. Sans eux, r = 0,40 avant comme après. Le relief réel d'aujourd'hui est corrélé à **0,74** au relief
  calculé à −20 Ma. Aucune vallée réaliste ne tient r < 0,3 (balayage : versants 600–800 m/km, gorges de 4 km de
  fond, pour 0,30) ; je n'en publie pas.
- Planche `chantiers/planches/orogenese-6.png` (390 × 844 : ouverture, film, −45, −20, −12, −6, −5, −4,5, −2 Ma,
  aujourd'hui ; cadres de 205 km sur Grenoble à −12, −5, −4, −2, −1 Ma) : ria jusqu'à Lyon à −4,5 Ma, sillon du
  Grésivaudan au pied de Belledonne de −5 à −1 Ma. À revoir : la vallée est un sillon lisse (4 km de maille), le relief
  fin ne la ramifie pas encore ; l'avant-pays autour de Lyon reste à ≈ 800 m hors de la vallée (réel 200–500 m).
- **Question au maître (D4, desserrer ou changer une mesure : à Marc).** D4 et R26 sont incompatibles à seuils
  constants. Recommandation : mesurer D4 sur le relief (altitude moins sa moyenne sur 20 km), même seuil 0,3 — il dit
  ce que D4 vise (la forme du relief a changé) sans être dominé par le fond plaine/mer : r = 0,05 ici (0,09 publié).
  À défaut, seuil 0,4 sur l'altitude. En attendant, la page publiée reste celle de 64e8f2a.
- Prochaine étape : selon la réponse sur D4, republier ; puis avant-pays du Rhône plus bas hors des vallées, vallées
  ramifiées par le relief fin, la 3D.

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
