# Modèle intégré des transitions autorité/gouvernance

**Statut :** candidat de spécification intégrée ; ce n'est pas un produit/raffinement des modules composants existants.  
**Date :** 2026-12-01  
**Modèle :** `formal/tla/GovCheckAuthorityGovernanceComposition.tla`.

## Objet

Le modèle-pont positionné ([R-270](../references.fr.md#r-270)) représente la succession d'autorité et la liaison des décisions de gouvernance, mais abstrait l'enregistrement d'évaluation. Ce modèle ajoute un cycle borné d'évaluation/autorisation/publication de gouvernance aux mêmes sémantiques synchronisées d'autorité et de journal.

Il vise à exposer le parcours complet autorité→décision de gouvernance dans un système de transitions unique avant de tenter un produit formel des modules existants.

## État et transitions inclus

Le modèle comprend :

- un historique append-only des principaux/révisions d'autorité ;
- un historique append-only des révisions de gouvernance ;
- des évaluations liées au candidat, à la gouvernance de base et à la gouvernance résultante ;
- des autorisations immuables liées à l'évaluation, à l'acteur, à la révision d'autorité, aux révisions de gouvernance et à la position de décision ;
- un journal logique unique à positions continues ;
- les transitions d'amendement d'autorité, d'évaluation, d'autorisation, de publication et d'annulation.

Les amendements d'autorité et les événements de gouvernance consomment la même position logique. La publication exige que l'acteur autorisé et la révision d'autorité restent courants, ainsi que la révision de gouvernance précédente. Si l'autorité change après l'autorisation, la publication est désactivée ; la décision en attente doit être explicitement annulée.

## Invariants vérifiés

La configuration TLC vérifie la correction des types, la correspondance état courant/historique, l'unicité des révisions d'autorité et de gouvernance, la séparation des domaines de révision, la projection d'autorité à la position de décision, la liaison évaluation/décision, la liaison de publication au même principal/révision et à la gouvernance précédente, et la correspondance entre chaque enregistrement d'évaluation/décision/historique et son événement de journal. Elle vérifie aussi la continuité des positions, l'exclusivité des résultats publication/annulation et le caractère append-only des historiques.

## Limites

Ce module est un candidat de spécification intégrée autonome. Il n'importe ni n'instancie `GovCheckAuthority` ou `GovCheckGovernanceApplicability`, et ne prouve pas que leurs relations de transition existantes raffinent ce modèle. Le modèle d'évaluation est simplifié : actualité des preuves, statut d'assurance, révocation, sémantique de conflit/inconnu et application Lifecycle ne sont pas inclus.

Une exécution TLC réussie ne s'applique qu'à la configuration finie. Une projection d'état candidate de ce modèle intégré vers le modèle-pont positionné est définie sous [R-272](../references.fr.md#r-272), avec une vérification TLC de propriété temporelle configurée. Elle ne relie pas les modules composants autonomes existants à ce modèle intégré. L'étape suivante reste un produit synchronisé réutilisant ou raffinant les relations de transition réelles des composants, tout en conservant les modèles composants autonomes comme contrôles de régression.

Entrée du catalogue : [R-271](../references.fr.md#r-271). [Version anglaise](authority-governance-integrated-model-2026-12-01.md).
