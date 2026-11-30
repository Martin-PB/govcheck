# GovCheck governance package

**Fran`"ais :** [README.fr.md](README.fr.md)

This folder is the **only** part of the GovCheck repository meant to be copied into another repository to govern it. Run `python3 govcheck/bootstrap.py TARGET_DIR` (or copy govcheck/ as-is into the target repository's root) and follow the bootstrap policy.

## Independent release versions

The repository release, the GovCheck product release and the reusable **govcheck/** governance-package release are distinct identities. The product and package have independent SemVer contracts; a product release may pin a package release but does not assign or increment its version. The planned first GovCheck product baseline is **0.1.0**, not yet published or authorized. The reusable package's first version is independent and remains unassigned until its own initial-publication decision and immutable release manifest exist. See the repository's ADR 0004 and Architecture 0017–0018.


## Contents (planned layout)

- specifications/ — normative governance specifications (bilingual, English default)
- formal/ — lifecycle model (TLA+), transition registry, artifact catalogue, JSON schemas
- docs/formal/ — lifecycle model documentation and generated diagram
- scripts/ — deterministic diagram generator and drift check
- attestation.py — in-toto Statement/DSSE payload profile (signature verification remains external)
- attestation_verify.py — optional pinned OpenSSL/Ed25519 DSSE verifier
- journal.py — local append-only SQLite journal and durable receipts
- .github/workflows/ — CI workflow template (kept in sync with the meta repository by a check)
- BOOTSTRAP_GOVERNANCE.md — temporary bootstrap policy
- decisions/ — guide and template for the **target repository's own** decision register (no GovCheck decisions here)
- docs/architecture/ — guide for the target repository's own architecture records

## Two levels

GovCheck's own governance history (architecture records, ADRs, deliberations) lives at the meta level of the GovCheck repository and is deliberately **not** part of this package. See ADR 0003 in the GovCheck repository.

## Bootstrapping an existing repository (inspect / plan / apply)

`govcheck/bootstrap.py` also adopts GovCheck into an existing, non-empty repository without destroying anything:

    python3 govcheck/bootstrap.py inspect TARGET [--out report.json]
    python3 govcheck/bootstrap.py plan TARGET [--capabilities check,docs] [--out plan.json]
    python3 govcheck/bootstrap.py apply TARGET [--capabilities check,docs] [--plan plan.json] [--out result.json]
    python3 govcheck/bootstrap.py rollback TARGET [--out result.json]

- `inspect` reports the package identity (version label plus SHA-256 digest of the package tree), whether the target exists, is empty and is a git repository, which package parts are already present and which paths would conflict. It never mutates the target.
- `plan` produces a deterministic JSON plan of actions (`create`, `identical`, `conflict`) with no side effect; running it twice on an unchanged target yields byte-identical output.
- `apply` writes only `create` actions: existing files are never overwritten, conflicts are preserved and reported. Applying twice is idempotent (the second run creates nothing). With `--plan`, apply first verifies that the plan still matches the target and aborts with exit code 2 otherwise, so only reviewed changes are applied.
- The package identity is recorded in a package-owned marker, `.govcheck-bootstrap.json`, at the target root (version, digest, installed files with digests, preserved conflicts). `rollback` deletes exactly the installed files whose content still matches the recorded digest and then the marker; that is the documented rollback path. Upgrading means re-running `apply` with a newer package: user-modified files are never overwritten and appear as conflicts.
- `--capabilities` selects which package parts to install (`check`, `forge`, `decisions`, `docs`, `formal`, `readme`, `scripts`, `workflows`; default: all of them).

The legacy form `python3 govcheck/bootstrap.py TARGET_DIR` still initializes an empty repository and refuses non-empty targets. Unit tests live in `tests/test_govcheck_bootstrap.py`.

## Checking a repository (first executable slice)

`govcheck/check.py` is the first executable GovCheck command. It evaluates a fixed rule set on a repository tree and emits a deterministic, language-independent JSON report:

    python3 govcheck/check.py --tree . [--out report.json]
    python3 govcheck/check.py --tree . --base main --candidate HEAD

Each rule returns `pass`, `fail` or `unknown`. The overall result is `fail` if any rule fails, otherwise `unknown` if any rule is unknown, otherwise `pass` (fail-closed: `unknown` never counts as a success). The exit code is 0 only when the overall result is `pass`. The rules span the three assurance classes: decidable (license presence, bilingual decision pairs, manifest-declared package pairs, reference-catalogue integrity, mandatory sources on decisions and attestations, bootstrap-marker integrity), attested (independent review) and not verifiable offline (TLC evidence freshness). Unit tests live in `tests/test_govcheck_check.py`.

The `independent-review` rule does not trust JSON records committed inside the candidate tree or free-form reviewer names. Such a record cannot authenticate the final revision of the tree that contains it, and the name is not an authenticated principal identity. Until a detached DSSE attestation is verified by an explicitly configured trust-policy verifier, the rule remains `unknown`. See [Specification 0008](../docs/specifications/0008-interoperable-assurance-attestations.md).


### Recorded attestations (independent review)

In git mode (`--base/--candidate`), the `independent-review` rule becomes `pass` when a JSON record in `docs/attestations/*.json` carries `"decision": "accept"`, the exact full SHA of the candidate revision in `candidate_rev`, and a `reviewer` identity distinct from the candidate commit author. Otherwise the rule stays `unknown` (fail-closed).

### Mandatory sources (ADR 0007)

The `sources-present` rule (decidable) requires every non-guide `docs/decisions/*.md` to carry a `## References` (or `## Références`) section containing at least one source link: a reference-catalogue anchor (`docs/references.md#r-xx`) or an external URL. Every attestation record in `docs/attestations/*.json` must also carry a non-empty `"sources"` list of strings, listing the evidence the reviewer relied on. Guide files (`README*`, `TEMPLATE*`) are exempt. Without this, an agent could state a decision without any evidence; the rule makes "no source, no decision" enforceable offline.

### Bootstrap marker integrity

The `bootstrap-integrity` rule (decidable) checks the package-owned marker `.govcheck-bootstrap.json` written by `govcheck/bootstrap.py apply` at the target root. Without the marker the rule is not applicable (pass, not applicable). With the marker, it must be a JSON object with `"tool": "govcheck-bootstrap"`, a non-empty `"package_version"`, a `"package_digest"` that is a 64-character lowercase hex SHA-256, an `"installed"` list of `{path, sha256}` entries and a `"conflicts"` list of non-empty strings. Each installed path must be relative and safe (no absolute path, no backslash, no `.`/`..`/empty segment), and each installed file must still exist with exactly the recorded SHA-256 digest. Any schema violation, missing file or content drift fails the rule. The marker is a repository document, not a tamper-proof seal: it detects accidental drift, not a malicious editor.


## Forge adapter (govcheck/forge.py)

govcheck/forge.py is the forge-native adapter (Architecture 0034 of the GovCheck repository) with two roles: a **registry mirror** that projects the repository-canonical work portfolio onto forge issues, labels and comments, and **forge-side verification** that reads CI check runs and branch protection so a report can state whether a candidate revision is covered by shared, not-locally-falsifiable verifications. The forge verifies, it never authorizes: a green check is evidence, not authority. The check command stays offline, read-only and token-free and never calls the adapter.

    python3 govcheck/forge.py list-issues [--state open] [--labels a,b]
    python3 govcheck/forge.py get-issue --number N
    python3 govcheck/forge.py list-labels
    python3 govcheck/forge.py check-runs --ref REF
    python3 govcheck/forge.py branch-protection [--branch main]
    python3 govcheck/forge.py create-issue --title T [--body B] [--labels a,b] [--registry-id govcheck.work.slug]
    python3 govcheck/forge.py update-issue --number N [--title T] [--state open|closed]
    python3 govcheck/forge.py comment --number N --body B
    python3 govcheck/forge.py capabilities

Configuration comes from the environment only: GOVCHECK_FORGE (default github), GOVCHECK_FORGE_OWNER, GOVCHECK_FORGE_REPO, and the token GOVCHECK_FORGE_TOKEN (fallback GITHUB_TOKEN). Tokens are never written to disk, logs or reports, and error messages never carry them. Writes (create-issue, update-issue, comment) require a token and are explicit commands only; check never mutates the forge. The adapter is standard library only (GitHub REST v3 first) with an injectable transport, so unit tests run fully offline; failures are typed (not-found, unsupported, unavailable, stale, conflict, auth, malformed) and a partial failure is never reported as an atomic success. Registry ids (govcheck.work.<slug>) stay canonical; lossless round-trip tests are required before any live sync. Unit tests live in tests/test_govcheck_forge.py. The forge bootstrap capability installs forge.py alone.

## Local canonical journal (govcheck/journal.py)

The local journal is an embedded SQLite library/CLI; it starts no service or MCP server. It requires an explicit genesis and a local filesystem database path. WAL mode is same-host only and must not be placed on a network filesystem. Each append requires the exact expected head and an idempotency key.

Example bootstrap and verification:

    python3 govcheck/journal.py init --db .govcheck/journal.sqlite --scope-id repo:OWNER/REPOSITORY --authority-id principal:ROOT --authority-revision authority-r1 --governance-revision governance-r1
    python3 govcheck/journal.py head --db .govcheck/journal.sqlite --scope-id repo:OWNER/REPOSITORY
    python3 govcheck/journal.py verify --db .govcheck/journal.sqlite --scope-id repo:OWNER/REPOSITORY

Append uses required --expected-position and --expected-digest values returned by head, plus --event-id, --event-type, --payload-file, --idempotency-key and --actor-id. A stale head returns stale; reuse of an idempotency key with a different request returns conflict. If the response is lost after commit, retry with the same key and identical request to recover the original receipt.

The journal uses SHA-256 chaining and SQLite transactions with WAL and synchronous=FULL. These provide integrity/recovery properties, not actor authentication, authority proof, distributed consensus or resistance to a privileged database administrator. Exact rationals and decimals must be encoded as strings; floating-point JSON numbers are rejected by the canonical journal profile. The journal and attestation modules are independently installable through bootstrap capabilities journal and attestation.

## Detached DSSE signature verification (optional provider)

The package includes attestation_verify.py as an optional Ed25519 verifier. It delegates signature verification to an OpenSSL executable whose absolute path and SHA-256 are pinned in an operator-managed trust policy. The trust-policy file itself is pinned by a SHA-256 supplied out-of-band. The trust policy and public keys must be outside the candidate tree.

Example (replace the digest and paths with operator-managed values):

    python3 -m govcheck.attestation_verify verify --envelope evidence/assurance.dsse.json --trust-policy /etc/govcheck/trust-policy.json --trust-policy-sha256 TRUST_POLICY_SHA256 --candidate-root . --required-role verifier --candidate-revision CANDIDATE_REV --governance-revision GOVERNANCE_REV --scope-id repo:OWNER/REPOSITORY

The verifier returns verified, invalid or unknown. Unknown key IDs, unavailable OpenSSL, missing trust policy or unavailable trust data never become PASS. Key validity is checked against the current system clock; there is no trusted timestamp. A principal/role mapping authenticates key possession under the configured policy, not a real-world person's identity or independence. Synthetic test keys prove only the verification mechanism. This optional provider does not make independent review available when no second contributor exists.

Install the capability through bootstrap as attestation-verify; it includes the structural attestation module and the trust-policy/statement schemas.


## VCS-native provenance records

The `govcheck.vcs_provenance` module builds typed `govcheck.vcs-provenance/v1` payloads for Git and Pijul. Git commit OIDs/full refs remain native to Git; Pijul channel hashes and change hashes remain opaque native identities. Content digests support exact snapshot binding but do not claim cross-VCS semantic equivalence. The JSON Schema is catalogued in `formal/artifacts.json` and the package formal catalogue.


The `govcheck.pijul_journal` module can append local Pijul channel-state or push-attempt provenance to the canonical journal. It records observation only—not remote acceptance or publication—and keeps the journal outside the Pijul working tree.


CLI for a trusted adapter-produced record: `python -m govcheck.pijul_journal --provenance-json /path/outside/worktree/record.json --observation-kind channel-state-observed`. It appends a local observation and prints the durable receipt; it does not collect native hashes or verify a remote push itself.


Optional authenticated receipt export: `python -m govcheck.journal_attestation` signs a selected verified journal event/receipt as a DSSE in-toto Statement using an operator-pinned OpenSSL executable and externally managed Ed25519 key. The envelope is self-verified against the pinned trust policy before writing. GovCheck does not generate or manage keys.


## Optional RDF/OWL reasoning adapter

GovCheck can invoke Open Ontologies through the optional local adapter:

    python3 -m govcheck.open_ontologies path/to/ontology.ttl --profile owl-rl --out evaluation.json

The adapter requires the Open Ontologies 2.1.0 CLI and a separately installed Lean certificate checker (configure with OPEN_ONTOLOGIES and OO_CERT). Both Linux x86_64 executables are pinned by the upstream release SHA-256 digests; the v2.1.0 `oo-cert` asset is Linux-only, so other platforms require a separately obtained/built checker, explicit digest overrides and their own live validation. The live integration workflow verifies the published assets and exercises a real certificate acceptance/refusal path. It emits pass only when the engine reports a complete certificate scope and the independent checker accepts the derivation. Missing tools, version mismatch, incomplete scope and malformed results remain unknown (exit 2); explicit checker refusal is fail (exit 1). A pass is evidence of derivability under the selected rule profile only; it is not ontology validation, semantic justification, or governance authorization. See [Architecture 0040](../docs/architecture/0040-open-ontologies-reasoning-adapter.md) and the [evaluation-record schema](formal/schemas/open-ontologies-evaluation-v1.schema.json).
