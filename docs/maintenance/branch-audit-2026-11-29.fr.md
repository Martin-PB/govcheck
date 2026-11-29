# Inventaire des branches et candidats à suppression — 2026-11-29

**Statut :** inventaire en lecture seule ; aucune branche supprimée. **Instantané :** `main` à `253aad701e7bc99ecd0ebff4475e7cd4550b7d50`. **English:** [branch inventory and deletion candidates](branch-audit-2026-11-29.md).

## Méthode et instantané

L'inventaire compare les 44 références de branches visibles à l'instantané aux 100 premiers enregistrements de pull requests du dépôt (qui couvrent toutes les PR associées aux références listées). Chaque tête de branche a été comparée au SHA de tête de la PR correspondante. Cet audit classe les références ; il ne supprime ni ne modifie aucune branche.

- **44 références au total :** `main` protégée et 43 branches de travail.
- **39 branches** sont les têtes exactes de PR fusionnées dans `main`, sans PR ouverte utilisant leur tête. Ce sont des **candidates à un nettoyage approuvé par le propriétaire**, pas des instructions de suppression automatique.
- **1 branche** est utilisée par la PR ouverte #231 ; à conserver jusqu'à résolution.
- **2 branches** appartiennent aux PR fermées sans fusion #232 et #233. Leur contenu a été remplacé par la PR #237 fusionnée, mais leurs références restent des historiques non fusionnés ; elles sont conservées dans l'attente d'une décision explicite du propriétaire.
- **1 branche sans association** (`verification/tlc-report-replay-binding-2026-11-29`) n'a aucun enregistrement de PR. Ses huit commits implémentent une première itération du manifeste TLC/AC-018 ; la branche principale contient désormais l'implémentation ultérieure `scripts/tlc-run-manifest.py`, `tests/test_tlc_run_manifest.py` et la couverture AC-018 via la PR #227. Elle est classée **remplacée, à conserver dans l'attente d'une décision du propriétaire**, et non comme branche fusionnée.
- La branche d'audit créée pour produire ce rapport actualisé l'a été après l'instantané et est exclue du décompte de 44 références.

## Références protégées et actives

