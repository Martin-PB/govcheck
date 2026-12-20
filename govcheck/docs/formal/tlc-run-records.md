# Durable TLA+/TLC execution records

GovCheck distinguishes SANY parsing/semantic processing, TLC model checking under one exact finite configuration, and theorem proving. A TLC result is never described as a theorem proof.

The reusable workflow emits a versioned `govcheck.tlc-run-manifest/v2` record with raw SANY/TLC output and the pinned tool checksum. It binds the run ID/attempt, event and PR head/base when supplied, checked-out commit, model/configuration/workflow Git blob identities, toolchain versions, detected Java runtime version, configured invariants/properties, parsed state counts/depth, outcomes, and SHA-256/byte lengths of each raw report.

Metrics and the conclusion are derived from actual TLC output. A successful process exit without the expected completion marker and complete state-space summary is `incomplete-or-unparsed`, not `no-counterexample`. A reported invariant/property violation is distinguished from a runner/tool failure. Configured checks are read from the configuration file; this does not prove implementation conformance.

## Integrity and trust boundary

The manifest is an **unsigned integrity record**, not an authenticated attestation. Verification detects source/report drift in the same checkout; it does not prove who ran the tool, protect against a compromised runner, authenticate the uploaded artifact, or prove model-to-implementation refinement.

The workflow uploads raw reports and the manifest as a GitHub Actions artifact with an explicit 90-day retention. This is retrievable CI evidence, not permanent archival. Results relied upon beyond artifact retention must be promoted into a reviewed, commit-bound execution record (for example, an architecture record plus the exact raw report attached to a GitHub Release). Do not copy a passing summary into the stable artifact catalogue without exact source/tool identities and abstraction limits.

## Format and verification

- Schema: `formal/schemas/tlc-run-manifest-v2.schema.json`
- Generator/verifier: repository-level maintenance script `scripts/tlc-run-manifest.py`
- Tests: repository test `tests/test_tlc_run_manifest.py`
- Reusable workflow: repository workflow `.github/workflows/tla-model-reusable.yml`

```sh
python3 scripts/tlc-run-manifest.py --model GovCheckLifecycle --config GovCheckLifecycle.cfg --output tlc-run-manifest.json
python3 scripts/tlc-run-manifest.py --verify tlc-run-manifest.json
```

Successful integrity verification means only that the manifest matches the checked-out sources and local report bytes. It does not change the SANY/TLC conclusion or upgrade model checking into theorem proving.
