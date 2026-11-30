# 0042 — Profil de graphe typé de justification d'assurance

**Statut :** profil machine-vérifiable proposé ; aucune adoption normative.  
**Issue :** #69.  
**Date :** 2026-11-30.  
**English :** [0042 — Typed assurance justification graph profile](0042-typed-assurance-justification-graph.md).

## 1. Objectif

La spécification 0005 et l'architecture 0021 définissent le vocabulaire d'assurance et la sémantique proposée des arguments et de la fraîcheur. La PR #229 a ajouté des exemples de chaînes mixtes. Il manquait une tranche exécutable qui empêche de rattacher une preuve à une revendication avec une méthode incompatible ou une révision de sujet différente.

Ce profil ajoute :
- `formal/schemas/assurance-justification-graph.schema.json` ;
- le graphe synthétique `formal/fixtures/assurance-justification-graph.example.json` ;
- l'auditeur sémantique `scripts/audit-assurance-justification.py` ;
- des tests unitaires positifs et adversariaux.

Il s'agit d'un contrat volontairement restreint, pas d'un nouveau métamodèle d'assurance ni de l'implémentation du graphe d'argument complet de l'architecture 0021.

## 2. Structure des enregistrements

Un graphe contient :
- un identifiant stable de graphe et le contexte dépôt/candidat ;
- des revendications avec identifiant stable, type, proposition, révision exacte de l'artefact, portée, classes de méthodes admissibles, identifiants de preuves requises, hypothèses structurées et limites ;
- des éléments probants avec classe de méthode, révision exacte de l'artefact, portée, résultat, hypothèses, limites, outil et provenance ;
- des liens explicites `supports` ou `refutes`, chacun accompagné d'une justification.

Les hypothèses conservent un identifiant, un énoncé, une source, un responsable, une portée, une validité et une condition de réfutation. Elles ne deviennent pas des preuves et ne peuvent pas être supprimées silencieusement par un résumé.

## 3. Admissibilité méthode-revendication

Le profil actuel restreint volontairement la correspondance :

| Méthode de l'élément probant | Type de revendication autorisé par ce profil | Ce qui n'est pas impliqué |
|---|---|---|
| Exécution empirique (tests unitaires/intégration/propriétés/analyse statique) | Propriété d'implémentation à portée limitée | Correction universelle, propriété du modèle, théorème ou conformité |
| Model checking | Propriété du modèle | Comportement de l'implémentation ou théorème non borné |
| Vérification de programme / preuve de théorème | Propriété de modèle, théorème formel ou propriété d'implémentation, uniquement pour le sujet exact et la portée déclarée | Interprétation normative ou acceptation |
| Conformité d'implémentation | Conformité | Preuve du modèle source lui-même |
| Fidélité normative | Fidélité normative | Autorité d'adopter la source normative |
| Acceptation | Décision d'acceptation | Vérité de toutes les revendications techniques |

L'auditeur rejette les incompatibilités méthode/type, les différences de révision du sujet entre preuve et revendication, les liens incohérents avec le résultat, les méthodes non admissibles, les références inconnues et les preuves requises non liées.

Le statut d'une revendication est rapporté comme `supported-by-declared-evidence`, `refuted`, `conflict`, `unknown` ou `incomplete`. Ce statut est un résultat du graphe déclaré ; il ne constitue ni une affirmation de vérité, ni une détermination de fraîcheur, ni une décision d'acceptation.

## 4. Invariants et cas négatifs

La suite de tests inclut :
1. un graphe mixte valide avec revendications séparées de model checking et de test d'implémentation, plus une revendication de conformité non résolue ;
2. une tentative de promouvoir un test unitaire en preuve d'une propriété du modèle ;
3. une preuve liée à une autre révision du modèle ;
4. un lien `supports`/`refutes` contredisant le résultat de la preuve ;
5. une preuve requise manquante ;
6. un soutien et une réfutation simultanés conservés comme conflit ;
7. une méthode d'acceptation appliquée à une revendication technique de modèle.

Le profil n'infère aucune relation à partir de la proximité, de l'ordre narratif ou d'une étiquette agrégée. Une revendication de conformité sans preuve de conformité reste inconnue, même si le modèle et l'implémentation disposent chacun d'éléments favorables.

## 5. Validation

Exécuter :

```sh
python3 scripts/validate-formal-fixtures.py --root .
python3 scripts/audit-assurance-justification.py formal/fixtures/assurance-justification-graph.example.json --pretty
python3 -m unittest discover -s tests -p 'test_assurance_justification.py' -v
python3 -m unittest discover -s tests -p 'test_formal_fixture_validation.py' -v
cd formal/tla && java -cp tla2tools.jar tlc2.TLC -config GovCheckAssurance.cfg tlc2.TLC -config GovCheckAssurance.cfg GovCheckAssurance
```

Le validateur de schéma vérifie la structure Draft 2020-12. L'auditeur sémantique vérifie les liens typés et l'identité exacte du sujet. Ces outils sont complémentaires et aucun ne prouve l'adéquation sémantique de la portée, la vérité des éléments probants, l'autorité, la fraîcheur, la complétude du graphe ou l'acceptation.

## 6. Limites délibérées et prochaine décision

- La décomposition revendication-revendication, l'acyclicité du graphe, la fermeture transitive des preuves et la fraîcheur/invalidation restent dans l'architecture 0021/TLA+ ; le nouvel auditeur ne les recalcule pas indépendamment.
- Le modèle TLA+ d'assurance vérifie désormais la même correspondance d'admissibilité méthode/type pour son fixture concret à deux revendications. Il vérifie les rattachements directs des preuves, et non chaque ancêtre de la fermeture transitive : un test unitaire peut soutenir une sous-revendication d'implémentation sans être réinterprété comme preuve de la revendication de modèle parente. L'invariant est volontairement statique ; il n'ingère pas encore des graphes JSON arbitraires et ne prouve pas l'équivalence extensionnelle de l'auditeur Python et du modèle TLA+.
- L'admissibilité des méthodes est un profil proposé. Elle ne décide pas si chaque dépôt doit l'utiliser ni si un mainteneur peut définir d'autres classes de méthodes.
- Le schéma existant d'évaluation d'assurance du package n'est pas remplacé ni durci silencieusement.
- La spécification 0005 et ce profil restent proposés. Aucune politique d'acceptation, régime d'autorité ou enforcement du dépôt n'est adopté par ce document.

L'issue #69 reste ouverte pour la décision du mainteneur sur le contrat normatif méthode/revendication et son intégration au modèle d'assurance. L'implémentation et les tests rendent la proposition examinable et réfutable sans prétendre que le travail de conception vaut adoption.
