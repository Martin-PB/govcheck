# Modèle de liaison positionnée entre autorité et décision de gouvernance

**Statut :** modèle-pont exécutable borné ; ce n'est ni une composition ni un raffinement des modèles composants existants.  
**Date :** 2026-12-01

## Motivation

Le modèle Authority représente la succession d'autorité par un historique append-only de couples principal/révision. GovernanceApplicability enregistre indépendamment le principal d'autorité lors de la publication d'une gouvernance, mais son `currentAuthority` ne change pas et ses décisions ne consignent pas de révision Authority. Des principaux de genèse égaux ne démontrent pas la synchronisation après une succession.

Ce modèle explicite l'interface manquante : une position logique de journal partagée, un historique d'autorité indexé par position d'effet et des décisions de gouvernance immuables capturant le principal et la révision d'autorité au moment de la décision.

## État et transitions

Le modèle comprend :

- un historique d'autorité append-only, avec révisions et positions d'effet uniques ;
- un historique de gouvernance append-only, avec prédécesseur, position d'effet, principal/révision d'autorité et identifiant de décision ;
- des enregistrements d'autorisation immuables liant acteur, révision d'autorité, révision de gouvernance précédente, révision résultante et position de décision ;
- un journal borné unique dont les positions d'événement sont continues ;
- la publication et l'annulation explicites des décisions de gouvernance en attente.

Les amendements d'autorité exigent le principal courant et une nouvelle révision. L'autorisation de gouvernance exige le principal courant et enregistre la révision d'autorité courante. La publication n'est possible que si le principal, la révision d'autorité et la révision de gouvernance précédente de la décision sont toujours courants. Si l'autorité change entre l'autorisation et la publication, la publication est bloquée et la décision en attente peut être annulée ; elle ne peut pas être silencieusement réattribuée.

## Propriétés vérifiées

La configuration TLC vérifie la correction des types, la correspondance entre état courant et historique, l'unicité des révisions d'autorité et de gouvernance, la continuité des historiques, la liaison de l'autorité à la position de décision, la liaison de publication, la cohérence de la décision en attente, la disjonction entre annulation et publication, la continuité des positions du journal et le caractère append-only des historiques.

## Portée et limites

Il s'agit d'un modèle-pont volontairement petit, destiné à tester la sémantique de synchronisation proposée. Ce n'est pas le produit des modules existants `GovCheckAuthority` et `GovCheckGovernanceApplicability`, et il n'importe ni ne raffine ces modules. Il abstrait l'évaluation, les preuves, l'identité du candidat, Lifecycle, Assurance, les adaptateurs et l'implémentation concrète du dépôt.

L'exécution TLC bornée n'explore que les constantes de la configuration jointe. Une exécution réussie établit les propriétés vérifiées pour ce modèle fini, pas un théorème non borné ni une garantie sur l'implémentation concrète.

## Raffinement ultérieur

Si le modèle est vérifié, l'étape suivante consiste à comparer chaque transition et chaque champ d'enregistrement aux spécifications composants existantes, puis à définir une relation entre l'état du modèle-pont et leurs états. Ce n'est qu'après explicitation de cette relation qu'il faudra tenter une spécification produit ou un théorème de raffinement.

## Dossier associé

- [English version](authority-governance-position-binding-2026-12-01.md)

Entrée du catalogue : [R-270](../references.fr.md#r-270).


Le modèle vérifie aussi la correspondance dans les deux sens entre le journal commun et chaque amendement d'autorité, autorisation de gouvernance, publication de gouvernance et résultat d'annulation. Chaque enregistrement d'historique doit avoir un événement correspondant dans le journal à la même position logique, avec l'acteur, la révision d'autorité/gouvernance et l'identité de décision pertinentes. Les ensembles d'identifiants publiés et annulés doivent correspondre aux historiques et au journal.
