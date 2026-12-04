# Corpus de candidats adversariaux — version 1.9.0

**Statut :** catalogue versionné 1.9.0 avec pointeurs vers les tests existants ; il ne prétend ni que chaque attaque possède une fixture exécutable, ni que la frontière d'acceptation est déployée.  
**Instantané source :** corpus v1.9.0 audité sur la révision source `ecb415c1838e1490a587a3b416e7138e1a78ef90` ; cet incrément ajoute le rejet des clés de délai dupliquées pour AC-025.  
**Parent :** [Issue #72](https://github.com/Martin-PB/govcheck/issues/72).  
**English:** [Adversarial candidate corpus](adversarial-candidate-corpus-v1.md).  
**Manifeste lisible par machine :** [`formal/adversarial-candidate-corpus-v1.json`](../../formal/adversarial-candidate-corpus-v1.json).

## 1. Objet et interprétation

Ce corpus enregistre des scénarios positifs, adversariaux, de frontière et non encore testés pour l'évaluateur et les adaptateurs d'acceptation. Il ne les réduit volontairement pas à un score générique d'attaque. Chaque cas précise :

- l'attaque ou la condition de frontière ;
- le résultat attendu ;
- la manière dont le contexte candidat et base/politique est lié ;
- le test/modèle/document existant qui fournit l'élément probant ;
- le statut de couverture et la limite résiduelle.

Le corpus distingue `tested-unit`, `tested-integration`, `model-only`, `planned` et `not-demonstrated`. Un pointeur vers un test ne signifie pas que ce test a été relancé dans cette modification. Un cas uniquement modélisé n'est pas un test de l'implémentation. Un audit de configuration ne prouve pas qu'une forge rejette une mise à jour réelle.

## 2. Liaison et provenance

Le manifeste épingle l'instantané source à partir duquel ses pointeurs de test initiaux ont été audités. Les tests unitaires peuvent utiliser des valeurs synthétiques déterministes de candidat/base ou générer des clés de signature et politiques éphémères. Les tests d'intégration Git local créent des identifiants de commits temporaires exacts et lient les décisions au tuple ancien/nouveau/référence à l'exécution. Dans chaque cas, le test doit exercer les valeurs exactes qu'il a générées ou déclarées ; un résultat de test ne doit pas être généralisé à un autre candidat ou à une autre politique.

Ce corpus ne contient volontairement aucun digest partagé de politique de confiance de production. Les clés éphémères et politiques de test sont du matériel de test, pas des racines de confiance GovCheck. Toutes les entrées déclarent `deploymentStatus: not-demonstrated` : même un test d'intégration Git isolé ne démontre pas que le même gate est installé sur une forge de production.

## 3. Carte initiale de couverture

| Plage de cas | Domaine | Éléments probants existants | Statut actuel |
|---|---|---|---|
| AC-001–AC-003 | Décision d'acceptation, digest du rapport, liaison du candidat, distinction PASS/risque | `tests/test_acceptance_decision.py` | Tests unitaires |
| AC-004–AC-005 | Signature DSSE, rôle/principal du signataire, expiration/révocation de clé | `tests/test_attestation_verify.py` | Tests unitaires avec clés synthétiques |
| AC-006–AC-009 | Résultats du gate, tuple/pins exacts, références protégées et voie de risque explicite | `tests/test_govcheck_git_pre_receive.py` | Tests unitaires |
| AC-010–AC-011 | Décision périmée et comportement réel d'un receive Git bare local | `tests/test_pre_receive_acceptance_integration.py`, `tests/test_govcheck_git_pre_receive_integration.py` | Tests d'intégration isolés |
| AC-012–AC-013 | Configuration du ruleset forge et références non applicables | `tests/test_govcheck_forge.py`, `tests/test_govcheck_git_pre_receive.py` | Tests unitaires ; configuration seulement |
| AC-014–AC-015 | Concurrence du journal et parsing JSON canonique | `tests/test_journal.py` | Tests unitaires |
| AC-016 | Abstraction de frontière d'acceptation enforced/advisory/bypass admin | `formal/tla/GovCheckAcceptanceBoundary.tla` et configurations | Modèle uniquement |
| AC-017 | Symétrie des filtres de chemins, routage des workflows réutilisables, syntaxe de chemins non prise en charge et routage des entrées de modèles | `tests/test_ci_workflow_routing_audit.py` | Tests unitaires sur fixtures de dépôt synthétiques ; pas un gate de forge |
| AC-018 | Rejeu d'un rapport TLC périmé entre révisions de modèle/configuration/workflow/rapport | `tests/test_tlc_run_manifest.py` | Testé unitairement sur dépôts Git synthétiques ; manifeste non signé, pas une attestation d'exécution hébergée |
| AC-019 | Injection de `sorry`/axiome non autorisé et complétude de l'inventaire de rapports | Fixture Lean isolée, auditeur d'axiomes et auditeur d'inventaire | Intégration CI ; fixture hostile synthétique ; inventaire complet par rapport aux directives explicites |
| AC-020 | Rejet réel d'une référence protégée GitHub et bypass | Recherche sur la frontière d'acceptation ; vérification de la configuration réelle encore requise | Non démontré ; suivi par #45 |
| AC-023 | Workflow report-only non obligatoire comme check d'acceptation dans le ruleset réel | Fixture synthétique du ruleset ; test de l'auditeur en lecture seule | Constat de configuration testé en unitaire ; gate de déploiement non démontré ; suivi par #45 |
| AC-024 | Déclaration Lean omise, dupliquée ou non demandée dans un rapport d'axiomes | `scripts/audit-lean-axiom-inventory.py`, `tests/test_lean_axiom_inventory.py` | Complétude du rapport testée en unitaire par rapport aux directives explicites |\n| AC-025 | Clés YAML `timeout-minutes` dupliquées pour un job hébergé, avec une première valeur sûre puis une valeur excessive | `scripts/audit-ci-workflow-routing.py`, `tests/test_ci_workflow_routing_audit.py` | Rejet de l'ambiguïté testé en unitaire ; aucune revendication de sandbox ou de CI de confiance |
| AC-021 | Bypass de l'enforcement distant Pijul/Nest | L'observateur local rejette les déclarations d'acceptation distante (`test_remote_acceptance_claim_is_not_a_supported_observation_kind`) | Frontière d'indisponibilité testée en unitaire ; enforcement distant réel non démontré |
| AC-022 | Exécution hostile de contrôles fournis par le dépôt, exfiltration de secrets et épuisement de ressources | Architecture 0006 ; issue candidate #218 | Planifié ; aucun sandbox sélectionné |

Le manifeste lisible par machine constitue la source des identifiants de cas et des pointeurs de preuve exacts. La version 1.5.0 ajoute les manifestes TLC liés aux sources et les tests synthétiques de rejeu périmé pour AC-018. Le manifeste enregistre les métadonnées de checkout/exécution, l'arbre Git complet de `formal/tla` (modules transitifs et configurations inclus), le blob du workflow réutilisable et celui du workflow appelant lorsqu'il est identifiable, ainsi que les empreintes des rapports ; les tests rejettent les dérives et le rejeu. Il n'est pas signé et ne lie ni la révision de gouvernance ni l'identité de l'évaluateur ; il n'authentifie pas l'exécution hébergée par GitHub et ne prouve pas l'existence d'un check obligatoire. AC-017 référence désormais les tests de routage synthétiques : asymétrie des filtres PR/push, workflows réutilisables absents ou non routés, syntaxe non prise en charge, globs non justifiés et routage des entrées de modèles. Ces tests ne prouvent pas l'existence d'un gate GitHub obligatoire. AC-023 enregistre la lacune distincte : le workflow report-only n'est pas un check obligatoire dans le ruleset actuel. `tests/test_adversarial_candidate_corpus.py` vérifie l'identité/version du manifeste, l'unicité des IDs, les sémantiques requises, l'existence des fichiers de preuve et les noms des méthodes de test Python référencées. Ce test d'intégrité n'exécute pas lui-même les attaques sous-jacentes.

## 4. Limites importantes

1. **Aucune revendication d'enforcement en production.** Le prototype de hook Git local n'est ni une GitHub App ni un gate de fusion hébergé réel.
2. **Aucun relecteur indépendant synthétisé.** Les clés de test et principaux des fixtures n'établissent pas l'existence d'un relecteur humain indépendant.
3. **Aucun enforcement général Pijul.** Un hook local n'est pas une frontière d'acceptation distante obligatoire.
4. **Aucun sandbox de code projet arbitraire.** Isolation d'exécution, minimisation des secrets et budgets de ressources restent des travaux candidats dans #218.
5. **Couverture partielle d'AC-018 seulement.** Les tests synthétiques rejettent désormais les entrées modèle/configuration/workflow/rapport périmées. Le manifeste non signé n'authentifie pas l'exécution hébergée et ne lie pas la révision de gouvernance ni l'identité de l'évaluateur.

## 5. Incréments suivants

- AC-019 couvre maintenant la complétude des sorties par rapport aux directives explicites `#print axioms` des rapports sélectionnés. Il reste à étudier l'inventaire automatique de toutes les déclarations de production/importées et la couverture de chaque dépendance transitive ; cela ne doit pas être confondu avec la complétude du rapport courant. Étendre AC-017 aux chemins d'altération non couverts par l'audit de routage.
- Étendre le corpus aux chemins d'attaque et hypothèses de confiance précis de l'Architecture 0006.
- Lier tout nouveau rapport de test à la révision du corpus, à la version des outils/tests, au candidat/base exacts, à la politique applicable et à l'identité du vérificateur.
- N'ajouter une expérience de frontière forge réelle que lorsque sa configuration requise et son environnement de test sont explicitement autorisés et disponibles.

Ce catalogue n'adopte aucune nouvelle règle normative, ne modifie pas la configuration de protection de branche et ne prétend pas qu'un cas planifié est déjà testé.


## 6. Mise à jour v1.6.0 — complétude des rapports d'axiomes Lean

Le workflow Lean épingle désormais la sortie et audite les rapports d'axiomes du prototype principal, de la composition de mapping d'évidence, de la sémantique du risque, de la composition des bridges, du candidat de mapping indexé par instance et du fixture hostile isolé. Le nouvel `audit-lean-axiom-inventory.py` compare chaque directive explicite `#print axioms` de la source du rapport à la sortie capturée et rejette les déclarations absentes, ambiguës, dupliquées ou non demandées. Les tests unitaires couvrent ces cas ; AC-024 consigne cette frontière.

Cela ferme l'écart entre une source de rapport et sa sortie capturée, pas la question plus large de l'inventaire automatique de toutes les déclarations de tous les modules de production importés. L'auditeur d'axiomes séparé conserve une liste explicite des axiomes Lean standards et rejette les dépendances non autorisées. Le workflow hébergé reste contrôlable par le candidat et n'est pas authentifié indépendamment ; aucune garantie de déploiement ni de gate obligatoire n'est revendiquée.


## 7. Mise à jour v1.7.0 — contrat d'enveloppe AC-022

AC-022 dispose désormais d'une couverture unitaire pour l'enveloppe déclarative d'exécution proposée : [schéma](../../formal/schemas/candidate-execution-request.schema.json), fixture P0 sans exécution et [auditeur sémantique](../../scripts/audit-candidate-execution-request.py). Les tests rejettent exposition de secrets, destinations réseau non restreintes, montages/sockets hôte, budgets manquants, downgrade silencieux, worker P2 non éphémère et commande attachée à P0. Une enveloppe P2 synthétique est acceptée comme **forme de requête valide seulement** ; l'auditeur retourne explicitement `executionPerformed=false` et `executionAuthorizedByAuditor=false`.

AC-022 passe de planned à `tested-unit`, pas à sandbox-tested. Aucun code hostile n'est exécuté, aucun backend n'est choisi et le déploiement reste `not-demonstrated`. L'architecture 0043 reste proposée et l'issue #218 reste ouverte pour l'adoption de l'autorité/profil et les tests de confinement propres à une plateforme.


## 8. Mise à jour v1.8.0 — entrées malformées de l'enveloppe d'exécution

AC-022 référence désormais aussi les tests négatifs des valeurs de profil non textuelles (liste, objet, booléen, null) et des limites de scratch booléennes. L'auditeur retourne des constats structurés pour les types de profil malformés au lieu de lever une erreur de type Python, et ne traite plus `true` comme un budget entier positif. Ces tests améliorent uniquement la robustesse de l'auditeur d'enveloppe déclarative ; ils n'exécutent pas de code candidat et ne démontrent aucun sandbox/backend. L'instantané source du corpus est épinglé sur `9a519db4a65bea115994435898ea70296984900a`.


## 9. Mise à jour v1.9.0 — clés de délai dupliquées dans les jobs hébergés

AC-025 consigne une ambiguïté découverte lors de la revue de l'audit des délais muraux. Un job déclarant `timeout-minutes: 30`, puis `timeout-minutes: 999`, n'était pas rejeté : l'audit ne retenait que la première clé. L'audit signale désormais toute déclaration multiple, même lorsque la première valeur respecte la limite, et un test de régression couvre cette forme adversariale exacte. Cette correction ferme uniquement l'angle mort des clés dupliquées dans l'audit textuel contraint ; elle ne transforme pas la CI contrôlée par le candidat en frontière de confiance indépendante et ne fournit aucun confinement système.
