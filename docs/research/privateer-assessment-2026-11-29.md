# Privateer / OSPS assessment integration study — 2026-11-29

**Status:** source-grounded integration study for issue #57; no adoption. **French:** [étude d'intégration Privateer / OSPS](privateer-assessment-2026-11-29.fr.md).

## 1. Identity and current maturity

The target is **[Privateer Core (`pvtr`)](../references.md#r-250)**, maintained by `privateerproj`, not the separate `privateer-agent` repository and not the GitHub scanner plugin alone.

- Core repository: [privateerproj/pvtr](https://github.com/privateerproj/pvtr).
- Latest release observed on 2026-11-29: **v0.24.3**, published 2026-11-14; release tag is the reproducible source identity for this snapshot.
- License: Apache-2.0.
- The project joined the [OpenSSF Sandbox](../references.md#r-254) on 2026-10-13. Sandbox participation is a project-development/maturity signal, not a security certification or graduation.
- Core is a plugin orchestrator. [Official documentation](../references.md#r-251) states that **all validation logic lives in plugins; Core itself checks nothing**.

## 2. Architecture and outputs ([R-251](../references.md#r-251))

Privateer separates five roles:

1. **[OSPS Baseline](../references.md#r-252)** — external security-control catalog.
2. **[Gemara Layer 2](../references.md#r-253)** — machine-readable control catalog/requirements.
3. **Plugin** — gathers data about a target and runs assessment steps.
4. **Privateer Core / SDK** — launches plugins, applies configuration/applicability and collects results.
5. **Gemara Layer 5 EvaluationLog** — structured assessment record; Privateer can also emit report formats such as JSON/SARIF and publish results through external reporting services.

The GitHub repository scanner is the OpenSSF plugin [ossf/pvtr-github-repo-scanner](../references.md#r-255), distinct from Core. Its current README says the bundled `osps-baseline` catalog follows the latest bundled Baseline (2026-08), while pinned catalog versions are available. It reports that maturity-level 1 checks are the most rigorously tested; levels 2 and 3 may be less rigorously tested and some assessments require manual review.

## 3. Result semantics — do not collapse into GovCheck status

Privateer reports six control outcomes:

| Privateer outcome | Meaning in its own assessment chain | GovCheck treatment proposed |
|---|---|---|
| `Passed` | Plugin observed the requirement met | External testimony only; not GovCheck acceptance or proof |
| `Failed` | Plugin observed a requirement not met | Preserve source finding; mapping to a GovCheck claim requires a relation profile |
| `NeedsReview` | Data absent/ambiguous or human decision required | Preserve as unresolved; never normalize to pass |
| `NotApplicable` | Control does not apply to the target | Preserve applicability rationale and source scope |
| `NotRun` | Assessment step did not execute | Missing evidence, not a negative or positive result |
| `Unknown` | Plugin could not evaluate, often because payload was unusable | Blocking unknown; preserve loader/plugin error |

A zero exit code means Privateer considers every control in that run passed. That is a tool-run outcome, not proof of the correctness of the plugin, its data collection, its catalog interpretation, or a GovCheck governance decision.

## 4. Relationship to Gemara and OSPS Baseline

- **Gemara** is the structured model used by the assessment ecosystem; it is not itself the evaluator.
- **OSPS Baseline** is a published catalog of project-security controls. The 2026.08.28 release page states that external framework mappings are references to related controls, not guaranteed full matches or functional equivalence.
- **Privateer** is an evaluation harness that applies plugins to selected controls and produces logs.
- **The GitHub repository scanner** is one particular plugin and its implementation/testing maturity is not the maturity of every Privateer plugin.

Do not infer that a Gemara log, OSPS control, Privateer result and GovCheck assurance claim have interchangeable semantics.

## 5. Possible GovCheck adapter

**Potentially useful:** a read-only importer for a pinned Gemara EvaluationLog, if GovCheck later needs external OSPS assessments as evidence.

The importer would need to preserve at minimum:
- exact target/repository identity and revision;
- Privateer Core, SDK and plugin versions/digests;
- catalog ID/version and applicability filter;
- run ID, timestamp, environment and collection provenance;
- original control ID, outcome, confidence/message and full source record;
- report digest and any signature/provenance verification result;
- source outcomes `NeedsReview`, `NotApplicable`, `NotRun` and `Unknown` without collapsing them.

Only a separately reviewed relation profile could connect an OSPS control to a GovCheck requirement or claim. Importing an EvaluationLog would create evidence/testimony, not an adopted policy, proof, authority decision or publication authorization.

## 6. Risks and limits

- All assessment logic resides in plugins; trust and quality are plugin-specific.
- Plugins may access remote APIs and require credentials; scope and collection completeness matter.
- A plugin's `Passed` result is an observation produced by that implementation, not a theorem.
- The OSPS scanner documents uneven maturity across control levels and manual-review outcomes.
- The OpenSSF Sandbox status is not a security audit or production suitability guarantee.
- Privateer is not a repository lifecycle governance system: it does not replace GovCheck's authority model, logical journal, applicability/publication arbitration, exceptions, prospective revocation or repository acceptance boundary.

## 7. Disposition

**Do not adopt Privateer Core or the OSPS scanner as a mandatory GovCheck dependency or acceptance authority.** Retain Privateer as a possible external evidence provider. If an adapter is later justified, begin with a version-pinned, offline EvaluationLog fixture importer and explicit control-to-claim mapping profile; do not launch plugins from GovCheck's trusted evaluator path.

This closes the research question for issue #57 at the recommendation level. It does not authorize implementation or adoption.
