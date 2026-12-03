# Mapping de raffinement : modèle intégré autorité/gouvernance vers le modèle-pont positionné

**Statut :** mapping de raffinement candidat explicite ; sa propriété temporelle est configurée pour validation TLC. Périmètre limité aux deux spécifications GovCheck nommées ici.  
**Date :** 2026-12-01  
**Modèle source :** [R-272](../references.fr.md#r-272).

## 1. Cible abstraite

La cible est [R-270](../references.fr.md#r-270), `GovCheckAuthorityGovernancePositionBinding`, étendue par un événement abstrait `RecordEvaluation`. Les détails de l'évaluation sont volontairement abstraits, mais l'événement consomme une position du journal partagé et préserve le type d'événement.

La source concrète est [R-271](../references.fr.md#r-271), `GovCheckAuthorityGovernanceComposition`, qui ajoute l'identité d'évaluation, le candidat, les révisions de gouvernance de base/résultante et la liaison évaluation-décision.

## 2. Projection d'état

Le module de raffinement utilise une projection explicite :

- principal d'autorité, révision d'autorité, historique d'autorité, révision/historique de gouvernance, position, décision en attente et identifiants de décisions annulées/publiées sont projetés par identité ;
- chaque décision concrète est projetée vers l'enregistrement-pont `<<id, actor, authorityRevision, priorGovernance, resultingGovernance, decisionPosition>>` ;
- chaque événement concret du journal est projeté vers l'enveloppe-pont `<<position, kind, actor, authority, authorityRevision, governanceRevision, decision>>` ;
- l'`history` du pont est projeté depuis les types d'événements ordonnés du journal ;
- les enregistrements d'évaluation sont des états cachés.

La projection préserve les positions logiques et n'utilise pas l'ordre des commits Git.

## 3. Correspondance de simulation

La transition concrète d'évaluation se projette vers `RecordEvaluation` du pont. Amendement d'autorité, autorisation de gouvernance, publication et annulation se projettent vers leurs transitions-ponts. Les champs supplémentaires d'évaluation sont cachés ; les projections de décision et de journal préservent les champs nécessaires au contrat abstrait.

Le module de raffinement définit `CompositionRefinesBridge == Bridge!Spec`, et la configuration TLC vérifie cette propriété en explorant la composition concrète `Spec` comme modèle. TLC vérifie donc que chaque comportement concret exploré, après projection, satisfait la spécification-pont, relation de transition et stuttering inclus. L'implication est portée par le paramétrage du model checker (`Spec` comme spécification explorée), plutôt que par une implication temporelle contenant une formule d'action.

## 4. Limites

Ce raffinement ne concerne que le modèle intégré candidat vers le modèle-pont positionné. Il ne prouve pas que les modules autonomes existants `GovCheckAuthority` ou `GovCheckGovernanceApplicability` raffinent le modèle intégré. Il n'établit pas non plus un raffinement vers l'adaptateur intermodèle ou l'implémentation du dépôt.

Le mapping et sa vérification TLC finie ne constituent pas un théorème non borné. La relation composants-concrets vers composition reste une obligation distincte.

## 5. Mapping composant supplémentaire : Authority

Le même module de raffinement projette l'historique d'autorité intégré vers le composant existant `GovCheckAuthority` :

- le principal courant est projeté par identité ;
- `currentAuthorityRevision` correspond au `currentRevision` du composant ;
- chaque entrée de genèse/amendement est reconstruite dans le format d'enregistrement du composant ;
- l'acteur de l'amendement provient de l'événement correspondant du journal partagé, et le principal précédent de l'entrée antérieure de l'historique d'autorité.

La propriété `CompositionRefinesAuthority == Authority!Spec` est configurée en parallèle de celle du modèle-pont. Elle vérifie que les événements de gouvernance/évaluation stutter dans l'abstraction Authority et que les amendements d'autorité préservent la sémantique de transition du composant.

Il s'agit toujours d'une vérification de modèle bornée. Elle ne relie pas encore le composant GovernanceApplicability existant au modèle intégré.
