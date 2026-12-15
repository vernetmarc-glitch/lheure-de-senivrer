Maître actif : 2026-11-30 06:31 UTC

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
Étape : **passage 12 (S6b, jonction avec le globe de labo/terre) — prêt à relire, non publié** (15/12) — `labo/humanite/`, branche `chantier/humanite`.
Contrôles : **51/51** sur la page servie (`controles-resultat.txt` : batterie complète, C6 et C46 relancés seuls, puis les
contrôles de texte et de mise en page relancés après la ligne des sources). Nouveaux C47–C51 montrés d'abord en échec
(`controles-echec-passage12.txt`). Planche : `chantiers/planches/humanite-10.png` (2023, 1500, −3000, 12 ka, 21 ka Sonde/Sahul, 21 ka Béringie).

Passage 12 (jonction) :
- le globe est celui de labo/terre : PaleoDEM 0 Ma (clé `P0000.png`, codage 8 bits du manifeste, bilinéaire sur ses nœuds de
  0,25°) et Blue Marble de juin (`surface-juin.jpg`), copiés octet pour octet dans `donnees/terre/` (`prepa/jonction.py`) ;
  vus de nuit (hypothèse de rendu) : chromaticité de la photographie adoucie de moitié, luminance comprimée (puissance 0,25)
  sur le sol nocturne d'avant — Sahara ocre, forêts sombres, sans toucher l'éclat des points (C12) ni les teintes (C17) ;
- mers basses : `relief25.u8.gz` sur les mêmes nœuds, signe forcé sur celui du PaleoDEM, profondeur SRTM15+ (2 m) : Béringie,
  Sonde, Sahul, Doggerland émergent à 21 ka ; fondu de −1 à −12 m de niveau marin (aujourd'hui : PaleoDEM seul) ;
- terres ajoutées sous les humains : la grille de 0,25° met en mer 153 M d'habitants (2 %, villes côtières, îles) ; mailles de
  5' de ≥ 1 000 hab. (HYDE 2017), la plus peuplée de chaque maille de 0,5°, et la maille de chaque ville : 0,45 % des terres ;
- caméra : déjà orthographique, nord en haut, sans inclinaison (C50) ;
- C47 côtes : médiane 0,0 km, 95 % à 0,0 km dans les deux sens ; C48 mêmes fichiers (sha256 = main) et chromaticité r 0,99 ;
  C49 aucune maille peuplée en mer (9 époques) ; C51 ponts de terre au 0,125°.
- environnement des contrôles : C18/C19 exigent Cliopatria 0.2.1 (commit 5f43337) dans le clone de référence, C46 le dépôt
  Stadestér (`/home/claude/confoederatio/stadester`) ; C6 (aiguille à −5 000 an/s) échoue parfois quand il suit C1–C5 dans
  swiftshader, aussi sur la page du passage 11 ; seul, il passe.
- revue d'usage (390 × 844, dpr 2) : JS 3,5 ms par image, 7,45 Mo avant la première image (+ 1,2 Mo) ; terres lisibles sous les
  points, noms et teintes des entités inchangés.

Limites : la côte suit la grille de 0,25° de labo/terre (≈ 28 km) : en vue zoomée, côtes plus grossières qu'avant ; le
contrôle de C46 a un repli cassé (ligne de commentaire en tête de `villes_reference.csv`).
Prochaine étape : relecture du maître, puis publication ; côtes plus fines si labo/terre en publie (le globe suivra ses fichiers).

Passage 11 :
- C42 selon D-54 : ≥ 25 km sur toute fenêtre glissante de 1 000 ans (pas de 250 ans) : minimum 58 km (−7500 → −6500) ;
- C44 (planche humanite-8) : aucune étiquette à moins de 6 px de la date, du titre, du récit, des boutons, du curseur, du
  cadran ni d'une autre ; 3 écrans × 7 dates × 6 vues dont zoomées au bord du globe, posées par le geste. En échec :
  7 noms collés au cadran en vue zoomée ; correction : 8 px d'air autour de l'en-tête, du cadran et du panneau, et pas de
  nom plutôt qu'un nom sur un autre. (Sur humanite-8, la date était dessinée par-dessus une capture sans en-tête.) ;
- villes (`prepa/s6b/villes.py`, `donnees/villes.*`, 2 Mo) : **Stadestér 1.0** (Confoederatio/Stadester, licence **MIT**,
  doi 10.5281/zenodo.17172244) : jusqu'à l'an 1000 ses tables de Reba et al. 2016 (Modelski prioritaire, Chandler), car sa
  table fusionnée met Uruk, Ur, Lagash, Nippur… aux coordonnées de Babylone ; ensuite sa base fusionnée ; 20 415 villes
  (≥ 10 000 hab.), interpolation log, apparition 100 ans, extinction 200 ans (hypothèse). Perles à la couleur de
  l'entité, cœur blanc-chaud, taille ∝ population^0,3 ; la ville est prise sur la population HYDE de sa maille (puis des
  voisines) : totaux HYDE inchangés (C43), densité du fond comprise. C45 : Eridu, Larak, Uruk… les 10 premières
  villes, Uruk la plus grande à −3000 ; C46 : la plus grande ville = celle de la base à 13 dates (Uruk, Lagash, Memphis,
  Thèbes, Rome, Istanbul ex aequo, Bagdad, Pékin, Pékin, Londres, New York, São Paulo, Chongqing) ;
