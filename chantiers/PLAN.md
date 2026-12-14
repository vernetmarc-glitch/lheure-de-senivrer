# Plan des chantiers de la refonte (19/11/2026)

Source : proposition « L'Heure de s'enivrer — Refonte : du cosmos aux Alpes » (Claude Doc)
et décisions de Marc du 19/11, 7 h 29 :

- intention élargie : s'enivrer, appréhender l'immensité des échelles (D-39) ;
- tous les chantiers en parallèle, publiés au fur et à mesure, pilotés par un maître (D-40) ;
- les Alpes finissent sur le relief réel : on reconnaît Belledonne ; la barre de temps
  ralentit sur les 2 derniers millions d'années (D-41) ;
- nouveau chantier : l'écoulement des glaciers alpins vu d'avion, avec ses avancées et
  ses retraits, sur environ 100 000 ans, d'après les publications (D-42).

Exigences : `docs/demandes-client.md`, section N (N1–N24).

Règles communes à tous les chantiers : `CLAUDE.md`. Chaque chantier :

- travaille sur la branche `chantier/<id>`, créée depuis `main` ;
- livre une page autonome `app/public/labo/<id>/index.html` (WebGL2, téléphone d'abord),
  avec son fichier de contrôles `app/public/labo/<id>/controles.py` qui mesure la page
  servie (Playwright + Chrome sans écran) ;
- écrit d'abord ses contrôles, les montre en échec, puis construit ;
- fournit à chaque étape une planche `chantiers/planches/<id>-<n>.png` ;
- note son état et ses questions dans `chantiers/ETAT.md`, section du chantier ;
- ne fusionne jamais lui-même dans `main` : c'est le maître qui publie.

Vagues : **vague 1** (lancée le 19/11) S7, S8, S3, S1. **Vague 2** S0, S2. **Vague 3**
S4, S5, S6 (ont besoin du globe de S3).

## Directives du 14/12/2026 (Marc, 10 h 12) — valent pour tous les chantiers

Synthèse complète : Claude Doc « L'Heure de s'enivrer — synthèse et plan de relance (décembre) » (https://claude.ai/artifact/7tUK1RJyz19PG9JWKWQwRJ). Exigences N40–N45.
**Aucun chantier ne reprend avant les directives de Marc sur cette synthèse.**

- **S0 devient « Échelles »** : frise mère linéaire 13,8 Ga toujours visible ; frises secondaire et tertiaire gigognes, linéaires, avec la zone agrandie surlignée sur la frise du dessous et le facteur affiché ; chaîne de zoom à cadres emboîtés avec rapports, barre d'échelle en unités rondes. Le compteur sort de l'œuvre (page labo archivée).
- **S1 s'étend en amont** : vagues de formation d'étoiles dans la Voie lactée (TNG50, relation âge–métallicité), amas natal (~2 500 étoiles, r_vir ~0,75 pc, Portegies Zwart 2019), supernova déclenchant l'effondrement (scénario montré, alternative Wolf-Rayet citée), dispersion des sœurs dans la Galaxie par N corps sur GitHub.
- **S7b, S7, S8 fusionnent en une orogenèse scientifique** à trois niveaux : lithosphère 3D (LaMEM / pTatin3D / JustRelax.jl), surface des Alpes (FastScape, érodabilité selon la roche affleurante), fenêtre de Grenoble à 25 m (glissements stochastiques type HyLands, comblement, glaciers IGM). Fin sur les Alpes réelles par inversion du soulèvement, correction mesurée et plafonnée par un contrôle. Phase 0 : prototype basse résolution sur GitHub pour chiffrer ; production sur serveur loué ou centre partenaire (décision de Marc).
- **Externalisation** : contrôles et rendus sur GitHub Actions ; agents neufs par passage avec fiche d'une page ; au plus deux chantiers à la fois ; plafond hebdomadaire fixé par Marc.

## Directives du 23/11/2026 (Marc, 5 h 48) — valent pour tous les chantiers

- **Une référence visuelle par chantier**, objectif esthétique du rendu, avec sa
  signature chiffrée qui devient un contrôle : `docs/references-visuelles-refonte.md`
  (N25). Le style de rendu y est fixé : matière en points lumineux, surfaces en
  photographie (N26).
- **Vidéo** pour les couleurs qui changent à projection fixe (H.264/AV1, image clé toutes
  les 8 images, WebCodecs) ; jamais pour les grandeurs mesurées ; jamais pour le zoom (N27).
- **Compteur de vitesse du temps** dans un coin de chaque scène : cadran de voiture,
  aiguille log de 1 an à 10 Ga par seconde (N28). Composant commun
  `app/public/commun/compteur.js`, construit par S0 ; chaque page labo l'intègre dès
  qu'il existe (en attendant, une copie conforme à sa spécification).
- **Humanité** : lignées en couleurs, densité croissante en nombre de points (HYDE 3.3),
  Terre de nuit à la manière de Black Marble pour aujourd'hui.

Vague de relance du 23/11 : S1, S3, S7, S8 reprennent ; S0 (avec le compteur) et S6
démarrent.

---

## S0 — Fondations de la carte et composants communs (sur `fond-de-carte` et `chantier/fondations`)
- Compteur de vitesse du temps (`app/public/commun/compteur.js`, page de démonstration
  `labo/compteur`), selon `docs/references-visuelles-refonte.md` (N28).
- Lecteur de texture vidéo commun (`app/public/commun/video.js` : WebCodecs H.264/AV1,
  repli `<video>`) (N27).
- Horloge à loupe : frise fine des 13,8 Ga au-dessus du curseur, fenêtre lumineuse
  reliée au curseur ; fenêtre par scène et par récit (N19).
- Récits en chapitres : le panneau ouvre le chapitre de l'échelle courante (N18).
- Découpage de `lumiere.src.html` en modules natifs (noyau + une scène par fichier),
  sans outil de construction, sans rien changer à l'écran.
- Contrôles : les 81 de `maquette/controles.py` restent verts ; fenêtre de la frise
  exacte à 1 % ; ordre et chapitres du panneau.

## S1 — Naissance et allumage du Soleil (`labo/soleil`)
- Effondrement d'un cœur de nuage (≈ 0,3 al, 1–1,2 M☉, en rotation) en hydrodynamique
  à particules (Phantom, compilé sur une machine GitHub), 1e5 à 1e6 particules, jusqu'au
  disque et à l'étoile centrale (N4).
- Allumage : luminosité centrale selon les trajectoires d'évolution pré-séquence
  principale publiées (contraction, deutérium, hydrogène vers 30–50 Ma).
- Rendu : points lumineux colorés par la température, esthétique de la toile (N20).
- Contrôles : masse conservée à 1 % ; luminosité conforme à la trajectoire à 5 % ;
  disque formé (rapport d'aspect) ; fluidité.

## S2 — Planètes, grand ménage, Théia, Lune (`labo/planetes`)
- Dissipation du gaz du disque (modèle analytique publié) ; accrétion des planètes
  telluriques avec REBOUND (rayons grossis, calendrier recalé sur les âges publiés) ;
  nettoyage de la périphérie (N4).
- Théia : impact géant en SPH avec SWIFT + WoMa (Kegerreis et al. 2022), 1e5–1e6
  particules (N5).
- La Lune s'en va : modèle de marées recalé sur 3,8 cm/an et ≈ 19 h de jour à 1,4 Ga (N6).
- Contrôles : Terre 0,9–1,1 M⊕ ; Lune à 384 400 km aujourd'hui (1 %) ; jour 18–20 h à 1,4 Ga.

## S3 — La Terre vue de l'espace : continents (`labo/terre`)
- Globe WebGL2, réaliste, sans nuages, Soleil fixe, toujours au solstice de juin (N7).
- 1 Ga → 0 : plaques Merdith et al. 2021 (pyGPlates) ; 540 → 0 Ma : PaleoDEM Scotese &
  Wright (5 Ma, 0,1°) ; relief porté par les plaques entre deux états (pas de fondu) ;
  avant 1 Ga : hypothèse signalée sur la frise (N8, N9).
- Données téléchargées par un workflow GitHub (Zenodo n'est pas joignable du bac à sable).
- Contrôles : terres et mers d'aujourd'hui à 95 % du relief actuel ; Pangée (80 % des
  terres en un bloc entre 320 et 200 Ma) ; aucun continent fantôme pendant la dérive.

## S4 — Climat et glaces sur le globe (`labo/terre`, après S3)
- Classes de Köppen sur 28 tranches du Phanérozoïque ; volume de glace ; trois épisodes
  « boule de neige » ; scintillement des cycles glaciaires sans faux effet stroboscopique
  (N10, N11).
- Contrôles : glace sous 10° de latitude pendant les trois épisodes et jamais ailleurs.

## S5 — La vie vue de l'espace (`labo/terre`, après S4)
- Océans verts à l'Archéen (hypothèse Matsuo 2025), terres nues puis rouillées, forêts
  du Dévonien et du Carbonifère, Pangée rouge, prairies, Chicxulub ; ruban de la vie
  sous la frise (genres marins) pour l'explosion cambrienne (N12).
- Contrôles : aucune terre verte avant 420 Ma ; aujourd'hui proche des photographies
  sans nuages de la NASA.

## S6 — Les vagues humaines (`labo/humanite`)
- Démarre sur un globe de nuit autonome (relief simple + Black Marble pour aujourd'hui),
  rejoint le globe de S3 ensuite. Densité : HYDE 3.3 (10 000 av. J.-C. → 2023, 5′),
  avant l'Holocène : effectifs estimés de la littérature, signalés comme estimations.
  Un point = un nombre fixe d'humains ; une couleur par lignée.
- Sites datés (ROAD), habitats (Timmermann et al. 2022) ; croissance aléatoire de proche
  en proche dans les terres habitables, ponts de terre selon le niveau marin ; une carte
  « date d'arrivée / date de disparition » par espèce ; remplacement par *sapiens*,
  liseré de métissage (N13, N14).
- Contrôles : chaque site atteint à sa date (10 % de son âge) ; plus d'autre espèce que
  *sapiens* après 30 000 ans.

## S6b — Densité humaine lisible et fondée sur les données (Marc, 14/12/2026, 10 h 41)

Retour de Marc : les petits points parlent peu ; depuis −10 000 la densité augmente sur place sans déplacement visible ; à −10 000 le maximum doit être au Croissant fertile et au Proche-Orient, pas en Europe du Nord. La densité doit s'appuyer sur des répartitions réalistes à différentes époques, puis interpoler entre elles.
Contrôles à écrire d'abord (en échec) : maximum régional à −10 000 au Proche-Orient ; front néolithique conforme aux dates radiocarbone (Pinhasi et al. 2005) ; déplacement mesurable du centre de masse entre tranches ; totaux conformes à HYDE.
Pistes : lumière continue calibrée sur Black Marble ; villes de Reba et al. 2016 (−3700 à 2000) ; densité radiocarbone p3k14c avant les villes ; interpolation par transport (la population se déplace au lieu de se fondre sur place) ; relief de population en option. Choix de représentation (Marc, 14/12, 10 h 57) : **pas d'inclinaison du globe**. Carte bivariée : la **teinte** dit la civilisation ou le groupe humain, la **luminosité** dit la densité (nappe diffuse où les plateaux de densité se lisent), les points restent nets par-dessus, plus ou moins lumineux selon la densité ; un léger ombrage rasant de la densité peut suggérer le relief. Le fond n'est pas noir là où vivent des humains : il prend la couleur de l'entité présente.
Nommage : **toute population est nommée**, avec le même traitement typographique et la même règle des 12 étiquettes que les civilisations. Ordre : État ou civilisation (Cliopatria) ; sinon culture archéologique établie (Natoufien, Jōmon, Rubané, Lapita, Clovis…) ; sinon groupe ethnolinguistique (familles de langues, Glottolog) ; sinon mode de vie, terme de l'anthropologie (« chasseurs-cueilleurs », « pasteurs nomades », « agriculteurs villageois »). Jamais « tribu », « sauvage », « primitif », « barbare ».
Contrôles supplémentaires : aucune cellule peuplée sans entité nommée, à toute époque ; liste de mots interdits dans les étiquettes ; même style pour toutes les étiquettes ; fond jamais noir là où la population est non nulle ; luminosité monotone avec la densité.

## S9 — Intégration v1 : zoom continu de l'univers aux Alpes (Marc, 14/12/2026, 11 h 05 et 11 h 08)

Objectif de la semaine : une première version intégrée dans l'application principale, testée sur `labo/integration/` avant de remplacer la page d'accueil. Branche `chantier/integration` (partie de `fond-de-carte`). Les 81 contrôles de la carte restent verts.
- **Axe de zoom à arrêts** : Univers → Voie lactée → Soleil → Terre → Alpes. L'arrêt Alpes n'existe qu'au-dessus de Terre. La chaîne de cadres emboîtés (page d'essai Échelles) sert d'axe : chaque cadre est un arrêt qu'on touche.
- **Transitions scriptées**, en un seul mouvement 3D : zoom exponentiel (rapport constant par seconde, départ et arrivée adoucis), couplé au déplacement et à la rotation (trajectoire « zoom arrière pendant le panoramique », van Wijk et Nuij 2003). Vers Alpes : le globe tourne pour centrer les Alpes pendant qu'on plonge, puis passe le relais au relief des Alpes. Vers Soleil : la caméra glisse dans le disque galactique jusqu'à la position du Soleil (bras d'Orion, environ 26 000 al du centre). Vers Terre : centrage sur l'orbite puis sur la Terre. Chemins inverses symétriques. Pincer reste possible dans la plage de chaque arrêt ; on ne plonge plus loin que la Terre qu'au-dessus des Alpes.
- **Échelles** : frise mère linéaire et frises gigognes, chaîne de zoom, barre d'échelle en unités rondes ; le compteur sort.
- **Scènes** : reprises des pages labo publiées (soleil, planetes, terre, alpes/glaciers), chargées à la demande.
- Contrôles nouveaux : continuité de l'échelle physique pendant une transition (aucun saut au-delà de 2 % par image) ; Alpes au centre à l'arrivée (écart inférieur à 20 km) ; chaque arrêt atteint depuis chacun ; frises linéaires ; fluidité mesurée ; pas de chargement d'une scène avant qu'on en approche.

## S7 — L'orogenèse alpine, vue d'avion (`labo/alpes`)
- 300 → 45 Ma : vue régionale de l'Europe (PaleoDEM) : chaîne hercynienne usée,
  Téthys alpine ouverte puis refermée (N15).
- 45 → 0 Ma : FastScape (soulèvement + raccourcissement horizontal imposés par un
  scénario de collision tiré de la littérature ; rivières, versants, dépôts calculés)
  sur ≈ 200 km × 200 km centrés sur Grenoble ; vue d'avion oblique (N16, N17).
- **La fin est le relief réel** (Copernicus DEM 30 m) : sur les 2 derniers Ma le
  soulèvement est ajusté pour converger vers lui ; on reconnaît Belledonne, la
  Chartreuse, le Vercors, le Grésivaudan (N23).
- **La barre de temps ralentit** : vitesse de défilement variable, très lente sur les
  2 derniers Ma, pour qu'on voie le relief se figer en Alpes du Nord (N23).
- Machine à laver : grains de roche suivis (profondeur maximale atteinte) colorant la
  surface quand l'érosion les ramène au jour ; bascule possible en coupe (N17).
- Contrôles : soulèvement et érosion simultanés aux mêmes endroits sur 80 % des images ;
  dernière image à moins de 50 m (moyenne) du relief réel ; vitesse de la barre
  décroissante sur les 2 derniers Ma.

## S8 — Les glaciers des Alpes qui avancent et reculent (`labo/glaciers`, puis dans `alpes`)
- Données publiées : simulations PISM du dernier cycle glaciaire (120 → 0 ka) des Alpes
  à 1–2 km de Seguinot et al. 2018 (The Cryosphere 12, 3265), variables continues sur
  Zenodo (doi 10.5281/zenodo.1423176, version la plus récente) et agrégées
  (doi 10.5281/zenodo.1423160) : épaisseur, vitesses de surface (N22).
- Rendu, même vue d'avion que S7, sur le relief réel des Alpes du Nord : la glace
  remplit le Grésivaudan, déborde sur les plaines, recule, revient (flux et reflux) ;
  l'**écoulement** se voit : traînées de particules qui suivent les vitesses de surface,
  crevasses et moraines suggérées, sans inventer de glace là où le modèle n'en met pas.
- Échelle de temps : ≈ 120 000 ans ; vitesse du curseur adaptée pour voir à la fois le
  rythme des avancées (milliers d'années) et le mouvement de la glace.
- Contrôles : l'étendue de glace à chaque instant est celle des données (à 1 maille
  près) ; maximum vers 25 000 ans avec la glace dans le Grésivaudan ; les traînées vont
  dans le sens des vitesses publiées (écart angulaire médian < 15°).

## S7b — L'orogenèse géodynamique (`labo/orogenese`, retour de Marc du 23/11, 16 h 46)
- Exigences N30–N34, décision D-48. Remplace, pour 120 → ≈ 5 Ma, le film FastScape à
  tectonique imposée de S7 ; S7 garde la fin (relief réel, glaciers) et le zoom final.
- Cinématique : fragments (Europe, Adria, Briançonnais, Corse-Sardaigne, Ibérie, océan
  liguro-piémontais, Valais) déplacés selon van Hinsbergen et al. 2020 (GPlates) ; ce sont
  des conditions aux limites, pas l'image.
- Mécanique : modèle thermo-mécanique en couches (sédiments, croûte supérieure, croûte
  inférieure, manteau, croûte océanique), 3D LaMEM + FastScape si le budget le permet,
  sinon 2D ASPECT + FastScape sur plusieurs coupes, raccordées en plan par la cinématique ;
  calculs sur les machines GitHub, enchaînés.
- Vue : d'abord les Alpes entières (≈ 800 km), l'Adria qui ferme la Téthys ; le cadre se
  resserre sur Grenoble vers le présent, jusqu'à la vue d'avion de S7 ; coupe à la demande.
- Contrôles d'abord : convergence Europe–Adria = reconstruction (680 km depuis 84 Ma, à
  10 %) ; Téthys fermée vers 35 Ma ; fragments suivis qui se déplacent les uns par rapport
  aux autres (≥ 50 km de mouvement relatif après −35 Ma) ; relief à −20 Ma décorrélé du
  relief final (corrélation < 0,3) ; altitudes dans les fourchettes publiées ; vallées en U
  seulement dans les 2,6 derniers Ma ; continuité des couches (aucune maille sans matériau).

## S3b — La Terre entière en mécanique des roches (`labo/terre`, après le passage 2 de S3)
- Exigences N35–N37, décision D-49. Même globe et même page que S3.
- 4,5 Ga → 1,8 Ga : hypothèses publiées (océan de magme, premiers cratons, Vaalbara ≈ 3,6–2,8 Ga,
  Ur ≈ 3 Ga, Kenorland ≈ 2,7–2,1 Ga), continents surtout immergés ; signalé « hypothèse ».
- 1,8 Ga → 0 : plaques de Cao et al. 2024 (Zenodo, GPlates).
- Mécanique : couche mince visqueuse (lithosphère intégrée sur l'épaisseur, viscosité en loi
  de puissance) sur grille sphérique, vitesses des plaques imposées ; épaisseur de croûte →
  relief par isostasie ; érosion FastScape (grille sphérique HEALPix) ; niveau marin.
- Contrôles : chaque réunion (Nuna, Rodinia, Gondwana, Pangée) apparaît aux âges du modèle
  (≥ 70 % du bloc continental d'un seul tenant) ; une chaîne de montagnes (relief ≥ 2 000 m)
  naît à chaque collision majeure et s'abaisse ensuite ; aujourd'hui, l'Himalaya, les Andes,
  les Alpes sortent aux bons endroits (≥ 70 % des reliefs > 2 000 m réels recouverts) ;
  aucune terre verte avant 470 Ma, verdissement net entre 420 et 300 Ma ; à l'Archéen,
  terres émergées < 15 % de la surface.
