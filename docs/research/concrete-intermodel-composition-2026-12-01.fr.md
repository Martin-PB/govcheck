# Composition intermodèle concrète : correspondances et obligations de preuve

**Statut :** dossier de recherche ; aucun théorème de composition ou de raffinement n'est revendiqué.  
**Date :** 2026-12-01  
**Périmètre :** `GovCheckLifecycle`, `GovCheckAssurance`, `GovCheckAuthority`, `GovCheckGovernanceApplicability` et `GovCheckIntermodelAdapter`.

## 1. Objet et limites

Le modèle adaptateur définit un contrat intermodèle typé. Ce dossier identifie les données que les modèles TLA+ concrets existants pourraient fournir à ce contrat, celles qu'ils ne fournissent pas encore et les relations à expliciter avant de justifier une spécification composée ou un théorème de raffinement.

Ces modèles sont des spécifications distinctes, avec des constantes, espaces d'états et relations de transition propres. Des noms similaires ou des valeurs apparemment compatibles ne démontrent ni identité, ni synchronisation, ni simulation, ni raffinement. Ce dossier n'affirme donc pas que les modèles actuels sont composables.

## 2. Contrat de l'adaptateur

Le tuple externe pertinent de l'adaptateur est :

`(subject, assuranceStatus, assuranceSubject, authorityPrincipal,
authorityRevision, governanceRevision, decisionStatus, decisionId,
decisionSubject, decisionPrincipal, decisionAuthorityRevision,
decisionGovernanceRevision, acceptedSubject, acceptedDecisionId,
appliedSubject, appliedDecisionId, phase)`.

Le contrat exige une liaison exacte au sujet, une assurance actuellement favorable, une autorisation par le principal d'autorité courant, la liaison exacte aux révisions d'autorité et de gouvernance lors de l'autorisation et de l'acceptation, une acceptation explicite avant application et un historique d'événements append-only. Les domaines des révisions d'autorité et de gouvernance sont explicitement disjoints dans l'adaptateur.

## 3. Correspondances candidates

| Concept adaptateur | Source concrète | Correspondance candidate | Limite actuelle |
|---|---|---|---|
| `subject` | Lifecycle | Identité du candidat, avec contexte base/spécification | Le seul `candidateId` omet `baseId`, `governanceId` et `specId` ; il faut un constructeur canonique du sujet. |
| `assuranceStatus` | Assurance | `ClaimStatus(RootClaim)` | Assurance possède un domaine plus riche : Supported, Refuted, Conflict, Stale, Incomplete, Unsupported, NotRun, Unknown, NotIndependentlyReviewed. Une abstraction totale explicite est nécessaire. |
| `assuranceSubject` | Assurance + Lifecycle | Instantané du candidat et des versions de dépendances pertinentes | Assurance suit les versions de dépendances, pas le tuple Lifecycle. La relation d'instantané intermodèle manque. |
| `authorityPrincipal` | Authority | `currentAuthority` | Projection plausible, mais à synchroniser avec `currentAuthority` de GovernanceApplicability. |
| `authorityRevision` | Authority | `currentRevision` | Distincte des révisions de gouvernance ; la disjonction imposée par l'adaptateur doit être préservée dans la composition. |
| `governanceRevision` | GovernanceApplicability | `currentGovernance` | Projection directe plausible, à condition de définir la position d'observation puisque l'applicabilité est indexée par position. |
| `decisionStatus`, `decisionId` | GovernanceApplicability | Dernière décision autorisée et son identifiant | Les décisions de gouvernance sont des enregistrements append-only ; l'adaptateur possède un emplacement courant et révocable. La projection doit préciser révocation et remplacement. |
| `decisionPrincipal` | GovernanceApplicability + Authority | Acteur de la décision, vérifié contre l'historique d'autorité à la position de décision | Governance vérifie actuellement son propre historique d'autorité, pas celui du modèle Authority séparé. |
| `decisionAuthorityRevision` | Authority + GovernanceApplicability | Révision d'autorité applicable à la position de décision | Les décisions de gouvernance enregistrent actuellement le principal et la révision de gouvernance, mais pas la révision d'autorité. |
| `decisionGovernanceRevision` | GovernanceApplicability | `governanceAtDecision` | Correspondance candidate forte, si la même position logique est utilisée. |
| `Accepted` / `Applied` | Lifecycle | `phase` et tuple accepté/appliqué | Lifecycle applique un candidat ; l'adaptateur lie l'application à un sujet et à un identifiant de décision. Une projection est nécessaire. |
| `history` | Tous les modèles | Produit ou union étiquetée des historiques | Les historiques ont des schémas d'événements et des horloges/positions différents. Leur concaténation n'est pas justifiée ; définir une enveloppe commune et une relation d'ordre. |

## 4. Observations par modèle

### 4.1 Lifecycle

