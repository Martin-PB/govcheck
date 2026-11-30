# Contrat intermodèles : cycle de vie, assurance et autorité

**Statut :** contrat d'interface abstrait et vérifié par modèle ; ni règle de gouvernance adoptée ni preuve de raffinement des sous-modèles existants.  
**Issue :** [#73](https://github.com/Martin-PB/govcheck/issues/73).  
**Date :** 2026-11-30.  
**English :** [Inter-model contract: lifecycle, assurance and authority](intermodel-assurance-authority-contract-2026-11-30.md).

## 1. Objectif

Le dépôt possède des modèles TLA+ distincts pour le cycle de vie, l'assurance, l'historique d'autorité et l'applicabilité de la gouvernance. Ils répondent volontairement à des questions différentes, mais aucun contrat exécutable ne précisait les conditions minimales permettant de composer leurs résultats.

Cette première tranche verticale définit un contrat d'interface entre :
- **Cycle de vie :** le sujet exact considéré et sa progression Proposed/Evaluated/Reviewable/Authorized/Accepted/Applied ;
- **Assurance :** le statut de la revendication racine et le sujet exact auquel ce statut s'applique ;
- **Autorité :** le principal actuellement applicable et la révision d'autorité ;
- **Publication/application :** l'acte distinct qui n'applique que le sujet exact accepté.

Le modèle est volontairement abstrait. Il vise à rendre les hypothèses d'interface réfutables avant de tenter un raffinement formel entre les modules TLA+ existants.

## 2. Correspondance d'interface

| Symbole du contrat | Concept du modèle existant | Sens dans cette tranche |
|---|---|---|
| `currentSubject` | Cycle de vie `CurrentTuple = <<baseId, candidateId, governanceId, specId>>` | Identité opaque du tuple complet du sujet évalué |
| `assuranceStatus` | Assurance `ClaimStatus(RootClaim)` | Supported, Refuted, Conflict, Stale, Incomplete, Unsupported, NotRun, Unknown ou NotIndependentlyReviewed |
| `assuranceSubject` | Liaison du sujet de la revendication/éléments probants | Sujet exact pour lequel le statut racine a été calculé |
| `currentAuthority` | Principal courant du modèle d'autorité/applicabilité | Principal actuellement habilité à émettre la décision |
| `currentAuthorityRevision` | Révision courante du modèle d'autorité | État exact de l'autorité sous lequel la décision est émise |
| `decisionSubject` | Candidat de la décision d'applicabilité et contexte de gouvernance antérieur | Sujet exact autorisé par la décision courante |
| `acceptedSubject` | Tuple accepté du cycle de vie | Instantané immuable du sujet accepté par le cycle de vie |
| `appliedSubject` | Identité du candidat appliqué par le cycle de vie | Sujet dont la publication/application a eu lieu |

Les constantes `Subjects` sont des identifiants opaques dans le modèle fini. Dans un adaptateur concret, elles doivent résoudre le tuple complet du cycle de vie et les identités natives du VCS ; le modèle ne remplace pas ces identités par un digest inter-VCS.

## 3. Obligations du contrat

Le modèle TLA+ vérifie les obligations suivantes :

1. **Liaison de l'assurance :** les états Reviewable, Authorized, Accepted et Applied exigent un résultat d'assurance Supported pour le sujet courant exact.
2. **Séparation méthode/autorité :** un résultat Supported n'autorise rien à lui seul. Une décision distincte doit être émise par l'autorité courante.
3. **Liaison de la décision :** une décision Authorized lie le sujet exact, le principal courant et la révision d'autorité courante.
4. **Correction de l'acceptation :** Accepted et Applied impliquent un résultat Supported toujours courant et une décision Authorized portant sur le même sujet et la même révision d'autorité.
5. **Correction de l'application :** Applied implique que le sujet exact accepté est celui qui est appliqué.
6. **Blocage de unknown/conflict :** Unknown, Conflict, Stale, Refuted, Incomplete, Unsupported, NotRun et NotIndependentlyReviewed ne peuvent coexister avec un état Authorized, Accepted ou Applied.
7. **Invalidation lors d'un changement de sujet :** le changement de sujet remet l'assurance à Unknown et efface les instantanés de décision, d'acceptation et d'application.
8. **Invalidation lors d'un changement d'autorité :** le changement de principal/révision d'autorité révoque toute décision courante et efface les instantanés d'acceptation/application ; une nouvelle autorisation est nécessaire.
9. **Révocation explicite :** la révocation d'une décision autorisée invalide une acceptation non encore appliquée.
10. **Historique append-only :** les événements du modèle étendent l'historique sans réécrire les enregistrements antérieurs.

Le modèle autorise une nouvelle évaluation de l'assurance. Un nouveau résultat Supported ne suffit pas à lui seul : l'autorisation et l'acceptation doivent être rejouées après cette nouvelle évaluation.

## 4. Scénarios positifs et négatifs

| Scénario | Résultat attendu |
|---|---|
| Le sujet exact dispose d'une assurance Supported ; l'autorité courante autorise ; le cycle de vie accepte et applique | Autorisé |
| Assurance Unknown, Conflict, Stale, Refuted, Incomplete, Unsupported, NotRun ou NotIndependentlyReviewed | Autorisation/acceptation/application bloquées |
| Les éléments probants sont réévalués sur un autre sujet | Ancienne décision/acceptation effacée ; le nouveau sujet doit être réexaminé |
| Le tuple du sujet change | L'assurance devient Unknown ; l'ancienne décision ne peut pas être rejouée |
| Le principal ou la révision d'autorité change | Ancienne décision révoquée ; instantanés d'acceptation/application effacés |
| Une décision autorisée est explicitement révoquée avant application | Acceptation effacée ; nouvelle autorisation requise |
| Une application est tentée sans instantané Accepted exact | Aucune transition n'est activée |

## 5. Validation

Le modèle est vérifié par le workflow TLC réutilisable épinglé :

```sh
cd formal/tla
java -cp tla2tools.jar tla2sany.SANY GovCheckIntermodelContract.tla
java -cp tla2tools.jar tlc2.TLC -config GovCheckIntermodelContract.cfg GovCheckIntermodelContract.tla
```

Le workflow CI télécharge la release amont officielle TLA+ Tools v1.7.4 depuis GitHub, vérifie le SHA-1 amont et le SHA-256 épinglé par GovCheck, puis exécute SANY/TLC. Voir [R-268](../references.fr.md#r-268). La configuration utilise deux sujets, deux autorités, deux révisions d'autorité, le vocabulaire de statuts d'assurance ci-dessus et une limite d'historique de six.

**Traçabilité de la reproductibilité :** chaque exécution de PR produit un manifeste auto-vérifiable qui lie le commit exact de tête et le commit de fusion synthétique à l'arbre source TLA, à la configuration, aux workflows appelant et réutilisable, à la version et à l'empreinte de l'outil TLC, aux résultats SANY/TLC et aux empreintes des rapports. Le manifeste et le rapport de model checking sont conservés comme artefacts CI, accessibles depuis les contrôles de la [PR #259](https://github.com/Martin-PB/govcheck/pull/259). Un résultat n'est réutilisable que pour les identités de sources consignées dans ce manifeste ; toute révision ultérieure exige une nouvelle exécution. Il s'agit d'une preuve de model checking bornée, pas d'une preuve de raffinement.

## 6. Limites délibérées

- Il s'agit d'un **contrat d'interface abstrait**, pas d'une composition `INSTANCE` ni d'une preuve de raffinement de `GovCheckLifecycle`, `GovCheckAssurance`, `GovCheckAuthority` ou `GovCheckGovernanceApplicability`.
- L'identifiant opaque du sujet représente le tuple complet du cycle de vie ; aucun théorème ne prouve encore qu'un adaptateur sérialise/résout correctement ce tuple.
- `assuranceStatus` est une entrée abstraite correspondant au statut racine de l'assurance. Il n'importe ni le graphe d'éléments probants, ni le calcul de fraîcheur, ni l'admissibilité des méthodes du modèle d'assurance.
- La révision d'autorité est une liaison abstraite. Le modèle ne prouve pas que l'adaptateur d'historique d'autorité fournit la bonne révision ni que chaque révocation est observée.
- Le modèle ne choisit pas la politique normative selon laquelle tout changement d'autorité invaliderait toute acceptation en attente. Cette règle conservatrice est un contrat candidat à examiner.
- Les valeurs sentinelles `NoSubject`, `NoAuthority` et `NoRevision` doivent être extérieures à leurs domaines respectifs ; `Supported` et `Unknown` doivent appartenir à l'ensemble des statuts d'assurance ; la borne d'historique est un entier naturel supérieur ou égal à deux. Ces hypothèses sont explicites dans le modèle et ne dépendent donc pas seulement de la configuration choisie.
- Il s'agit d'une **tranche à sujet unique et application unique** : `Applied` est terminal, et les changements de sujet/d'autorité après application ne sont pas modélisés. Une révision ultérieure du dépôt doit être représentée par une nouvelle instance de cycle de vie ou une séquence de niveau supérieur qui préserve l'instantané déjà appliqué ; ce modèle ne prouve pas encore cette composition.
- TLC vérifie un système de transitions fini sous les constantes déclarées. Il ne prouve ni l'implémentation, ni une correspondance d'ontologie externe, ni l'adéquation sémantique de l'interface abstraite.

## 7. Prochaine obligation de preuve

Un futur raffinement devra définir des fonctions d'abstraction explicites depuis le tuple concret du cycle de vie, l'évaluation de la revendication racine d'assurance et l'historique d'autorité vers cet état d'interface, puis prouver que chaque transition concrète simule une transition abstraite autorisée. Tant que cela n'est pas fait, GovCheck ne doit pas prétendre que les modèles existants sont formellement intégrés.

Cette tranche de recherche n'adopte aucune relation canonique du métamodèle, politique d'acceptation, régime d'autorité ou paramètre d'enforcement du dépôt.
