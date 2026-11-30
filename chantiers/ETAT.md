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
Étape : **passages 7 et 8 terminés** (30/11) — `labo/humanite/`, branche `chantier/humanite`.
Contrôles : **32/32** sur la page servie (`controles-resultat.txt`) ; nouveaux montrés d'abord en
échec : `controles-echec-passage7.txt` (C29 : ΔE 2,5–4,5 ; C12 : +2,8 %), `controles-echec-passage8.txt`
(la page publiée n'avait ni zoom pilotable ni projection : échec par absence).
Planche : `chantiers/planches/humanite-6.png` (100 000, 46 000 ans, 1279, Europe d'aujourd'hui × 3,2, Asie × 1,8).

Passage 7 (D-51, fond visible) :
- les points sont rendus dans leur propre cible et composés PAR-DESSUS le fond (le fond est masqué
  sous chaque point) : éclat des mêmes 191 points identique avec et sans fond (+0,0 %) ; C12 mesure
  désormais l'éclat absolu apparié et un contraste point/fond ≥ 80 % ;
- fond monté jusqu'à être perçu : C29 ΔE 8,0 à 13,9 sur chaque territoire de lignée (seuil 6) ;
  C26 : ≤ 31/255 ajoutés (plafond D-51 : 20 %) ; front lichen ≥ × 2,1 (C27) ;
- couleur des Hommes de Florès éclaircie (vert-jaune) pour rester distincte des Dénisoviens (C17).

Passage 8 (Marc, 24/11, 19 h 59, et revue d'usage) :
- noms posés sur ce qui est visible à l'écran, recalculés à chaque zoom ou déplacement : les 12
  entités qui pèsent le plus (surface visible + population visible, × durée, avec priorité au
  centre de l'écran), ancrées sur leur partie visible ; noms replacés avant l'image (C31) ;
- noms courants après 1800 (« France », sous-titre « Ve République ») : colonnes `nom_courant` et
  `sous_titre` de la table relue `prepa/noms_fr.csv` (581 entités) ; libellés Wikidata faux corrigés
  (Corée du Sud, Taïwan, Danemark, Slovaquie, Syrie…) ; Royaume-Uni = « (Commonwealth of Nations) »
  de Cliopatria en 2024 ;
- zoom vers le doigt (le point pincé reste sous les doigts, ≤ 15 px) ;
- « Homo sapiens » s'efface quand les cultures et États prennent le relais ; une lignée dont le
  territoire est sur la face cachée n'a pas de nom (aucune étiquette sans objet, C32) ;
- revue d'usage faite (zoom, déplacement, lecture, aujourd'hui et trois époques) : surprises
  devenues contrôles — Royaume-Uni absent de la vue de l'Europe (le Danemark passait devant grâce
  au Groenland → importance pondérée par la population, C30) ; noms qui ne suivent pas le geste
  (C31) ; étiquettes de lignée loin de leur territoire (C32).

Limites : en rendu logiciel les fondus des noms durent plusieurs secondes (sans effet sur
téléphone) ; les libellés Wikidata d'avant 1800 n'ont pas tous été relus.

Prochaine étape : relire les noms d'avant 1800 ; jonction avec le globe de S3.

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
