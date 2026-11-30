# Inventaire des branches et candidats à revue de nettoyage — 2026-11-30

**Statut :** instantané reproductible en lecture seule ; aucune branche supprimée. **Snapshot main :** `9af6c281a7d86e5d13715abd06a0ce438c6284c5`. **English:** [branch inventory](branch-audit-2026-11-30.md).

## 1. Méthode et instantané

L'instantané a été collecté via les API GitHub des branches et pull requests le 2026-11-30. **56 refs ont été observées**, dont la branche temporaire portant cet audit ; cette branche propre à l'audit est exclue de l'évaluation. **55 refs sont classifiées**, avec **0 pull request ouverte** au snapshot. L'auditeur d'association est [`scripts/audit-branch-inventory.py`](../../scripts/audit-branch-inventory.py) ; il ne supprime aucune branche et marque toute suppression comme non autorisée par l'audit.

Nombre de classifications :
- **1** branche par défaut (`main`) — conserver.
- **49** refs associées à des têtes de PR fusionnées sans PR ouverte — candidates à une revue de nettoyage seulement.
- **3** refs associées à des PR fermées non fusionnées — conserver en attendant la revue des différences/historiques.
- **2** refs sans association PR — examiner individuellement.

## 2. Correction importante du critère de suppression

Une PR fusionnée ne prouve pas à elle seule que sa branche ne contient aucun commit unique. Les fusions squash/rebase peuvent intégrer le patch tout en laissant les objets de commits d'origine hors de `main`. Les 49 refs de PR fusionnées ci-dessous ne sont donc **pas** déclarées supprimables sans risque. Avant toute suppression approuvée par le propriétaire, comparer l'ascendance et l'arbre/diff, vérifier qu'aucun travail unique ni référence externe ne doit être conservé, puis consigner le résultat. La disposition `owner-approved-cleanup-candidate` du script est une catégorie de revue seulement ; `deletionAllowedByThisAudit` reste faux.

Aucune protection de branche, ruleset ou paramètre du dépôt n'a été modifié. Aucune branche n'a été supprimée.

## 3. Branche par défaut

| Branche | SHA de tête | Disposition |
|---|---|---|
| `main` | `9af6c281a7d86e5d13715abd06a0ce438c6284c5` | conserver ; branche par défaut protégée |

## 4. Têtes de PR fusionnées — revue de nettoyage seulement