- workflow : p3k14c (commit figé) et Stadestér clonés ; densite.py, civilisations.py, **nommer.py après**, villes.py.
  Premier passage : Cliopatria 0.2.2 (24/11) avait remplacé la 0.2.1 et cassé 6 contrôles de noms → version figée
  (commit 5f43337) et libellés Wikidata figés (`prepa/intermediaires/wikidata_fr.json`, Wikidata répond 429) : le
  workflow redonne maintenant à l'identique les cartes validées (0 maille différente).
- revue d'usage (lecture, glisser, molette, zoom au bord) : lisible ; bouton lecture désormais à jour après un réglage.

Limites : la base fusionnée de Stadestér compte Chongqing comme municipalité (31 M en 2020) et São Paulo devant Tokyo
en 2000 (correction métropolitaine de la base) ; « 1001 av. J.-C. » affiché pour −1000 (convention de la page, à revoir).
Manque : ombrage rasant (facultatif). Prochaine étape : jonction avec le globe de S3.

### Questions au maître (S6b) — réglées
1. C42 : tranché par Marc (D-54), appliqué.
2. Villes de Reba et al. 2016 : remplacées par Stadestér 1.0 (MIT, sur GitHub), qui contient les tables de Reba.

### Passage 9 (rappel)
Étape : **passage 9 terminé** (30/11) — `labo/humanite/`, branche `chantier/humanite`.
Contrôles : **34/34** sur la page servie (`controles-resultat.txt`) ; nouveaux montrés d'abord en
échec (`controles-echec-passage9.txt` : C33 sur l'ancienne table, C34 sur l'ancienne page).
Planche : `chantiers/planches/humanite-7.png` (−2500, 100, 1279, 1700 Europe, 1700 Asie).

Passage 9 :
- noms d'avant 1800 relus et francisés : 164 libellés corrigés dans `prepa/noms_fr.csv` (statut
  « relu (passage 9) ») — Empire romain (au lieu d'« Empire byzantin »), Empire sassanide (au lieu
  d'« Indo-Sassanides »), Sultanat de Delhi (au lieu de « Dynastie des esclaves »), Bouyides (au lieu
  de « Califat abbasside »), Turcs (au lieu d'« Oguz Khan »), Danemark (au lieu de « Christophe II »),
  plus de « Période… », « Histoire du… », « Guerre… », d'années ni de noms de souverains ;
- C33 : 50 entités majeures de −3000 à 1800 (`prepa/reference_noms_avant1800.csv`, liste relue)
  portent le nom attendu ; aucun nom brut ni anglais parmi tous les noms d'avant 1800 ;
- revue d'usage (−2500, 100, 1279, 1700) → C34 : l'Indus n'était pas nommé à −2500 (zones étroites
  manquées par l'échantillonnage de l'écran : pas de 7 px, une seule maille suffit) ; zoomé, le globe
  brouillait la légende (panneau plus opaque : 9,7/255 sous les textes) ; un peu d'air entre les noms ;
  C25 mesuré sur une vue de référence fixe.

Limites : les noms des petites entités d'avant 1800 hors des 260 majeures n'ont été relus que par
détection automatique (libellés bruts, anglais) ; les foyers néolithiques gardent leurs noms de la
littérature.

Prochaine étape : jonction avec le globe de S3.

### Question au maître (S6)
Accès à HYDE 3.3 : le dépôt d'Utrecht (geo.public.data.uu.nl, public.yoda.uu.nl) répond
par une page anti-robots à toute machine ; je ne la contourne pas. Recommandation : garder
HYDE 3.2.1 (écart faible sur 10 000 av. J.-C. → 2017) ; si Marc ou le maître peut
télécharger à la main `HYDE 3.3 / baseline` (zip « pop »), le déposer dans une release
GitHub du dépôt : le workflow le prendra. Rien ne bloque la page en attendant.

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
- 30/11 6 h 30 UTC : limite hebdomadaire levée ; le maître de la conversation reprend la main (le maître de secours avait pris la main à 1 h UTC). Retours de Marc : étiquettes des civilisations (24/11 19 h 59) et finesse de la Terre (30/11 7 h 30).
