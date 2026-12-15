Maître actif : 2026-12-07 12:57 UTC

# État des chantiers

*Tenu par le maître ; chaque agent met à jour sa propre section (étape, page, questions).*

Départ (19/11/2026, 7 h 40) : `bake.py --check` sur `main` : 399 passés, 15 en échec,
0 bloquant (anciens chantiers de la grille A→O, hors refonte). Carte en production :
81 contrôles de page sur `fond-de-carte`, tous verts au 19/11 4 h.

## S0 — Fondations
Étape : lancé le 23/11 (compteur commun, lecteur vidéo).

## S1 — Soleil
**Publié le 07/12, 13 h UTC (maître de secours)** : labo/soleil, 19/19 contrôles revérifiés par le maître sur
la page servie depuis `main` (branche 58d7527, données du disque C à l'étape c3 ; instant du disque figé à
8,0e4 ans simulés, P09 : 3 anneaux). Planches `soleil-4.png` et `soleil-revue-maitre-0712.png` (revue d'usage
390 × 844 : ouverture, 0,3 / 1 / 3 Ma, zoom, lecture ; aucune erreur JS).
Run 47732188653 (étapes c4–c8) toujours en cours : annulation refusée au bac à sable ; sans effet sur la page
publiée (il ne dépose que sur la branche). Prochaine étape : animer le creusement des sillons (fondu croisé
entre instants 0 → 80 000 ans) ; à 0,3 Ma, transition effondrement → disque encore creuse (anneau de points
épars autour d'un vide).

## S2 — Planètes et Lune
Étape (14/12, soir, agent S2, passage 4) : page `labo/planetes` **26/26 contrôles verts sur la page servie**
(serveur local, branche `chantier/planetes`) ; **prête à publier** (non publiée sur main). Planche
`chantiers/planches/planetes-4.png`.
- **Théia, variante c promue** (run 49217494526, `sim/promouvoir_theia.py c`) : 118 354 particules, 28 instants
  publiés de −0,67 h à 10,5 h (une particule quitte la boîte SWIFT à 11 h : instants suivants écartés). Nouveau
  contrôle **D08** (troncature) montré en échec sur l'ancienne variante (Théia coupée à −0,67 h : 1 803 particules
  hors boîte ; 0,039 % rabattues sur une face à 6,3 h), vert sur c (0 particule rabattue, Théia entière). P02, P10,
  P13 verts (bras 5,6 R⊕ à 1 h, satellite détaché, vitesse 9,0 km/s).
- **Ensemble 69–100 (run 49216465774) : rien de promu.** Seul g96 passe D02–D04 (Terre 1,05 M⊕ à 0,957 UA,
  ménage 88 %), mais calcul arrêté à 14,9 Ma, **aucun Mars**, Vénus 1,15 M⊕ à 0,80 UA (vraie : 0,815 M⊕ à
  0,72 UA). Les Mars proches (g73, g74 : 0,4 M⊕ à 1,0 UA) viennent de calculs qui échouent D02. `donnees/accretion.*`
  reste g64 ; seules Terre et Théia sont nommées.