| Branche | SHA de tête | PR fusionnée | Disposition |
|---|---|---|---|
| `assurance/typed-justification-contract-2026-11-30` | `3603f97462830eedaee18e65ff250b621300eeb3` | [#245](https://github.com/Martin-PB/govcheck/pull/245) | merged PR head; compare commit/tree before owner-approved cleanup |
| `design/aggregate-ci-gate-architecture-2026-11-29` | `94676faa141c8a59bcbc74218fc74e0a0d27a0ca` | [#244](https://github.com/Martin-PB/govcheck/pull/244) | merged PR head; compare commit/tree before owner-approved cleanup |
| `docs/record-scoped-hosted-ci-authorization` | `f271cab610be59bec830f2a3285b7a1162c8ec4d` | [#215](https://github.com/Martin-PB/govcheck/pull/215) | merged PR head; compare commit/tree before owner-approved cleanup |
| `docs/refresh-adversarial-corpus-1.3.0` | `96faea028dc6707f0195bfae8414dbdaf9e66fa2` | [#236](https://github.com/Martin-PB/govcheck/pull/236) | merged PR head; compare commit/tree before owner-approved cleanup |
| `docs/unit-vs-bundle-validation-contract` | `7f0c58acb13d020771fddd00effda7ddb5f1b469` | [#209](https://github.com/Martin-PB/govcheck/pull/209) | merged PR head; compare commit/tree before owner-approved cleanup |
| `feat/audit-governance-model-workflow-routing` | `4c55aedb7bc60bc1038b0ad6d3919a5aabb53bf1` | [#214](https://github.com/Martin-PB/govcheck/pull/214) | merged PR head; compare commit/tree before owner-approved cleanup |
| `feat/ci-routing-glob-justifications` | `18b733500d069e8e9735aefa3d4de3a762f9f978` | [#205](https://github.com/Martin-PB/govcheck/pull/205) | merged PR head; compare commit/tree before owner-approved cleanup |
| `feat/ci-routing-model-category-audit` | `3e74d00dea8984bb466f18f389236568a2ff9afe` | [#206](https://github.com/Martin-PB/govcheck/pull/206) | merged PR head; compare commit/tree before owner-approved cleanup |
| `feat/ci-routing-model-dependency-audit` | `891129ce74a43973ebc8bd0045c5c287c2a36899` | [#207](https://github.com/Martin-PB/govcheck/pull/207) | merged PR head; compare commit/tree before owner-approved cleanup |
| `feat/read-only-github-ruleset-audit` | `c3826e7d121c1a5938bebd5ead71446ceaee3706` | [#208](https://github.com/Martin-PB/govcheck/pull/208) | merged PR head; compare commit/tree before owner-approved cleanup |
| `feat/validate-package-formal-schemas` | `6abf4749f3c36af05e144da27fc2198b27ad3e4a` | [#196](https://github.com/Martin-PB/govcheck/pull/196) | merged PR head; compare commit/tree before owner-approved cleanup |
| `fix/ci-routing-audit-unsupported-filters` | `2880fdda0672ce12523313e8a9894676dd7aa122` | [#195](https://github.com/Martin-PB/govcheck/pull/195) | merged PR head; compare commit/tree before owner-approved cleanup |
| `fix/pijul-provenance-change-set-digest` | `5f6091a8fae1fae2eb4d2762ace8eeca0423f861` | [#194](https://github.com/Martin-PB/govcheck/pull/194) | merged PR head; compare commit/tree before owner-approved cleanup |
| `fix/reproduction-audit-validation-dependency` | `91dc0cd7f5671edd81f4d4fcb4b7720db32682ec` | [#212](https://github.com/Martin-PB/govcheck/pull/212) | merged PR head; compare commit/tree before owner-approved cleanup |
| `fix/ruleset-audit-fail-closed-2026-11-29` | `d16c054568e659842c3bd0ecbe1fc848795300a6` | [#235](https://github.com/Martin-PB/govcheck/pull/235) | merged PR head; compare commit/tree before owner-approved cleanup |
| `formalize/candidate-relation-profile-schema-2026-11-29` | `8ac430fafdaa3e81ebebf2e4ba22eb909e68f6f2` | [#239](https://github.com/Martin-PB/govcheck/pull/239) | merged PR head; compare commit/tree before owner-approved cleanup |
| `formalize/partial-mapping-encoding-options-2026-11-29` | `681d7903ebe3976ddf38ad5eca1af73ba4dde545` | [#243](https://github.com/Martin-PB/govcheck/pull/243) | merged PR head; compare commit/tree before owner-approved cleanup |
| `maintenance/events-execution-isolation-corpus-2026-11-28` | `dfd22f9e6720776dd94a82b8a09c72a8320585ba` | [#224](https://github.com/Martin-PB/govcheck/pull/224) | merged PR head; compare commit/tree before owner-approved cleanup |
| `maintenance/portfolio-sync-2026-11-28` | `e650f6f1a90a76d9b456380a386b871ec6dafff0` | [#221](https://github.com/Martin-PB/govcheck/pull/221) | merged PR head; compare commit/tree before owner-approved cleanup |
| `maintenance/portfolio-sync-acceptance-and-mapping-2026-11-29` | `2c058f8629b7382177dacd2a1ae66c5bef715e48` | [#242](https://github.com/Martin-PB/govcheck/pull/242) | merged PR head; compare commit/tree before owner-approved cleanup |
| `maintenance/refresh-branch-audit-2026-11-29` | `f9eeac45c3ee1610c1fae9f848534a1690ca7f85` | [#238](https://github.com/Martin-PB/govcheck/pull/238) | merged PR head; compare commit/tree before owner-approved cleanup |
| `maintenance/semantic-audit-event-2026-11-28` | `5c19f402868e7b4d9d56f6822ff812444c252823` | [#226](https://github.com/Martin-PB/govcheck/pull/226) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/assurance-chain-examples-2026-11-29` | `8c2407211a7d48a51129f99c5492b0dfc7c9ff71` | [#229](https://github.com/Martin-PB/govcheck/pull/229) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/check-execution-isolation-2026-11-28` | `65506fc9dedd0e9d956e3b6a93b13c91f2b31332` | [#222](https://github.com/Martin-PB/govcheck/pull/222) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/complete-critique-findings-matrix` | `b10c5d144205ccd016ed43ef506960ba72014b1b` | [#213](https://github.com/Martin-PB/govcheck/pull/213) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/reference-status-profile-2026-11-29` | `679d21ed8d2919cbb646b25490b8f52737121037` | [#230](https://github.com/Martin-PB/govcheck/pull/230) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/refresh-historical-and-privateer-2026-11-29` | `1fb1c55464c268bb07039acc1b2ac635334483ae` | [#237](https://github.com/Martin-PB/govcheck/pull/237) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/reproduce-critique-129-current-main` | `e9f1f33d5fc68136e2522b69946504463ff34ab3` | [#211](https://github.com/Martin-PB/govcheck/pull/211) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/semantic-mapping-audit-2026-11-28` | `39f8012bb9e452a63ba592b993b616d51390c378` | [#225](https://github.com/Martin-PB/govcheck/pull/225) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/source-grounded-ontology-crosswalk` | `309949e019150629b5b6aa936dbf33adb18ade64` | [#217](https://github.com/Martin-PB/govcheck/pull/217) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/threat-model-coverage-audit-2026-11-28` | `afc4f0b08f48cf0c9efc28f6f7a1b86c13aabada` | [#219](https://github.com/Martin-PB/govcheck/pull/219) | merged PR head; compare commit/tree before owner-approved cleanup |
| `research/typed-metamodel-relation-candidate` | `d81e03c24e2bf44620a80d8bf1d58bf7427d62be` | [#216](https://github.com/Martin-PB/govcheck/pull/216) | merged PR head; compare commit/tree before owner-approved cleanup |
| `security/untrusted-check-execution-contract-2026-11-30` | `64365c5b56dcc6f6608475606c1eebd3488c323a` | [#247](https://github.com/Martin-PB/govcheck/pull/247) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/acceptance-and-forge-identity-fixtures` | `893a3780e0f1564fcb036e5904bf9e6c16d940f3` | [#200](https://github.com/Martin-PB/govcheck/pull/200) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/assurance-evaluation-schema-fixture` | `6cb90e3b49d492375e78ead274f436173caf4b17` | [#203](https://github.com/Martin-PB/govcheck/pull/203) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/attestation-trust-policy-fixture` | `9b682d04348f233dd5489fecf622d286722f81b0` | [#201](https://github.com/Martin-PB/govcheck/pull/201) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/independent-review-schema-fixture` | `739d00926af142848f72ff64dce11c705be4e04b` | [#198](https://github.com/Martin-PB/govcheck/pull/198) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/journal-event-schema-fixture` | `2a3c91902d0d0f91cbde30b7228f722a830ef42f` | [#204](https://github.com/Martin-PB/govcheck/pull/204) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/journal-receipt-schema-fixtures` | `331eda393f8884cf510dcb19df0dccdab34c2f00` | [#202](https://github.com/Martin-PB/govcheck/pull/202) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/validate-package-schema-fixtures` | `d282bc3c50b2ab113a634d385d8bacd267c3dd91` | [#197](https://github.com/Martin-PB/govcheck/pull/197) | merged PR head; compare commit/tree before owner-approved cleanup |
| `test/vcs-provenance-schema-fixture` | `0a0722c32bd775bb8d6fd0994c81e3ebe8e07486` | [#199](https://github.com/Martin-PB/govcheck/pull/199) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/adversarial-candidate-corpus-v1` | `b67ff68ccc0c7e03b04fb05fbf8f4129ec51a8f2` | [#220](https://github.com/Martin-PB/govcheck/pull/220) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/adversarial-workflow-routing-cases` | `887951231bcbf67eef61d3a085e554437cc5ef16` | [#223](https://github.com/Martin-PB/govcheck/pull/223) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/complete-lean-axiom-report-inventory-2026-11-30` | `755e5cf15f18ccf15d199b1a48949c7654536d1d` | [#246](https://github.com/Martin-PB/govcheck/pull/246) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/lean-axiom-injection-fixtures-2026-11-28` | `524f42ae6014ade509e9c96884c5c901cabdb7e1` | [#228](https://github.com/Martin-PB/govcheck/pull/228) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/partial-mapping-composition-counterexample-2026-11-29` | `a8179442aa7ebee977bc398d457ec4d08e78a798` | [#234](https://github.com/Martin-PB/govcheck/pull/234) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/pijul-remote-boundary-corpus-1.5.0` | `cde34dde5cfb545d3130be3238ec2fa3a10a9498` | [#241](https://github.com/Martin-PB/govcheck/pull/241) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/ruleset-gap-corpus-1.4.0` | `3077a27ac8b6996b1a84078e6e743bf1ff17e258` | [#240](https://github.com/Martin-PB/govcheck/pull/240) | merged PR head; compare commit/tree before owner-approved cleanup |
| `verification/tlc-report-provenance-2026-11-28` | `b9494edff620c5fc123e844e8af56b2ba52d91af` | [#227](https://github.com/Martin-PB/govcheck/pull/227) | merged PR head; compare commit/tree before owner-approved cleanup |

## 5. Têtes de PR fermées non fusionnées — conserver

| Branche | SHA de tête | PR fermée | Disposition |
|---|---|---|---|
| `maintenance/branch-audit-2026-11-29` | `94d2cb7ec46eef3e8033065b4e86069c1c0f2764` | [#231](https://github.com/Martin-PB/govcheck/pull/231) | closed without merge; retain until unique diff/history reviewed |
| `research/privateerproj-assessment-2026-11-29` | `bc961f56ece469cc93393172f77518e1da8b7f41` | [#233](https://github.com/Martin-PB/govcheck/pull/233) | closed without merge; retain until unique diff/history reviewed |
| `research/source-identification-issues-64-66-2026-11-29` | `a3fefa243d579ba8f1cd5ec68ffd75fc16675052` | [#232](https://github.com/Martin-PB/govcheck/pull/232) | closed without merge; retain until unique diff/history reviewed |

Ces trois têtes sont les PR #231, #232 et #233. Elles sont fermées sans fusion et leurs historiques restent distincts de main. Même lorsque des PR ultérieures ont intégré des contenus de fichiers similaires, cet instantané ne prétend pas que leurs commits uniques sont jetables.

## 6. Branches sans association — revue manuelle

| Branche | SHA de tête | Association PR | Disposition |
|---|---|---|---|
| `formalize/justification-chain-record-contract-2026-11-29` | `2dd60be3748dbfa46b83a7e9f778eece3680c2e9` | none | 0 commits ahead / 3 behind main; no unique commits; owner-approved cleanup candidate after tree check |
| `verification/tlc-report-replay-binding-2026-11-29` | `97e1761cb230e9bbef3517ca4af5e6a6e9ddf156` | none | 8 commits ahead / 87 behind main; preserve and inspect unique TLC report-manifest work |

La branche de replay des rapports TLC a **8 commits en avance et 87 en retard** sur le snapshot main actuel ; elle contient du travail unique et doit être conservée pour revue. La branche de contrat de chaîne de justification est **0 en avance et 3 en retard** ; elle n'a pas de commit unique par rapport à main, mais le nettoyage exige toujours l'approbation du propriétaire et une vérification finale de l'arbre.

## 7. Reproduction

Avec GitHub CLI authentifié en lecture :

```sh
gh api --paginate --slurp repos/Martin-PB/govcheck/branches > /tmp/govcheck-branches.json
gh api --paginate --slurp 'repos/Martin-PB/govcheck/pulls?state=all&per_page=100' > /tmp/govcheck-pulls.json
python3 scripts/audit-branch-inventory.py --branches /tmp/govcheck-branches.json --pulls /tmp/govcheck-pulls.json --default-branch main --pretty > /tmp/govcheck-branch-inventory.json
```

Exclure la branche temporaire d'audit lors de la reproduction de cet instantané. Pour les deux refs sans association, la comparaison contre main a été interrogée avec leurs SHA exacts :
- `2dd60be3748dbfa46b83a7e9f778eece3680c2e9` : ahead 0, behind 3.
- `97e1761cb230e9bbef3517ca4af5e6a6e9ddf156` : ahead 8, behind 87.

Le script classe uniquement les associations aux PR. Il ne prouve pas l'équivalence d'ascendance/arbre, n'inspecte pas les refs cachées ou rulesets et ne réalise aucun nettoyage.

## 8. Frontière de décision du propriétaire

Cet audit propose une revue de nettoyage, pas une suppression. Le retrait d'une branche reste une action distincte et explicite du propriétaire après vérification des commits/de l'arbre. L'issue reste ouverte jusqu'à décision du propriétaire d'approuver le nettoyage ou de conserver les refs.
