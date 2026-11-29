# Inventaire des branches et candidats à suppression — 2026-11-29

**Statut :** audit en lecture seule ; aucune branche supprimée. **Instantané :** `main` à `7366914aa347f87b1ce817c90f468cfa9688a45c`. **English:** [branch inventory and deletion candidates](branch-audit-2026-11-29.md).

## Méthode

L'inventaire compare les refs de branches du dépôt aux enregistrements de pull requests GitHub : têtes de PR ouvertes et PR closes fusionnées dans `main`. Une branche issue d'une PR fusionnée n'est candidate à la suppression que si aucune PR ouverte ne l'utilise. L'audit ne déduit pas qu'une branche peut être supprimée simplement parce qu'elle est ancienne ou non protégée.

## Synthèse de l'instantané

- Refs de branches observées : **38**.
- Branche par défaut protégée : `main` — à conserver.
- Branches associées à des PR fusionnées dans `main`, sans PR ouverte utilisant leur tête : **31** — éligibles à un nettoyage approuvé par le propriétaire.
- Branches utilisées par des PR ouvertes : **5** — à conserver.
- Branches sans association : **1** — à examiner individuellement ; aucune suppression automatique.

## Branches candidates après fusion des PR

| Branche | PR fusionnée | Évidence |
|---|---:|---|
| `docs/record-scoped-hosted-ci-authorization` | [#215](https://github.com/Martin-PB/govcheck/pull/215) | merged into main; no open PR references this head |
| `docs/unit-vs-bundle-validation-contract` | [#209](https://github.com/Martin-PB/govcheck/pull/209) | merged into main; no open PR references this head |
| `feat/audit-governance-model-workflow-routing` | [#214](https://github.com/Martin-PB/govcheck/pull/214) | merged into main; no open PR references this head |
| `feat/ci-routing-glob-justifications` | [#205](https://github.com/Martin-PB/govcheck/pull/205) | merged into main; no open PR references this head |
| `feat/ci-routing-model-category-audit` | [#206](https://github.com/Martin-PB/govcheck/pull/206) | merged into main; no open PR references this head |
| `feat/ci-routing-model-dependency-audit` | [#207](https://github.com/Martin-PB/govcheck/pull/207) | merged into main; no open PR references this head |
| `feat/read-only-github-ruleset-audit` | [#208](https://github.com/Martin-PB/govcheck/pull/208) | merged into main; no open PR references this head |
| `feat/validate-package-formal-schemas` | [#196](https://github.com/Martin-PB/govcheck/pull/196) | merged into main; no open PR references this head |
| `fix/ci-routing-audit-unsupported-filters` | [#195](https://github.com/Martin-PB/govcheck/pull/195) | merged into main; no open PR references this head |
| `fix/pijul-provenance-change-set-digest` | [#194](https://github.com/Martin-PB/govcheck/pull/194) | merged into main; no open PR references this head |
| `fix/reproduction-audit-validation-dependency` | [#212](https://github.com/Martin-PB/govcheck/pull/212) | merged into main; no open PR references this head |
| `maintenance/events-execution-isolation-corpus-2026-11-28` | [#224](https://github.com/Martin-PB/govcheck/pull/224) | merged into main; no open PR references this head |
| `maintenance/portfolio-sync-2026-11-28` | [#221](https://github.com/Martin-PB/govcheck/pull/221) | merged into main; no open PR references this head |
| `maintenance/semantic-audit-event-2026-11-28` | [#226](https://github.com/Martin-PB/govcheck/pull/226) | merged into main; no open PR references this head |
| `research/check-execution-isolation-2026-11-28` | [#222](https://github.com/Martin-PB/govcheck/pull/222) | merged into main; no open PR references this head |
| `research/complete-critique-findings-matrix` | [#213](https://github.com/Martin-PB/govcheck/pull/213) | merged into main; no open PR references this head |
| `research/reproduce-critique-129-current-main` | [#211](https://github.com/Martin-PB/govcheck/pull/211) | merged into main; no open PR references this head |
| `research/semantic-mapping-audit-2026-11-28` | [#225](https://github.com/Martin-PB/govcheck/pull/225) | merged into main; no open PR references this head |
| `research/source-grounded-ontology-crosswalk` | [#217](https://github.com/Martin-PB/govcheck/pull/217) | merged into main; no open PR references this head |
| `research/threat-model-coverage-audit-2026-11-28` | [#219](https://github.com/Martin-PB/govcheck/pull/219) | merged into main; no open PR references this head |
| `research/typed-metamodel-relation-candidate` | [#216](https://github.com/Martin-PB/govcheck/pull/216) | merged into main; no open PR references this head |
| `test/acceptance-and-forge-identity-fixtures` | [#200](https://github.com/Martin-PB/govcheck/pull/200) | merged into main; no open PR references this head |
| `test/assurance-evaluation-schema-fixture` | [#203](https://github.com/Martin-PB/govcheck/pull/203) | merged into main; no open PR references this head |
| `test/attestation-trust-policy-fixture` | [#201](https://github.com/Martin-PB/govcheck/pull/201) | merged into main; no open PR references this head |
| `test/independent-review-schema-fixture` | [#198](https://github.com/Martin-PB/govcheck/pull/198) | merged into main; no open PR references this head |
| `test/journal-event-schema-fixture` | [#204](https://github.com/Martin-PB/govcheck/pull/204) | merged into main; no open PR references this head |
| `test/journal-receipt-schema-fixtures` | [#202](https://github.com/Martin-PB/govcheck/pull/202) | merged into main; no open PR references this head |
| `test/validate-package-schema-fixtures` | [#197](https://github.com/Martin-PB/govcheck/pull/197) | merged into main; no open PR references this head |
| `test/vcs-provenance-schema-fixture` | [#199](https://github.com/Martin-PB/govcheck/pull/199) | merged into main; no open PR references this head |
| `verification/adversarial-candidate-corpus-v1` | [#220](https://github.com/Martin-PB/govcheck/pull/220) | merged into main; no open PR references this head |
| `verification/adversarial-workflow-routing-cases` | [#223](https://github.com/Martin-PB/govcheck/pull/223) | merged into main; no open PR references this head |

Ces refs ne sont plus nécessaires pour conserver sur `main` le changement de la PR fusionnée ; il s'agit d'une recommandation de maintenance uniquement. La suppression de branche est une action administrative distincte et irréversible, non effectuée ici.

## Branches de PR ouvertes — à conserver

| Branche | PR | Disposition |
|---|---:|---|
| `research/assurance-chain-examples-2026-11-29` | [#229](https://github.com/Martin-PB/govcheck/pull/229) | open PR; retain |
| `research/reference-status-profile-2026-11-29` | [#230](https://github.com/Martin-PB/govcheck/pull/230) | open PR; retain |
| `verification/lean-axiom-injection-fixtures-2026-11-28` | [#228](https://github.com/Martin-PB/govcheck/pull/228) | open PR; retain |
| `verification/tlc-report-provenance-2026-11-28` | [#227](https://github.com/Martin-PB/govcheck/pull/227) | open PR; retain |

Les quatre PR attendent toujours une revue ; la protection de branche reste en vigueur.

## Branche non associée — revue du propriétaire

| Branche | SHA de tête | Constat |
|---|---|---|
| `maintenance/branch-audit-2026-11-29` | `7366914aa347f87b1ce817c90f468cfa9688a45c` | no open or merged PR reference found; owner review required |
| `verification/tlc-report-replay-binding-2026-11-29` | `97e1761cb230e9bbef3517ca4af5e6a6e9ddf156` | no open or merged PR reference found; owner review required |

La branche non associée `verification/tlc-report-replay-binding-2026-11-29` a été créée pendant le travail actuel pour une implémentation AC-018 en doublon, puis abandonnée au profit de la PR existante [#227](https://github.com/Martin-PB/govcheck/pull/227). Elle n'a pas de PR et n'est pas fusionnée dans main. Je recommande de supprimer cette branche redondante après confirmation du propriétaire ; je ne l'ai pas supprimée.


**Mise à jour de l'instantané :** les PR [#232](https://github.com/Martin-PB/govcheck/pull/232) et [#233](https://github.com/Martin-PB/govcheck/pull/233) ont été ouvertes après cet inventaire. Le nombre actuel de branches de PR ouvertes est désormais **7** ; l'inventaire du 2026-11-29 ci-dessus reste un instantané historique. Ne procéder à aucune suppression sans un inventaire récent.

## Disposition

- Aucune suppression de branche n'a été exécutée.
- Les refs issues de PR fusionnées ci-dessus sont proposées pour un nettoyage approuvé par le propriétaire.
- Les refs de PR ouvertes et `main` sont explicitement exclues.
- Refaire cet audit juste avant toute suppression ; les refs et états des PR peuvent évoluer.
