# Programme de la semaine

Semaine du : 2026-12-14
Statut : PLAFOND
<!-- Statuts : EN COURS (le maître de la semaine travaille) · PLAFOND (90 % atteint, point envoyé, plus rien jusqu'au lundi) · ATTENTE (programme pas encore défini par Marc) -->

## Cycle hebdomadaire (Marc, 14/12/2026)

1. **Lundi** : Marc envoie retours et directives. La session qui les reçoit définit le programme ci-dessous, remet le registre de BUDGET.md à zéro et passe le statut à EN COURS.
2. **Du lundi au dimanche** : la tâche planifiée « maître de la semaine » avance seule sur ce programme, par lots, y compris après les coupures de 5 h, sans rien demander d'évident à Marc.
3. **À 90 % de la réserve hebdomadaire** (registre de BUDGET.md, ou première erreur de limite hebdomadaire) : le maître s'arrête, envoie le point d'avancement (lien de la dernière intégration complète et de la dernière page publiée de chaque chantier, ce qui a avancé, ce qui attend Marc) et passe le statut à PLAFOND.
4. **Dimanche soir**, si le point n'est pas encore parti : la tâche « point du dimanche » l'envoie, pour que Marc l'ait le lundi matin.

## Programme de la semaine du 14/12 (dans l'ordre)

1. ✅ (publié le 14/12, 46/46) **S6b densité humaine** (branche chantier/humanite) : passage 2 en cours (C42 sur 1 000 ans glissants, D-54 ; étiquettes sans chevauchement ; villes Stadestér ; workflow). Publier labo/humanite dès que tout est vert.
2. ✅ (passage 2 publié le 14/12, 24/24 + 81/81 ; reste : sortir d'une scène en pinçant, brouillard orangé entre 5 000 et 500 al) **S9 intégration** (branche chantier/integration) : passage 2 — centre de la Galaxie qui sature en blanc ; relais sans fondu entre la Voie lactée de la carte et celle de la descente, et entre la vue verticale des Alpes et la vue oblique ; pincer dans la plage d'un arrêt ; fluidité. Publier labo/integration à chaque étape verte.
3. ✅ (publié le 14/12, 26/26 : Théia c entière ; Vénus et Mars non promus, aucun calcul ne passe D02–D04 jusqu'au bout) **S2 planètes** (branche chantier/planetes), s'il reste du budget : promouvoir Théia variante c (sorties dans sim/theia/sorties/c) ; Vénus et Mars si un calcul 69–100 passe D02–D04.
4. ✅ (passage 3 publié le 15/12, 27/27 + 81/81 ; voile TNG50 encore visible au-dessus de 8 000 al, hors plage demandée) **S9 passage 3** : sortir d'une scène en pinçant (retour à l'arrêt du dessus) ; brouillard orangé entre 5 000 et 500 al (TNG50 sans détail sous 1 kpc : passer la main aux étoiles HYG et à un fond de disque plus fin, sans fondu de formes). Publier si tout est vert.
5. ✅ (lancé le 15/12 04:26 UTC, run 49463086099, graines 101–132, fin ≈ 16/12 02:30 UTC, sorties dans labo/planetes/sim/ensemble-mars-101-132/ ; promotion lundi 21/12) **S2 calcul** : lancer sur GitHub Actions un nouvel ensemble REBOUND ciblé Vénus/Mars, prolongé jusqu'à 60 Ma (calcul sans jetons) ; promotion au lundi suivant si un calcul passe D02–D04.
6. ✅ (publié le 15/12, 51/51 : même globe que labo/terre, ponts de terre à 21 ka) **S6b passage 3** : jonction de la page humanité avec le globe de la Terre (S3), sans casser les 46 contrôles.
7. Rien d'autre sans directive de Marc (Soleil élargi, orogenèse scientifique, finition de la Terre : semaine prochaine).

## Point d'avancement

(rempli par le maître au plafond, le 15/12 vers 9 h 45 UTC ; registre à ≈ 90 %)

Intégration complète (zoom de l'univers aux Alpes) : https://vernetmarc-glitch.github.io/lheure-de-senivrer/labo/integration/
Humanité : https://vernetmarc-glitch.github.io/lheure-de-senivrer/labo/humanite/
Planètes : https://vernetmarc-glitch.github.io/lheure-de-senivrer/labo/planetes/
Terre : https://vernetmarc-glitch.github.io/lheure-de-senivrer/labo/terre/
Orogenèse : https://vernetmarc-glitch.github.io/lheure-de-senivrer/labo/orogenese/

Ce qui a avancé : les six objectifs du programme sont faits.
- Intégration (3 passages) : le centre de la Galaxie ne sature plus, les relais se font sans fondu, on entre et on sort d'une scène en pinçant, plus de brouillard orangé entre 5 000 et 500 années-lumière (27/27 + 81/81). Reste un voile au-dessus de 8 000 al.
- Humanité : densité fondée sur HYDE et les dates radiocarbone, maximum au Croissant fertile à −10 000, toutes les populations nommées, villes datées ; et maintenant posée sur le même globe que la Terre, avec les ponts de terre de la dernière glaciation (51/51).
- Planètes : Théia entière (26/26). Un nouveau calcul Vénus/Mars de 32 simulations jusqu'à 60 Ma tourne sur GitHub, fin le 16/12 ; tri lundi 21/12.

Ce qui attend Marc :
- Orogenèse : le contrôle D4 ne tient plus avec des vallées justes. Proposition : le mesurer sur la forme du relief (altitude moins sa moyenne sur 20 km), même seuil 0,3 ; sinon seuil 0,4.
- Les directives de la semaine prochaine (Soleil élargi, orogenèse scientifique, finition de la Terre) et la lecture de la jauge pour recaler le budget.