Lifecycle possède un `CurrentTuple = <<baseId, candidateId, governanceId, specId>>` à quatre composantes. Son évaluation et son acceptation sont liées à ce tuple. La publication d'une preuve invalide l'évaluation et les approbations précédentes ; un changement d'entrée rend l'évaluation obsolète et efface les preuves et l'acceptation antérieures. L'application est une transition distincte qui enregistre l'identifiant du candidat.

Cela fournit un instantané de sujet utile côté cycle de vie, mais ne définit pas un `subject` adaptateur unique sans encodage canonique du tuple complet. Les approbations Lifecycle sont un ensemble d'acteurs autorisés ; elles ne constituent pas en elles-mêmes une révision d'autorité ni une décision d'autorisation de gouvernance.

### 4.2 Assurance

Le statut de la revendication racine est dérivé de l'actualité des preuves, de leur révocation, de leurs résultats, des versions de dépendances et d'une revue indépendante. `AcceptRoot` capture les versions des dépendances ; les changements, révocations ou expirations peuvent invalider cette acceptation.

Le filtre de l'adaptateur ne doit pas réduire les états défavorables ou non résolus à un état favorable. Une abstraction conservatrice est :

- `Supported` uniquement si `ClaimStatus(RootClaim) = "Supported"` ;
- tous les autres statuts deviennent bloquants (au minimum `Unknown`, ou un domaine de statuts plus riche dans l'adaptateur).

Le booléen `accepted` du modèle Assurance est un fait d'acceptation de la revendication racine ; il ne prouve pas qu'un candidat Lifecycle a été accepté ou appliqué.

### 4.3 Authority

Authority maintient `currentAuthority`, `currentRevision` et un historique append-only des amendements. Seule l'autorité courante peut amender ; les identifiants de révision ne sont jamais réutilisés ; la chaîne est continue.

Ce modèle peut fournir le principal et la révision d'autorité de l'adaptateur. La composition doit toutefois garantir que l'autorité visible par GovernanceApplicability à chaque position de décision dérive de ce même historique, et non d'une variable d'état indépendante et sans contrainte de synchronisation.

### 4.4 Applicabilité de la gouvernance

GovernanceApplicability maintient un historique de gouvernance indexé par position, des évaluations, des décisions et une publication en attente. L'autorisation enregistre le principal d'autorité et la révision de gouvernance au moment de la décision ; la publication est une transition ultérieure et devient effective à une position ultérieure.

Son `currentAuthority` est initialisé depuis `RootPrincipal` et n'est modifié par aucune transition de ce modèle. Il ne représente donc pas actuellement la succession d'autorité, contrairement au modèle Authority séparé. Une composition doit soit :
1. faire de l'autorité de GovernanceApplicability une projection dérivée de l'historique Authority à chaque position ;
2. soit ajouter une transition d'amendement d'autorité synchronisée, dont la correspondance avec l'historique Authority est prouvée.

L'égalité des deux valeurs initiales ne suffit pas.

## 5. Invariants intermodèles requis

Les obligations candidates suivantes ne sont pas encore des propriétés établies :

1. **Projection de l'autorité :** l'autorité de GovernanceApplicability à chaque position de décision est égale au principal issu de l'historique Authority à cette même position logique.
2. **Liaison à la révision d'autorité :** chaque décision de gouvernance est liée à la révision d'autorité applicable à sa position ; l'enregistrement de décision courant doit exposer ou permettre de dériver cette révision.
3. **Projection de gouvernance :** la révision de gouvernance courante de l'adaptateur est égale à la révision applicable à sa position d'observation.
4. **Liaison du sujet d'assurance :** une assurance ne peut être projetée comme favorable que si son instantané de preuves couvre le sujet candidat exact et toutes les dépendances requises.
5. **Liaison du sujet Lifecycle :** les tuples d'évaluation/acceptation/application Lifecycle se projettent injectivement vers les sujets adaptateur, ou la perte d'information est explicitement justifiée.
6. **Liaison de décision :** une autorisation adaptateur référence exactement une décision GovernanceApplicability, avec candidat, principal, révision d'autorité et révision de gouvernance concordants.
7. **Correspondance acceptation/application :** l'acceptation et l'application Lifecycle correspondent aux événements d'acceptation et d'application de l'adaptateur sans les confondre.
8. **Correspondance des historiques :** chaque événement projeté préserve son identité source, sa position logique et sa relation de précédence ; aucun événement n'est réordonné ou omis silencieusement.
9. **Séparation des domaines de révision :** les identifiants de révision d'autorité et de gouvernance restent disjoints après sérialisation et projection.
10. **Abstraction en échec fermé :** Conflict, Refuted, Stale, Incomplete, Unsupported, NotRun, Unknown et NotIndependentlyReviewed ne peuvent devenir une entrée d'autorisation positive.

## 6. Position et historique : interface centrale non résolue

GovernanceApplicability possède une `position` logique ; Authority possède une séquence append-only ordonnée mais sans position partagée explicite ; Lifecycle et Assurance utilisent des historiques/variables temporelles de sémantiques différentes. L'ordre des commits Git ne doit pas être substitué tacitement à l'ordre normatif des événements.

Avant la composition, définir une enveloppe de journal logique comprenant au minimum :

- identité et type d'événement ;
- modèle source et identité d'événement locale ;
- sujet, le cas échéant ;
- position logique ou référence au prédécesseur ;
- principal et révision d'autorité, le cas échéant ;
- révision de gouvernance, le cas échéant ;
- identité de l'instantané de preuve/assurance, le cas échéant.

Définir ensuite une relation de transition unique qui synchronise explicitement ou atomiquement les transitions des composants. L'enveloppe doit préserver chaque historique local et ne pas inventer un ordre total lorsqu'un ordre partiel est seul justifié.

## 7. Séquence de preuve recommandée

1. Définir les types canoniques de sujet et d'instantané/version sans changer la sémantique des composants.
2. Définir des fonctions d'abstraction totales explicites pour les statuts Assurance et les historiques des composants.
3. Résoudre la synchronisation d'autorité entre Authority et GovernanceApplicability.
4. Ajouter la révision d'autorité aux décisions de gouvernance ou définir une dérivation prouvée depuis l'historique Authority.
5. Définir la relation de journal/position logique partagée.
6. Construire l'état produit et la relation de transition synchronisée.
7. Prouver la correction des types et les invariants intermodèles ci-dessus.
8. Seulement ensuite, formuler et vérifier une application de raffinement du modèle produit vers le contrat adaptateur.
9. Conserver l'exploration de contre-exemples pour les positions divergentes, preuves obsolètes, successions d'autorité, publications de gouvernance, révocations et applications prématurées.

## 8. Ce qui n'est pas revendiqué

Ce dossier ne prétend pas :
- qu'un composant existant raffine l'adaptateur ;
- que les quatre modèles partagent actuellement une autorité ou un journal ;
- qu'un produit cartésien de leurs états constitue une composition valide ;
- que l'adaptateur est un théorème sur l'implémentation concrète du dépôt ;
- qu'une exécution TLC réussie sur un modèle isolé prouve une correspondance intermodèle.

## 9. Résultat borné actuel et lacune restante

La première tranche d'implémentation rend désormais explicites le principal et la révision d'autorité immuables du composant historique. Elle vérifie également deux correspondances volontairement restreintes :

- la relation de transition de GovernanceApplicability avec l'état de genèse du composant Authority réel, en gelant les amendements d'autorité ;
- le candidat intégré autorité/gouvernance, restreint aux traces d'évaluation, d'autorisation et de publication, sans amendement d'autorité ni annulation de décision, projeté vers la spécification historique d'applicabilité.

Le second contrôle constitue un résultat de raffinement borné pour l'abstraction finie configurée, et non une composition complète des composants. Le §10 en précise les restrictions et le résultat.

La lacune structurelle restante concerne la succession : un produit qui autorise la succession doit synchroniser les amendements Authority avec l'état d'autorité de GovernanceApplicability et préserver une position logique commune. Il ne faut pas déduire cette relation des seules valeurs initiales égales ni du résultat obtenu avec une autorité gelée.

## 10. Raffinement borné vers le composant historique GovernanceApplicability

`formal/tla/GovCheckAuthorityGovernanceLegacyApplicabilityRefinement.tla` définit des projections de l'historique de gouvernance, des évaluations, des décisions et de la publication en attente depuis le modèle intégré Authority/Governance vers l'état du composant historique `GovCheckGovernanceApplicability`. La sous-spécification vérifiée ne conserve que `Evaluate`, `Authorize` et `PublishGovernance` ; elle exclut `AmendAuthority` et `CancelPendingDecision`.

La configuration finie utilise un ensemble singleton d'identifiants de décision. Cette restriction est nécessaire parce que le composant historique choisit son identifiant avec le `CHOOSE` déterministe de TLA+, alors que le candidat intégré expose l'identifiant comme paramètre nondéterministe de l'action. Le résultat ne démontre donc pas l'équivalence pour une allocation arbitraire des identifiants ni pour l'annulation.

Sur l'exécution configurée, SANY et TLC réussissent : 10 273 états générés, 8 947 états distincts explorés, aucun contre-exemple. TLC vérifie la propriété temporelle de raffinement uniquement pour cette configuration finie. Le résultat ne couvre ni la succession d'autorité, ni l'annulation, ni la relation de transition du composant Authority autonome, ni la composition Assurance/Lifecycle, ni un adaptateur d'implémentation ou l'enforcement du dépôt.

Un contrôle produit distinct, `GovCheckGovernanceApplicabilityAuthorityBinding`, utilise l'état de genèse du modèle Authority autonome avec les transitions GovernanceApplicability gelées à cette révision d'autorité ; il explore 453 états distincts sans contre-exemple. Ce résultat vérifie la liaison de révision sous la même frontière d'autorité immuable, pas la succession.

## Dossier associé

- [English version](concrete-intermodel-composition-2026-12-01.md)
