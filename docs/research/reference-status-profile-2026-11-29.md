# Candidate reference-status profile

**Status:** research proposal for issue #74; not an adopted catalogue schema and not a status assignment to the current 187 references. **French:** [profil candidat de statut des références](reference-status-profile-2026-11-29.fr.md).

## 1. Problem and non-goal

A catalogue entry's existence, source type, citation count, or use in a document does not establish that GovCheck adopts the source. The catalogue currently provides provenance, intended use and limits, but does not yet carry a machine-readable lifecycle status for each entry.

This proposal defines a status record separate from:
- the source's own normative status in its originating domain;
- GovCheck adoption of a specific rule or commitment;
- implementation status of a capability;
- assurance status of a claim or artifact.

It does **not** assign statuses to existing catalogue entries or change any normative commitment. The examples below are illustrative candidate records only.

## 2. Proposed status vocabulary

| Status | Meaning | Minimum guard |
|---|---|---|
| `normative-for-commitment` | A specific GovCheck commitment explicitly relies on a defined source clause/version. | Requires an adopted decision, commitment identity, scope, source revision and effective event. Never global or inferred from citation. |
| `decision-informing` | Source is consulted to inform research or a decision; it is not itself adopted. | Rationale and traceable catalogue/source provenance. |
| `candidate` | Source or interpretation is under evaluation for a stated question/profile. | Candidate context and explicit non-operative boundary. |
| `rejected` | A proposed use/adoption was considered and rejected. | Rejection decision/event and rationale; retain source and history. |
| `historical-withdrawn` | Entry is retained for provenance but no longer current for the stated use. | Withdrawal event, prior status and successor references (which may be empty); never delete the historical identity. |

The status applies to the **GovCheck use of the reference**, not to the source publication as a whole. A source may be decision-informing for one question and candidate for another; if that distinction matters, create separate scoped status records rather than overwrite history.

## 3. Record shape and transitions

The candidate JSON Schema is [reference-status-record-v1.schema.json](../schemas/reference-status-record-v1.schema.json). A record binds:
- stable `referenceId` and status rationale;
- exact catalogue revision/path/anchor and source version when known;
- recorder, event identity and event revision;
- an append-only status history.

Status-specific fields are required conditionally:
- normative status: adopted decision, commitment, scope and effective event;
- candidate status: evaluation context;
- rejected status: rejection decision;
- withdrawn status: withdrawal event, prior status and retained successor relation.

Proposed transition rule: status changes append a history item bound to an authorized event; they do not edit or erase prior status. A transition to `normative-for-commitment` is permitted only after the referenced commitment decision is adopted by the current GovCheck authority. This profile does not decide which transitions are allowed in every future governance regime.

## 4. Catalogue reconciliation

A future deterministic validator should require:
1. one status record for every catalogue ID, and no unknown IDs;
2. the EN/FR catalogues to contain the same IDs and anchors;
3. every record's catalogue revision and entry anchor to resolve;
4. every backlink to resolve to a document that actually cites the entry;
5. status-specific fields and history to validate;
6. withdrawn/rejected records to remain discoverable, with successor links where known;
7. a normative record to resolve to an adopted decision and a specific commitment/scope.

A citation is not a status transition. Removing a citation does not justify deleting a reference or changing it to rejected/withdrawn. Conversely, an entry may be decision-informing even when only a small number of documents cite it.

## 5. Example records

[The machine-readable examples](reference-status-examples-2026-11-29.json) illustrate two source entries as decision-informing. They do not assign canonical statuses; the registry is explicitly marked candidate and is pinned to the catalogue snapshot used when prepared.

## 6. Residual work

- Review/adopt the status vocabulary and record schema through the applicable authority.
- Classify each current reference individually; do not bulk-assign a status by inference.
- Add a complete status registry and deterministic EN/FR/catalogue/backlink validator.
- Define authorized status-transition events and how status history is reconciled with the canonical journal.
- Preserve the distinction between source provenance, GovCheck adoption, implementation and assurance.

The validator now runs in the report-only GovCheck workflow against the example-only subset, so schema and snapshot drift fail that CI job. It does not enforce reference status policy. Until the full registry and authorized transition events exist, the current catalogue remains the source bibliography; this candidate profile is not an enforcement rule.