- Disque du bac à sable plein (/ à 100 %) : ce passage a travaillé dans `/dev/shm`.
- **Ensemble « mars », graines 101–132 (15/12, passage calcul) : run 49463086099 lancé le 15/12 à 04:26 UTC**
  (commit bb2103f), 8 lots × 4 graines, en cours. Visé contre les échecs de 69–100 (Mars absent dans 26/32 faute
  de matière au-delà de 1 UA ; « Mars » trouvés trop lourds 0,2–0,7 M⊕ et trop près 0,97–1,25 UA ; ceinture 2–3 UA
  restante 50–100 % ; Terre 1,2–2,2 M⊕ dans 20 calculs) : anneau ramené à 1,8 M⊕, et trois modèles publiés
  (`accretion.py`) — 101–112 `anneau-queue` (région de Mars appauvrie, 6 × 0,025 M⊕ entre 1,15 et 1,75 UA,
  Izidoro et al. 2014), 113–124 `anneau-queue-eejs` (idem + Jupiter et Saturne à e = 0,1, Raymond et al. 2009),
  125–132 `anneau-eejs`. 60 Ma en **quatre étapes de 5 h 20** reprenables ; bilan après chaque étape dans
  `app/public/labo/planetes/sim/ensemble-mars-101-132/` (`bilan.txt`, meilleur calcul), sans promotion.
  **Fin estimée : 16/12 vers 02:30 UTC** (plus tôt si toutes les graines finissent avant l'étape 4).
- **Critère de promotion** (au lundi suivant, 21/12) : un calcul qui passe D02–D04 sur la page servie **avec
  une Vénus et un Mars plus justes** que g64 (écart de l'assembleur plus petit, Mars présent entre la Terre et
  2 UA), puis 26/26 ; alors `donnees/accretion.*` ← ce calcul, Vénus et Mars nommées.
Prochaine étape : le maître revérifie 26/26 et publie. Lundi 21/12 : relever `ensemble-mars-101-132/bilan.txt`,
promouvoir selon le critère ci-dessus.

## S3 — Terre, continents
Étape : passage 2 (23/11) ; la suite est S3b, même page.

## S3b — Terre en mécanique des roches (`chantier/terre-mecanique`)
**Publié le 07/12 (maître de secours)** : labo/terre, 540 Ma → aujourd'hui, 28/28 contrôles revérifiés
par le maître sur la page servie (46ada17) ; planche terre-5. Remplace la publication du 24/11 (17/17).
Prochaine étape (relancé le 07/12 7 h 30) : étape 2, 1,8 Ga → 540 Ma (13/17 à l'essai) ; défauts vus à la
revue d'usage du 07/12 à transformer en contrôles (carreaux pâles des mers peu profondes à 445 Ma, fenêtres
rouges répétées du patchwork des sols, brume des verts en vue rapprochée).

## S4 — Climat et glaces
Étape : attend S3.

## S5 — Vie
Étape : attend S4.

## S6 — Humanité
Passage 9 publié (34/34, noms d'avant 1800 francisés ; dossier identique sur `main` et la branche, constaté le
07/12). Question ouverte de l'agent : HYDE 3.3 inaccessible (page anti-robots d'Utrecht) ; HYDE 3.2.1 gardé,
rien ne bloque. Prochaine étape : jonction avec le globe de S3.

## S7 — Alpes
Étape : passage 3 publié (23/11).

## S7b — Orogenèse géodynamique (`chantier/orogenese`)
Étape (07/12) : page servie 37/37, revérifiée par le maître. **Publication retenue par la revue d'usage
du maître (07/12, 7 h UTC)** : dans le cadre resserré, à −5 Ma, de la mer à −843 m et −704 m à 35–70 km
à l'est et au nord-est de Grenoble (Belledonne, Beaufortain) — les Alpes occidentales internes et les massifs
cristallins externes sont émergés depuis l'Oligocène ; à −2,7 Ma, encore un bras de mer au sud de Grenoble.
Aucun contrôle ne le voit (R9 ne sonde que Grenoble et Lyon). Noms des villes blancs sur relief clair
(beige) peu lisibles à −2,7 Ma. → Deux contrôles à écrire, montrés en échec, puis la correction (relancé le
07/12 7 h 30).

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
- 30/11 matin : publiés S6 passages 7–8 (32/32). Limite 5 h de 8 h 10 à 12 h 30 ; 12 h 45 reprise S6 (noms d'avant 1800), S3b (fidélité), S7b (D2, D5, R1, R3). S1 : disque à 2 165 ans simulés seulement, P09 en attente.
- 07/12 1 h UTC : maître de secours ; S7b, S3b, S1 relancés (fin vers 2 h 45, ÉTAT de main non mis à jour).
- 07/12 7 h UTC : maître de secours. Revérifiés : S3b 28/28 → **labo/terre publié** ; S7b 37/37 mais retenu
  par la revue d'usage (mer sur Belledonne à −5 Ma) ; S1 18/19 (P09). S7b, S3b, S1 relancés.
- 07/12 13 h UTC : maître de secours. **labo/soleil publié** (19/19 revérifiés). S6 passage 9 déjà en ligne.
  S3b sans commit depuis la relance de 7 h 30 ; S7b : R14 rouge, balayage 12 déposé à 8 h 18. Relancés : S7b, S3b, S2.
