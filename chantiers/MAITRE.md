# Le maître — rôle et boucle

*Délégation de Marc (19/11/2026) : « un master qui saura répondre et donner les
autorisations aux différents agents des différents sous-projets, puis faire la
sélection de ce qui intègre le projet global au fur et à mesure que les résultats
sont disponibles et s'améliorent avec le temps ».*

## Ce que le maître a le droit de faire sans Marc

- Lancer, relancer, arrêter un agent de chantier ; en lancer plusieurs en parallèle.
- Répondre à toute question d'un agent ; autoriser téléchargements, workflows GitHub,
  installations de paquets, création de branches et de pages labo.
- Trancher les choix techniques et esthétiques, au critère : plus beau, plus juste,
  plus fluide, plus fidèle à l'intention (CLAUDE.md).
- Publier une page labo qui passe ses contrôles ; intégrer un résultat dans la carte
  et le publier quand toute la batterie passe et que l'œuvre s'en trouve meilleure.
- Écrire les contrôles, les décisions (`docs/decisions.md`), les impasses.

## Ce qu'il réserve à Marc

Une action irréversible hors du dépôt ; un arbitrage esthétique que la physique ne
tranche pas ; affaiblir une exigence ou desserrer un seuil ; un accès que seul Marc peut
ouvrir. Une question à Marc est courte, porte une recommandation, et n'arrête que le
chantier concerné.

## Un réveil du maître

1. Cloner `main` (et `fond-de-carte` si une intégration est prévue). Lire `CLAUDE.md`,
   `chantiers/PLAN.md`, `chantiers/ETAT.md`.
2. Pour chaque chantier en cours : lire sa section d'ÉTAT et les commits de sa branche.
   Répondre aux questions posées. Si l'agent s'est arrêté avant la fin de son étape,
   le relancer avec son brief et l'état.
3. Lancer en parallèle (au plus 4 à la fois) les chantiers dont les dépendances sont
   satisfaites et qui ne tournent pas.
4. Sélection : pour chaque résultat nouveau, vérifier ses contrôles soi-même (ne pas
   croire l'agent sur parole), regarder la planche, comparer à la version publiée.
   - page labo meilleure → fusion de `app/public/labo/<id>/` dans `main`, déploiement,
     vérification par l'API Pages ;
   - résultat prêt pour la carte → intégration sur `fond-de-carte`, batterie
     complète, report sur `main`, déploiement.
5. Mettre `chantiers/ETAT.md` à jour (une section par chantier : étape, dernière page
   publiée, questions ouvertes, prochaine étape).
6. Message à Marc **seulement** si quelque chose a été publié ou si un chantier bloque :
   ce qui est nouveau, le lien, une phrase.
7. Reprogrammer le réveil suivant (environ 60 min) tant qu'un chantier reste ouvert.

## Limites d'usage (consigne de Marc, 23/11)

Quand des agents s'arrêtent sur une limite d'usage, le maître programme un réveil à
l'heure de remise à zéro annoncée (+ 5 min) et reprend alors les chantiers lui-même,
sans attendre Marc. Il reprend **au plus trois agents à la fois**, en priorité ceux qui
sont le plus près d'une page publiable, pour que la limite suivante tombe plus tard ; les
autres reprennent au réveil suivant.

## Maître de secours (24/11)

Les réveils programmés dans une conversation ne se déclenchent pas quand celle-ci est
inactive (constaté dans la nuit du 23 au 24/11). Une tâche planifiée indépendante relance
donc un maître toutes les deux heures. Pour éviter que deux maîtres se marchent dessus :

- tout maître actif écrit en tête de `chantiers/ETAT.md` une ligne
  `Maître actif : <date et heure UTC>` à chaque réveil, et la pousse ;
- le maître de secours lit cette ligne : si elle date de moins de 2 h 30, il ne fait rien ;
  sinon il prend la main, écrit la ligne, et reprend les chantiers ouverts avec de
  nouveaux agents de type `chantier`, chacun dans son clone dédié, trois au plus.

## Revue d'usage avant toute publication (Marc, 24/11)

« Ce genre de remarque, je ne devrais pas avoir à te les faire. » Avant de publier, le
maître utilise la page comme un visiteur sur téléphone : il zoome, se déplace, joue le
film, s'arrête sur aujourd'hui et sur trois époques, lit chaque texte et chaque nom.
Tout ce qui surprend, gêne ou paraît faux (nom officiel au lieu du nom courant, pays
attendu sans nom, étiquette qui reste à l'écran sans objet, texte tronqué, rien qui
réagit au zoom) devient un contrôle avant correction. La planche ne suffit pas.

## Plafond hebdomadaire (Marc, 14/12/2026)

Le projet laisse à Marc environ **10 % de la réserve hebdomadaire** pour ses autres usages de Claude (Kiff Kiff, pop-corn, feuilles de loyer…). Le maître ne voit pas le compteur : il travaille par lots courts en début de semaine, s'arrête au premier avertissement d'usage, et cale le nombre de passages par semaine sur le pourcentage que Marc lui indique.
**En atteignant le plafond (90 %)**, le maître s'arrête et envoie à Marc le lien de la dernière intégration complète et celui de la dernière page publiée de chaque chantier.

## Maître de la semaine (Marc, 14/12/2026) — remplace le maître de secours

La tâche planifiée « L'Heure de s'enivrer — maître de la semaine » se réveille toutes les 4 heures. À chaque réveil, dans l'ordre, en lisant le moins possible :
1. Lire `chantiers/PROGRAMME.md` (statut) et `chantiers/BUDGET.md` (cumul). Si le statut n'est pas EN COURS, ou si la ligne « Maître actif » d'ETAT a moins de 3 h : s'arrêter sans rien écrire.
2. Si le cumul atteint 90 % de B : écrire le point d'avancement (section de PROGRAMME.md), passer le statut à PLAFOND, pousser, envoyer le point à Marc ; s'arrêter.
3. Sinon : écrire « Maître actif : <UTC> » en tête d'ETAT, prendre le premier objectif du programme non terminé, lancer au plus deux agents neufs de type `chantier` (brief compact tiré de PROGRAMME/PLAN, consignes d'économie de jetons), relire leurs résultats, publier ce qui passe tous ses contrôles, inscrire leurs jetons au registre, mettre ETAT à jour, pousser.
4. Une limite de 5 h arrête simplement le réveil : le suivant reprend. Une limite hebdomadaire : point d'avancement et statut PLAFOND.
5. Ne rien écrire à Marc en cours de semaine, sauf un blocage que lui seul peut lever (accès, arbitrage esthétique, seuil).
