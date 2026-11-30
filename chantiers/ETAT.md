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