| Branche | PR | SHA de tête | Disposition |
|---|---:|---|---|
| `main` | — | `253aad701e7b` | Branche par défaut protégée ; conserver |
| `maintenance/branch-audit-2026-11-29` | [#231](https://github.com/Martin-PB/govcheck/pull/231) | `94d2cb7ec46e` | PR ouverte ; conserver jusqu'au remplacement du rapport |
| `research/privateerproj-assessment-2026-11-29` | [#233](https://github.com/Martin-PB/govcheck/pull/233) | `bc961f56ece4` | Fermée sans fusion ; remplacée par #237 ; conserver dans l'attente d'une décision |
| `research/source-identification-issues-64-66-2026-11-29` | [#232](https://github.com/Martin-PB/govcheck/pull/232) | `a3fefa243d57` | Fermée sans fusion ; remplacée par #237 ; conserver dans l'attente d'une décision |
| `verification/tlc-report-replay-binding-2026-11-29` | — | `97e1761cb230` | Sans association ; ancienne implémentation AC-018 remplacée par #227/la branche principale ; conserver dans l'attente d'une décision |

## Références de branches de PR fusionnées : candidates au nettoyage

Une branche n'est listée que si son SHA de tête actuel correspond à la tête enregistrée par une PR fusionnée et qu'aucune PR ouverte ne référence cette branche.

| Branche | PR fusionnée | SHA de tête actuel |
|---|---:|---|
| `docs/record-scoped-hosted-ci-authorization` | [#215](https://github.com/Martin-PB/govcheck/pull/215) | `f271cab610be` |
| `docs/refresh-adversarial-corpus-1.3.0` | [#236](https://github.com/Martin-PB/govcheck/pull/236) | `96faea028dc6` |
| `docs/unit-vs-bundle-validation-contract` | [#209](https://github.com/Martin-PB/govcheck/pull/209) | `7f0c58acb13d` |
| `feat/audit-governance-model-workflow-routing` | [#214](https://github.com/Martin-PB/govcheck/pull/214) | `4c55aedb7bc6` |
| `feat/ci-routing-glob-justifications` | [#205](https://github.com/Martin-PB/govcheck/pull/205) | `18b733500d06` |
| `feat/ci-routing-model-category-audit` | [#206](https://github.com/Martin-PB/govcheck/pull/206) | `3e74d00dea89` |
| `feat/ci-routing-model-dependency-audit` | [#207](https://github.com/Martin-PB/govcheck/pull/207) | `891129ce74a4` |
| `feat/read-only-github-ruleset-audit` | [#208](https://github.com/Martin-PB/govcheck/pull/208) | `c3826e7d121c` |
| `feat/validate-package-formal-schemas` | [#196](https://github.com/Martin-PB/govcheck/pull/196) | `6abf4749f3c3` |
| `fix/ci-routing-audit-unsupported-filters` | [#195](https://github.com/Martin-PB/govcheck/pull/195) | `2880fdda0672` |
| `fix/pijul-provenance-change-set-digest` | [#194](https://github.com/Martin-PB/govcheck/pull/194) | `5f6091a8fae1` |
| `fix/reproduction-audit-validation-dependency` | [#212](https://github.com/Martin-PB/govcheck/pull/212) | `91dc0cd7f567` |
| `fix/ruleset-audit-fail-closed-2026-11-29` | [#235](https://github.com/Martin-PB/govcheck/pull/235) | `d16c054568e6` |
| `maintenance/events-execution-isolation-corpus-2026-11-28` | [#224](https://github.com/Martin-PB/govcheck/pull/224) | `dfd22f9e6720` |
| `maintenance/portfolio-sync-2026-11-28` | [#221](https://github.com/Martin-PB/govcheck/pull/221) | `e650f6f1a90a` |
| `maintenance/semantic-audit-event-2026-11-28` | [#226](https://github.com/Martin-PB/govcheck/pull/226) | `5c19f402868e` |
| `research/assurance-chain-examples-2026-11-29` | [#229](https://github.com/Martin-PB/govcheck/pull/229) | `8c2407211a7d` |
| `research/check-execution-isolation-2026-11-28` | [#222](https://github.com/Martin-PB/govcheck/pull/222) | `65506fc9dedd` |
| `research/complete-critique-findings-matrix` | [#213](https://github.com/Martin-PB/govcheck/pull/213) | `b10c5d144205` |
| `research/reference-status-profile-2026-11-29` | [#230](https://github.com/Martin-PB/govcheck/pull/230) | `679d21ed8d29` |
| `research/refresh-historical-and-privateer-2026-11-29` | [#237](https://github.com/Martin-PB/govcheck/pull/237) | `1fb1c55464c2` |
| `research/reproduce-critique-129-current-main` | [#211](https://github.com/Martin-PB/govcheck/pull/211) | `e9f1f33d5fc6` |
| `research/semantic-mapping-audit-2026-11-28` | [#225](https://github.com/Martin-PB/govcheck/pull/225) | `39f8012bb9e4` |
| `research/source-grounded-ontology-crosswalk` | [#217](https://github.com/Martin-PB/govcheck/pull/217) | `309949e01915` |
| `research/threat-model-coverage-audit-2026-11-28` | [#219](https://github.com/Martin-PB/govcheck/pull/219) | `afc4f0b08f48` |
| `research/typed-metamodel-relation-candidate` | [#216](https://github.com/Martin-PB/govcheck/pull/216) | `d81e03c24e2b` |
| `test/acceptance-and-forge-identity-fixtures` | [#200](https://github.com/Martin-PB/govcheck/pull/200) | `893a3780e0f1` |
| `test/assurance-evaluation-schema-fixture` | [#203](https://github.com/Martin-PB/govcheck/pull/203) | `6cb90e3b49d4` |
| `test/attestation-trust-policy-fixture` | [#201](https://github.com/Martin-PB/govcheck/pull/201) | `9b682d04348f` |
| `test/independent-review-schema-fixture` | [#198](https://github.com/Martin-PB/govcheck/pull/198) | `739d00926af1` |
| `test/journal-event-schema-fixture` | [#204](https://github.com/Martin-PB/govcheck/pull/204) | `2a3c91902d0d` |
| `test/journal-receipt-schema-fixtures` | [#202](https://github.com/Martin-PB/govcheck/pull/202) | `331eda393f88` |
| `test/validate-package-schema-fixtures` | [#197](https://github.com/Martin-PB/govcheck/pull/197) | `d282bc3c50b2` |
| `test/vcs-provenance-schema-fixture` | [#199](https://github.com/Martin-PB/govcheck/pull/199) | `0a0722c32bd7` |
| `verification/adversarial-candidate-corpus-v1` | [#220](https://github.com/Martin-PB/govcheck/pull/220) | `b67ff68ccc0c` |
| `verification/adversarial-workflow-routing-cases` | [#223](https://github.com/Martin-PB/govcheck/pull/223) | `887951231bcb` |
| `verification/lean-axiom-injection-fixtures-2026-11-28` | [#228](https://github.com/Martin-PB/govcheck/pull/228) | `524f42ae6014` |
| `verification/partial-mapping-composition-counterexample-2026-11-29` | [#234](https://github.com/Martin-PB/govcheck/pull/234) | `a8179442aa7e` |
| `verification/tlc-report-provenance-2026-11-28` | [#227](https://github.com/Martin-PB/govcheck/pull/227) | `b9494edff620` |

## Sécurité et prochaine étape

Ce rapport, pas plus que l'issue #76, n'autorise la suppression d'une branche. Avant tout nettoyage, relire la référence distante et ses associations de PR, confirmer le SHA exact et l'absence de commits uniques ou de consommateurs externes, puis obtenir l'approbation explicite du propriétaire pour chaque opération destructive. L'ancien rapport de la PR #231 reposait sur `7366914` ; il est remplacé par cet instantané fondé sur la branche principale actuelle.
