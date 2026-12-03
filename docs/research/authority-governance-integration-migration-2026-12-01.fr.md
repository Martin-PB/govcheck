# Intégrer le modèle-pont aux modèles composants d'autorité et de gouvernance

**Statut :** séquence d'intégration proposée ; non adoptée et ne constituant pas une preuve de raffinement.  
**Date :** 2026-12-01  
**Modèle associé :** [R-270](../references.fr.md#r-270), le modèle-pont positionné borné.

## 1. Problème

Le modèle-pont vérifie désormais un journal logique partagé, la succession d'autorité, des décisions de gouvernance immuables, la liaison de publication, l'annulation et la correspondance entre historiques et événements du journal. Les modèles composants existants ne partagent pas encore ces sémantiques :

- `GovCheckAuthority` possède un historique append-only d'amendements, mais pas de position logique partagée.
- `GovCheckGovernanceApplicability` possède sa propre `position` et son historique de gouvernance, mais son `currentAuthority` reste fixé à la genèse.
- Les décisions de gouvernance enregistrent l'acteur et la révision de gouvernance, mais pas la révision d'autorité.
- Les événements d'autorité et de gouvernance ne sont pas représentés dans un journal commun.

Le modèle-pont constitue donc uniquement une spécification d'interface candidate. Les étapes suivantes décrivent le chemin d'intégration contrôlé le plus réduit.

## 2. Ajouts de données requis

### 2.1 Enregistrements d'amendement d'autorité

Ajouter une position logique explicite à chaque enregistrement d'historique Authority :

- `effectivePosition` ;
- `revision` ;
- `priorAuthority` et `nextAuthority` ;
- `actor` ;
- identité d'événement ou référence au journal.

L'autorité de genèse occupe la position logique 0. Chaque amendement consomme exactement la prochaine position du journal. L'unicité des révisions et la continuité de la chaîne d'autorité restent inchangées.

### 2.2 Enregistrements de décision de gouvernance

Étendre chaque décision de gouvernance avec :

- `authorityAtDecision` ;
- `authorityRevisionAtDecision` ;
- `decisionPosition` ;
- `governanceAtDecision` ;
- `resultingGovernance` ;
- les identifiants de candidat/évaluation et de décision déjà présents.

La décision est immuable après son ajout. Sa révision d'autorité doit être dérivée de l'autorité applicable à sa position enregistrée, et non copiée depuis une variable courante sans contrainte.

### 2.3 Enveloppe du journal partagé

Définir un événement commun comprenant :

- identifiant d'événement unique et type ;
- position logique continue ou prédécesseur explicite ;
- acteur ;
- principal et révision d'autorité, si pertinents ;
- révision de gouvernance, si pertinente ;
- identifiant de décision, si pertinent ;
- identifiant d'événement local source pour la traçabilité.

Les identifiants de commits Git peuvent être conservés comme métadonnées de provenance/transport, mais ne doivent pas déterminer tacitement l'ordre normatif des événements.

## 3. Sémantique des transitions synchronisées

### Amendement d'autorité

L'action d'amendement doit atomiquement :

1. vérifier que l'acteur est l'autorité courante ;
2. allouer une nouvelle révision d'autorité ;
3. ajouter l'enregistrement à l'historique Authority ;
4. ajouter l'événement au journal à la prochaine position logique ;
5. avancer la position partagée.

Elle ne doit réécrire ni les décisions de gouvernance ni les publications antérieures.

### Autorisation de gouvernance

L'autorisation doit :

1. sélectionner le principal et la révision d'autorité applicables à la position logique courante ;
2. vérifier que l'acteur est ce principal ;
3. vérifier que la base de gouvernance évaluée est toujours courante ;
4. ajouter une décision immuable avec les instantanés d'autorité et de gouvernance ;
5. ajouter l'événement de journal correspondant à la même position de décision.

La décision ne doit pas être réattribuée rétroactivement si l'autorité change.

### Publication de gouvernance

La publication doit exiger que les éléments suivants soient toujours courants :

- acteur/principal de la décision ;
- révision d'autorité ;
- révision de gouvernance précédente ;
- évaluation autorisée et révision de gouvernance résultante.

La publication ajoute l'historique de gouvernance et l'événement du journal à une position logique ultérieure. Elle ne devient pas applicable au moment de l'autorisation.

### Décision en attente après succession d'autorité

Si l'autorité change après l'autorisation mais avant la publication, la publication est désactivée par la divergence. La décision en attente doit être explicitement annulée ou remplacée par une nouvelle décision. L'annulation est un nouvel événement du journal ; la décision originale reste dans l'historique.

## 4. Sémantique des positions

La `position` actuelle de GovernanceApplicability s'incrémente pour l'évaluation, l'autorisation et la publication. L'intégration doit décider si cette variable devient la position du journal partagé ou si une variable distincte `logicalPosition` est introduite.

Ne pas simplement assimiler la longueur de l'historique Authority à la position GovernanceApplicability : cette dernière inclut des événements de gouvernance qui ne modifient pas l'autorité. Ne pas assimiler l'ordre des commits Git à la position logique.

Une position partagée doit avancer une fois par événement normatif du journal. Chaque composant peut conserver ses numéros de séquence locaux, mais toute décision/publication intermodèle doit référencer la position logique commune.

## 5. Invariants intermodèles

La spécification composée devrait vérifier au minimum :

1. principal et révision d'autorité courants égaux au dernier enregistrement de l'historique Authority ;
2. unicité des révisions d'autorité et continuité de la chaîne ;
3. exactement un événement de journal correspondant à chaque amendement d'autorité, à la même position ;
4. exactement un événement de journal correspondant à chaque décision de gouvernance ;
5. acteur et révision d'autorité de la décision égaux à la projection Authority à sa position ;
6. exactement un événement de journal correspondant à chaque publication de gouvernance ;
7. gouvernance publiée liée à sa décision et à sa révision précédente ;
8. principal/révision d'autorité de la décision inchangés entre décision et publication ;
9. résultats d'annulation et de publication disjoints et correspondant aux événements du journal ;
10. tous les historiques composants et le journal append-only ;
11. données d'autorité ou de position inconnues/conflictuelles bloquant autorisation/publication ;
12. aucune publication effective avant son événement de publication.

## 6. Ordre d'implémentation

1. Conserver les modèles Authority et GovernanceApplicability autonomes comme fixtures de régression.
2. Introduire les types d'événement et de position communs dans un nouveau module de composition ; ne pas modifier silencieusement la sémantique des composants.
3. Ajouter la révision d'autorité et la liaison à la position de décision au schéma des décisions de gouvernance.
4. Implémenter la succession d'autorité comme transition synchronisée dans la composition.
5. Relier autorisation/publication de gouvernance à la projection de l'historique Authority.
6. Ajouter les invariants de correspondance journal/historiques.
7. Exécuter TLC avec les cas succession avant autorisation, autorisation avant succession, annulation, publication, réutilisation de révision et gouvernance obsolète.
8. Définir le mapping de raffinement du modèle composé vers l'adaptateur seulement après explicitation de la relation composants-composition.

## 7. Limite d'acceptation

Une exécution TLC réussie sur le modèle-pont établit uniquement les propriétés de sa configuration finie. L'intégration n'est pas achevée tant que :

- le modèle de composition n'utilise ni ne raffine réellement les relations de transition des composants ;
- chaque projection et hypothèse de synchronisation est explicite ;
- TLC explore le modèle composé ;
- le mapping de raffinement et ses obligations de preuve sont énoncés séparément.

Aucun modèle ni PR actuel ne prétend que ces conditions sont déjà remplies.

Modèle associé : [R-270](../references.fr.md#r-270). [Version anglaise](authority-governance-integration-migration-2026-12-01.md).
