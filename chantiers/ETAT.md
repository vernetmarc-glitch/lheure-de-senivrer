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
Étape : **passage 10 (S6b, densité humaine) — prêt à relire, non publié** (14/12) — `labo/humanite/`, branche `chantier/humanite`.
Contrôles : C35–C43 écrits d'abord (`controles-echec-passage10.txt` : 2/9 sur l'ancienne page — maximum à −10 000 en
Mésoamérique, front absent, 87–98 % des humains sans nom, fond indifférent à la densité, centre de masse vers le
sud-ouest) ; après : **42/43** — C42 seul rouge (question 1 ci-dessous) (`controles-resultat.txt`). Planche : `chantiers/planches/humanite-8.png`.

Passage 10 (retours de Marc du 14/12) :
- répartition par époque (`prepa/s6b/densite.py`, `donnees/densite.bin.gz`, 2,2 Mo au lieu de 5,1) : de −10 000 à
  −3000, tous les 250 ans, modèle (HYPOTHÈSE, signalée sur la page) = habitabilité de sapiens × foyers sédentaires
  (Natoufien, PPNA, Zagros, Jōmon, Sahara vert…, `foyers_sedentaires.csv`) puis front agricole par chemin sur la
  grille (Pinhasi et al. 2005 : 0,84 km/an depuis −8700 ; pause anatolienne puis Égée −6800 ; Zagros, Nil, Indus,
  Chine, Bantous… `foyers_agricoles.csv`), capacité ∝ √(HYDE an 0 lissée), croissance × e / 2 500 ans ; modulation
  locale par la densité de dates p3k14c (Bird et al. 2022, 161 348 dates, dépôt GitHub people3k/p3k14c f61462b ;
  rapport à la moyenne au même lieu → le biais de fouille entre régions s'annule) ; totaux = HYDE ; glissement vers
  HYDE de −3000 à −1000 ; ensuite HYDE ;
- entre deux tranches, chaque maille suit son passage du front (même rampe que le modèle) : le front avance
  continûment ; avant 1700 les points se posent dans la maille sur les terres basses, plus sur la répartition de 2017 ;
- fond bivarié : teinte = entité, lumière = densité (nappe adoucie sur ≈ 2°, log de 0,001 à 100 hab./km²,
  plancher non nul), pas de liseré autour des zones floues ; points inchangés par-dessus ;
- toute population nommée (`prepa/s6b/nommer.py`, `populations.csv`) : État (Cliopatria), sinon culture
  archéologique (33), sinon groupe de langues (Glottolog, 34), sinon « Chasseurs-cueilleurs », « Agriculteurs
  villageois », « Pasteurs nomades » ; un seul style d'étiquette (plus d'italique), noms d'États prioritaires ;
- C18 adapté : les zones d'hypothèse ne comblent que les vides des sources (≤ 1 % de recouvrement, vérifié).

Manque : villes de Reba et al. 2016 (voir question) ; ombrage rasant (facultatif) ; `densite.py` et `nommer.py`
ne sont pas encore dans le workflow : si `civilisations.py` est relancé par le workflow, relancer `nommer.py` après.
Prochaine étape : villes (Reba) dès l'accès, puis jonction avec le globe de S3.

### Question au maître (S6b, 14/12)
1. **C42 (centre de masse) reste rouge** : de −7500 à −7000 le centre de masse Europe–Proche-Orient ne bouge que
   de 16 km — c'est la pause anatolienne des données (Brami 2015 ; Knossos −7000, Thessalie −6700), le total
   −8000 → −4000 fait 725 km vers l'ouest-nord-ouest. Mon seuil « ≥ 25 km par pas de 500 ans » (fixé par moi ce
   matin) contredit cette pause. Recommandation : seuil ≥ 10 km par pas de 500 ans, total ≥ 300 km inchangé. Un
   contrôle de sécurité automatique a refusé que j'abaisse ce seuil moi-même : c'est à toi de trancher.
2. **Villes de Reba, Reitsma et Seto 2016** : seule source, NASA SEDAC, qui exige un compte Earthdata (aucune
   copie sur GitHub). Recommandation : un compte Earthdata (gratuit) de Marc, ou un dépôt manuel du fichier dans une
   release GitHub du dépôt ; le workflow le prendra.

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
