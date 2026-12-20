# Candidat de cycle de vie pour les évaluations asynchrones — 2026-12-04

**Statut :** modèle fini exploratoire ; il ne constitue ni une sémantique de cycle de vie adoptée ni un raffinement déjà établi de `GovCheckLifecycle`.

## Problème

Le modèle de cycle de vie existant traite l'évaluation comme une transition atomique. Il ne représente pas une évaluation qui démarre sur un instantané donné du candidat et des preuves, puis se termine après une modification de la base, du candidat, de la gouvernance, de la spécification ou des preuves.

## Modèle

`formal/tla/GovCheckLifecycleAsync.tla` sépare :

- `StartEvaluation` : capture le tuple courant exact et l'instantané des preuves, enregistre l'auteur du candidat comme évaluateur et alloue un identifiant d'exécution non réutilisable ;
- `CompleteEvaluation` : n'accepte le résultat que si les deux instantanés correspondent toujours ; sinon, enregistre `LateEvaluationDiscarded` et maintient le cycle de vie à l'état périmé ;
- `CancelEvaluation` : empêche une exécution annulée de se terminer ultérieurement ;
- `PublishEvidence` et `ChangeInputs` : peuvent intervenir pendant une exécution sans réécrire son instantané initial ;
- `Approve`, `Accept` et `Apply` : exigent une évaluation terminée et actuelle, tout en distinguant les rôles d'auteur/évaluateur et de réviseur.

L'auto-approbation est désactivée dans la configuration vérifiée. Le modèle contient une constante explicite `SelfApprovalExceptionEnabled` : toute exception future devra donc résulter d'un choix explicite du modèle, et non d'un repli implicite.

## Propriétés vérifiées

La configuration vérifie la correction des types, la liaison aux instantanés, le rejet d'une fin tardive pour la revue/l'acceptation courante, la correction de l'acceptation et de l'application, le blocage en présence de preuves non résolues, l'absence d'application implicite, la séparation entre approbateur et auteur/évaluateur, ainsi que l'historique append-only.

## Résultat fini et bornes

Le workflow épinglé sur TLC 1.7.4 a réussi SANY et TLC sur le modèle configuré : **12 844 états générés, 5 858 états distincts explorés, aucun contre-exemple**.

La configuration borne volontairement l'exploration à une seule exécution active, un seul identifiant d'exécution non réutilisable, une obligation, deux identités de candidat, une seule valeur de base/gouvernance/spécification et un historique de six événements. Il s'agit d'un modèle témoin centré sur les courses, pas d'un modèle d'ordonnanceur de production.

## Ce qui n'est pas revendiqué et travaux suivants

Ce résultat ne couvre ni plusieurs workers/exécutions simultanés, ni les partitions réseau, ni l'expiration liée à l'horloge, ni la révocation de preuves, ni les courses entre réviseurs, ni l'application concurrente, ni la suite historique de mutants L1/L2/L3/L5. Il ne prouve ni le raffinement du modèle de cycle de vie atomique ni la conformité d'une implémentation.

Suite : introduire des identités de preuves versionnées, modéliser plusieurs évaluations en vol et les approbations périmées, ajouter expiration/révocation et courses d'application, puis définir et tuer les mutants ciblés avec des contre-exemples imputables à la garde concernée.

## Vérifications de mutation ciblées

Le modèle asynchrone conserve désormais le résultat d'une évaluation terminée comme résultat relatif à son instantané initial lorsque les entrées courantes changent. Le cycle de vie passe à `Stale`, les approbations non engagées sont effacées, mais l'ancien tuple accepté est conservé comme décision historique. Les tentatives tardives de `Accept` et `Apply` deviennent ainsi explicites : l'acceptation doit revérifier l'instantané de l'évaluation, et l'application doit revérifier le tuple accepté par rapport au tuple courant.

La suite de mutation CI retire une garde à la fois et exige que TLC signale la violation de l'invariant correspondant :

| Mutant | Garde retirée | Invariant attendu |
|---|---|---|
| L1 | Résultat Pass à l'acceptation | `AcceptanceSoundness` |
| L2 | Correspondance de l'instantané à l'acceptation | `AcceptanceSoundness` |
| L3 | Autorisation du réviseur | `ApprovalAuthorization` |
| L5 | Correspondance tuple accepté/courant à l'application | `ApplicationSoundness` |

L3 inclut un acteur qui ne figure pas parmi les réviseurs autorisés, et l'invariant de types limite les approbations aux acteurs. C'est donc l'invariant dédié d'autorisation qui doit tuer le mutant, et non une erreur de type. Chaque exécution vérifie le nom de l'invariant violé ; une erreur de parsing, un échec d'outil, une violation sans rapport ou un mutant survivant fait échouer le job.

Ces mutations testent l'utilité des gardes dans cette abstraction finie. Elles ne prouvent ni le raffinement de l'implémentation ni la correction d'un ordonnanceur de production.
