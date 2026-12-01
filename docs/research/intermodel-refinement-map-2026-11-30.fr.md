# Carte d'abstraction concrète : cycle de vie, assurance et autorité

**Statut :** conception de raffinement non normative et analyse des écarts ; aucun théorème de raffinement concret n'est revendiqué.  
**Issue :** [#73](https://github.com/Martin-PB/govcheck/issues/73).  
**Contrat d'interface préalable :** [contrat intermodèles](intermodel-assurance-authority-contract-2026-11-30.fr.md).  
**English :** [Concrete abstraction map](intermodel-refinement-map-2026-11-30.md).

## 1. Objet et règle

Le contrat abstrait a été vérifié par modèle, mais ses variables ne constituent pas encore une fonction de raffinement depuis les modèles existants du cycle de vie, de l'assurance, de l'historique d'autorité et de l'applicabilité de la gouvernance. Ce document rend visibles les décisions de correspondance manquantes avant toute composition.

Une ligne marquée **candidate** est une hypothèse de conception, pas une fonction démontrée. Aucun résultat de modèle ne doit être transféré au travers d'une ligne tant que sa fonction, son domaine, ses hypothèses et son obligation de préservation ne sont pas implémentés et vérifiés.

## 2. Correspondance des états

| Contrat abstrait | Source concrète | Abstraction candidate | Statut / écart |
|---|---|---|---|
| `currentSubject` | Cycle de vie `CurrentTuple = <<baseId, candidateId, governanceId, specId>>` | Tuple exact, pas le seul ID candidat | **Candidate.** Le sujet concret doit aussi lier les identités VCS natives et les révisions immuables des sources ; les constantes finies `Subjects` ne prouvent pas la fidélité de sérialisation. |
| `assuranceStatus` | Assurance `ClaimStatus(RootClaim)` | Mapper le vocabulaire exact du statut racine | **Partiel.** `Pass` par obligation dans le cycle de vie n'est pas équivalent à `Supported` en assurance ; ce dernier exige aussi des éléments probants courants, une méthode admissible et une revue indépendante. |
| `assuranceSubject` | `currentVersions` de l'assurance, instantanés de preuves et fermeture de la revendication racine | Instantané exact des versions de dépendances plus identité des revendications/preuves | **Manquant.** L'assurance capture actuellement les versions des dépendances, pas le tuple complet du cycle de vie ; un adaptateur est nécessaire. |
| `decisionStatus` | `decisions` et `pendingPublication` de l'applicabilité de la gouvernance | Enregistrement de décision autorisée avec ID exact | **Partiel.** L'applicabilité de la gouvernance possède un protocole autorisation/publication ; le contrat abstrait n'a ni ID de décision ni position de publication. |
| `currentAuthority` | `currentAuthority` de l'autorité ; `ApplicableAuthority(position)` de l'applicabilité | Principal applicable à la position logique de la décision | **Candidate.** Il faut utiliser la même position du journal/vue d'autorité que la décision, pas simplement la dernière valeur d'autorité. |
| `currentAuthorityRevision` | `currentRevision` de l'autorité et historique de l'applicabilité | Lier séparément la révision d'autorité et la révision de gouvernance applicable | **Écart.** Une seule révision abstraite confond actuellement deux domaines distincts. |
| `acceptedSubject` | `acceptedTuple` du cycle de vie | Tuple accepté exact | **Candidate.** L'acceptation du cycle de vie exige toutes les obligations Pass et le nombre requis d'approbations d'acteurs autorisés ; elle n'enregistre pas une décision externe d'autorité. |
| `appliedSubject` | `appliedCandidateId` et `phase = Applied` du cycle de vie | Tuple exact accepté, enregistré lors de l'application | **Champ concret insuffisant.** Le cycle de vie n'enregistre actuellement que l'ID candidat ; un événement/adaptateur d'application complet doit lier aussi base, gouvernance et spécification. |

## 3. La correspondance des phases n'est pas bijective

Le contrat abstrait utilise `Proposed, Evaluated, Reviewable, Authorized, Accepted, Applied, Stale`. Le modèle de cycle de vie utilise `Proposed, Prepared, Evaluated, Reviewable, Accepted, Applied, Rejected, Withdrawn, Superseded, Stale`.

Différences importantes :

1. **Aucune phase Authorized dans le cycle de vie.** Le cycle de vie passe de Reviewable à Accepted après les résultats des preuves et les exigences de nombre d'approbations. Le contrat abstrait sépare autorisation d'autorité et acceptation du cycle de vie. L'état combiné doit donc inclure une décision de gouvernance distincte ; il ne faut pas inventer une phase du cycle de vie.
2. **Prepared n'a pas de correspondant abstrait.** Le mapper vers un état abstrait non révisable (ou étendre le vocabulaire abstrait) seulement après avoir défini la relation exacte.
3. **Rejected/Withdrawn/Superseded sont des issues terminales du cycle de vie.** Elles ne sont pas interchangeables avec Stale ou Unknown. Le contrat abstrait les omet actuellement et doit être étendu explicitement ou restreindre son domaine de raffinement.
4. **Le nombre d'approbations du cycle de vie n'est pas une autorisation d'autorité.** `RequiredApprovals` et `AuthorizedActors` établissent un prédicat d'approbation du cycle de vie ; ils ne prouvent pas qu'une décision a été émise par l'autorité de gouvernance courante.
5. **L'identité d'application est plus forte dans l'abstrait.** `appliedSubject = acceptedSubject` exige l'identité complète du sujet. Le modèle actuel vérifie `acceptedTuple`, mais ne stocke que `appliedCandidateId`.

## 4. Relation entre statuts d'assurance

Les résultats par obligation du cycle de vie sont `Pass, Fail, Unknown, Unsupported, NotRun, Incomplete`. Les résultats d'éléments probants de l'assurance sont `Supports, Refutes, Unknown, Unsupported, NotRun, Incomplete, Conflict` ; le `ClaimStatus` racine dérive aussi `Supported, Refuted, Conflict, Stale, NotIndependentlyReviewed`.

Un adaptateur sûr ne peut pas mapper directement `Pass` vers `Supported`. La règle candidate minimale est :

- `Supported` seulement si la revendication racine est Supported pour le sujet/instantané exact des dépendances et si toutes les obligations de cycle de vie requises sont Pass ;
- `Conflict`, `Refuted`, `Stale`, `Incomplete`, `Unsupported`, `NotRun`, `Unknown` et `NotIndependentlyReviewed` restent bloquants ;
- les valeurs absentes, non concordantes ou inconnues sont mappées vers `Unknown` (échec fermé) ;
- le mapping lui-même doit être versionné et inclus dans l'identité de l'évaluation.

Cette règle reste un contrat d'adaptateur conservateur proposé, pas une politique adoptée.

## 5. Relation autorité et publication

Le modèle d'historique d'autorité enregistre un principal et une révision unique par amendement. L'applicabilité de la gouvernance enregistre évaluations, décisions et publication à des positions logiques, liant la décision à la révision de gouvernance précédente et à l'autorité applicable.

Le contrat abstrait ne doit pas comprimer ces éléments en une révision non qualifiée. Un raffinement concret doit lier au minimum :

`<authorityPrincipal, authorityRevision, governanceRevision, decisionId, decisionPosition>`

Une décision n'est courante que si :
- son acteur est l'autorité applicable à sa position de décision ;
- sa révision de gouvernance antérieure est celle applicable à cette position ;
- son candidat/révision résultante et son sujet correspondent au tuple évalué ;
- son état de publication/applicabilité est explicitement enregistré ;
- aucun changement ultérieur d'autorité ou de sujet n'invalide l'acceptation en attente.

La règle exacte d'invalidation relève d'un choix de gouvernance. L'invalidation globale conservatrice du modèle abstrait lors de tout changement d'autorité n'est pas encore démontrée comme équivalente à la sémantique du modèle d'applicabilité de gouvernance du dépôt.

## 6. Obligations de raffinement avant composition

| ID | Obligation | Preuve requise |
|---|---|---|
| RM-1 | Le tuple exact du cycle de vie se mappe injectivement au sujet du contrat pour le domaine déclaré | Fonction d'abstraction typée et tests de collision d'identité |
| RM-2 | Le statut racine et l'instantané du sujet assurance se mappent sans promouvoir témoignage ou preuve périmée | Adaptateur de statut et invariants sur liaison preuve/version |
| RM-3 | Lifecycle Accepted implique assurance courante et décision de gouvernance distincte valide | Invariant d'état combiné ; recherche de contre-exemples |
| RM-4 | L'acteur/révisions de la décision de gouvernance se mappent à la liaison d'autorité du contrat | Fonction d'abstraction tenant compte de la position |
| RM-5 | L'application du cycle de vie lie le même sujet complet que l'acceptation | Enregistrement concret d'application ou état d'adaptateur, pas seulement l'ID candidat |
| RM-6 | Chaque transition concrète simule une transition abstraite autorisée, ou est stuttering | Mapping de raffinement TLA+ et preuve/vérification de simulation de `Next` |
| RM-7 | Les états terminaux/rejetés sont préservés | Vocabulaire terminal abstrait ou domaine explicitement restreint |
| RM-8 | L'ordre et l'identité des événements sont préservés à travers l'adaptateur du journal | Invariant de préfixe et liaison d'identifiants d'événements |

## 7. Séquence d'implémentation recommandée

1. **Ne pas composer directement les modules existants.** Introduire d'abord un état d'adaptateur typé conservant les quatre composants du tuple de cycle de vie, l'instantané de dépendances d'assurance, la révision d'autorité, la révision de gouvernance, l'ID de décision et la position logique.
2. Ajouter des fonctions explicites de conversion de statuts/phases avec valeurs par défaut conservatrices et fixtures négatives.
3. Étendre le contrat abstrait avec les issues terminales du cycle de vie et l'identité de décision, ou restreindre explicitement son domaine de raffinement.
4. Modéliser l'adaptateur avec les modèles sources et vérifier les invariants de correspondance.
5. Énoncer et vérifier un théorème de raffinement seulement ensuite. La vérification de simulation TLC constitue une preuve expérimentale pour l'instance finie ; un théorème général exige une preuve dans le système choisi et des hypothèses explicites.

## 8. Non-revendications

Cette carte ne prouve pas que les modèles existants se composent, qu'un adaptateur est implémenté, que les approbations du cycle de vie sont une autorisation de gouvernance, ni qu'une configuration finie vérifiée par modèle constitue un théorème général. Elle n'adopte aucun mapping normatif de phase/statut et ne modifie pas les décisions de l'issue #41.

## 9. Travaux liés

- [Contrat intermodèles abstrait](intermodel-assurance-authority-contract-2026-11-30.fr.md)
- [Audit de couverture sémantique du métamodèle](metamodel-semantic-coverage-audit.fr.md)
- [R-269 — Mappings de raffinement et simulation](../references.fr.md#r-269)

## 10. Tranche d'adaptateur exécutable (candidate)

`formal/tla/GovCheckIntermodelAdapter.tla` et sa configuration finie vérifient désormais un contrat d'état de passerelle typé : sujet exact, sujet/statut d'assurance, principal/révision d'autorité, révision de gouvernance, ID de décision unique et instantanés de décision liés à l'acceptation et à l'application.

L'adaptateur conserve explicitement les révisions d'autorité et de gouvernance dans des domaines distincts, consomme les ID de décision une seule fois dans l'instance bornée et invalide autorisation/acceptation/application lorsque le sujet, l'autorité, la révision de gouvernance, le résultat d'assurance ou la décision change. Le workflow TLC vérifie le typage, la liaison de décision, la solidité de l'acceptation/de l'application, le blocage d'une assurance non résolue et l'historique append-only.

**Limite de portée :** il s'agit d'un contrat d'adaptateur exécutable, pas encore d'une composition des modèles Lifecycle, Assurance, Authority et GovernanceApplicability du dépôt. Il ne démontre pas que les modèles sources concrets produisent ces valeurs typées ni que leurs systèmes de transition simulent cet adaptateur. En particulier, la position de publication de gouvernance et les issues terminales du cycle de vie restent des obligations RM-4/RM-6/RM-7 non résolues. Aucun théorème général de raffinement ni adoption de politique n'est revendiqué.

## 11. Routage CI de l'adaptateur

Le job TLC de l'adaptateur est routé par le workflow de cycle de vie déjà établi, plutôt que de dépendre d'un nouveau workflow `pull_request`. Les chemins du modèle et de sa configuration figurent dans les filtres des pull requests et des pushes sur main. Le modèle de politique de routage CI et son registre de catégories classent désormais ces chemins et vérifient la couverture de l'adaptateur ; la modification du workflow de cycle de vie déclenche volontairement les vérifications du cycle de vie et de l'adaptateur. Cela évite de considérer la simple présence d'un nouveau fichier de workflow dans la PR comme une preuve que GitHub l'exécutera avant la fusion.
