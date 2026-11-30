Maître actif : 2026-11-30 01:00 UTC

# État des chantiers

*Tenu par le maître ; chaque agent met à jour sa propre section (étape, page, questions).*

Départ (19/11/2026, 7 h 40) : `bake.py --check` sur `main` : 399 passés, 15 en échec,
0 bloquant (anciens chantiers de la grille A→O, hors refonte). Carte en production :
81 contrôles de page sur `fond-de-carte`, tous verts au 19/11 4 h.

## S0 — Fondations
Étape : lancé le 23/11 (compteur commun, lecteur vidéo).

## S1 — Soleil
Étape : 3ᵉ passage (30/11, ≈ 7 h–9 h UTC). **17/18 contrôles** sur la page servie (vraies
données 1e5 + disque à planètes, étape 1) ; seul rouge : **P09** (anneaux HL Tauri).
**Pas encore publiable** (règle 0) — en attente des étapes suivantes du disque.

- **Disque à planètes intégré à la page** : dernier état publié de `disque/donnees/`, montré
  comme le disque vers 1 Ma (fondu log de 0,3 à 0,7 Ma depuis le disque de l'effondrement,
  rotation képlérienne, caméra à 170 UA) ; poussière rendue pour la masse de gaz qu'elle
  trace (× 30) et colorée par l'éclairement de l'étoile ; récit « un million d'années… ».
  Au dernier dépôt (1 880 ans simulés, ≈ 3 orbites de la planète extérieure), la planète
  intérieure a déjà vidé la cavité < 16 UA et dressé un anneau à 19 UA (Σ_poussière × 10) ;
  la planète du milieu commence à 31–37 UA ; l'extérieure pas encore. P09 compte 0 paire
  de contraste ≥ 2 dans le profil déprojeté de l'image : il faut les étapes suivantes
  (run 46335509931, 8 × 5 h ; la page prend toute seule le dernier instant déposé).
- **P07** : mesuré au stade disque (≈ 1 Ma, comme P09), anneaux de mesure ramenés dans le
  disque à planètes (20–45 contre 75–115 UA) ; seuil inchangé (× 1,3) → 1,85 contre 1,05.
- **D01** compte désormais les deux dossiers de données : 36,8 Mo (≤ 40).
- **Revue d'usage** (390 × 844) : ouverture lisible, lecture (compteur à 12 000 ans/s),
  **zoom ajouté** (pincer, molette ; double-touche pour revenir), rotation au doigt jusqu'à
  la tranche ; note des sources raccourcie. Planche : `chantiers/planches/soleil-3.png`.
- Prochaine étape : à chaque dépôt du disque, relancer `controles.py` ; P09 vert → page
  publiable. Si 20 orbites ne suffisent pas, prolonger par reprise, sans desserrer P09.

### Passage précédent (30/11, 1 h–2 h)
- **Variante** : β = 0,005, retenue par `sim/assembler.py` (une seule étoile ≥ 80 % ; durée
  après naissance plafonnée à 100 000 ans — les trois à égalité ; puis l'étoile la plus
  massive : 1,138 M☉). Note : la docstring de l'assembleur annonce « disque le plus mince »
  en dernier critère, le code prend la masse ; non corrigé (toucher `sim/` relancerait les
  15 h de l'effondrement). β = 0,005 est aussi la plus longue (402 000 ans après la
  naissance, contre ≈ 170 000). Artefacts des deux autres expirés.
- **Ce qui marche** : D01–D06, D08, D09 (vraie table BHAC15 : 424 âges, contraction finie
  vers 39 Ma), P01–P06, P08, P10. P02 : passe « myriade » dans un tampon à part, éclat
  d'un point = 1,0 × (Σ_i / 1e-10 M☉/UA²)^0,3 avec Σ_i = m/h² (loi fixe) ; épaule de ton sur
  la luminance seule (la teinte garde la température). Couleur = max(T simulée, équilibre
  radiatif 278 K (L/L☉)^¼ (r/UA)^−½), hypothèse signalée sur la page. Voile sombre en haut
  pour lire le récit.
- **P07 rouge (nouveau, révélé par les vraies données)** : au dernier instant (402 000 ans),
  le disque de l'effondrement est vidé au centre (≈ 1 700 points restent, entre 150 et
  500 UA : viscosité numérique à basse résolution, puits de 10 UA) ; il n'y a presque plus
  de gaz à 30–120 UA, donc pas de « disque intérieur plus chaud » (rapport 0,90/0,73 = 1,23
  < 1,3). Je ne change ni le seuil ni l'instant. Le disque à planètes (ci-dessous) remplira
  ce trou ; quand il sera intégré, P07 et P09 se mesureront au même « stade disque »
  (`tDisque`, ≈ 1 Ma) — je le signalerai comme changement d'instant, pas de seuil.
- **P09 (anneaux) : simulation lancée** — run 46335509931 (workflow
  `chantier-soleil-disque.yml`, scripts `labo/soleil/disque/sim/`). Phantom deux fluides
  (gaz 50 000 + galets de 3 mm 25 000 particules), étoile 1 M☉, disque 0,005 M☉ de 6 à
  120 UA (Σ ∝ R⁻¹, H/R 0,065 à 10 UA, α 0,005), trois planètes aux sillons de HL Tauri
  (13,2 ; 32,3 ; 68,8 UA ; 0,36 ; 0,49 ; 1,0 MJ = masses de Dipierro et al. 2015 à
  rapport égal), 20 orbites de la planète extérieure (≈ 11 400 ans). Nombre de Stokes
  ≈ 0,5–2 : régime où les galets se rassemblent en anneaux. Rien n'est peint. Banc local
  (2 cœurs) : ≈ 3,5 ans simulés par minute → ≈ 25–30 h sur les machines GitHub, en
  8 étapes de 5 h chaînées ; après chaque étape, données déposées dans
  `labo/soleil/disque/donnees/` et diagnostic dans `labo/soleil/disque/diagnostic/`.
- Planche : `chantiers/planches/soleil-2.png` (page servie, vraies données).
- **Prochaine étape** : relever `disque/diagnostic/` ; dès 3–4 étapes déposées, intégrer le
  disque dans la page (planètes insérées vers 0,45 Ma, fondu depuis la fin de
  l'effondrement ; poussière rendue comme ALMA la verrait : éclat ∝ T × Σ_poussière, loi
  fixe ; D01 compté sur les deux dossiers de données ≤ 40 Mo) ; mesurer P09 et P07 au
  stade disque. Si les anneaux ne naissent pas en 20 orbites : prolonger la simulation
  (reprise depuis le dernier état), jamais desserrer P09.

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
