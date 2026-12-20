# GitHub acceptance-boundary audit — 2026-12-20

**Status:** read-only inspection and a reproducible snapshot auditor. This is not a production enforcement claim and does not modify repository settings.

## Observed configuration

Repository: `Martin-PB/govcheck`; default branch: `main`; observed main head: `e992c3e71c7d8323b4ea1a474f47adbcb31a81f4`.

The active repository ruleset **Protection Main** (ID `28251664`) applies to `~DEFAULT_BRANCH`. Its returned configuration contains:

- deletion and non-fast-forward restrictions;
- a pull-request rule;
- `required_approving_review_count: 0`;
- `require_code_owner_review: false`;
- `require_extra_approval_for_unattributed_changes: true`;
- a required-status-checks rule with an empty `required_status_checks` array;
- no bypass actors (`current_user_can_bypass: never`).

The extra-approval rule is not a minimum independent-review requirement. The ruleset therefore requires a PR but, by itself, does not require an independent approval or any named status check.

The branch-protection endpoint `GET /repos/Martin-PB/govcheck/branches/main/protection` returned HTTP 403, `Resource not accessible by integration`. This is **unavailable evidence**, not an empty branch-protection configuration. The complete effective policy cannot be established from the current connector permission.

The latest observed authenticated-receipt workflow run on PR #288 was run `47519390049`, conclusion `startup_failure`, with zero jobs. This is a workflow-platform startup failure before a job existed; it is not evidence that the verifier rejected a receipt, and it does not make the check required.

## Implementation

`scripts/audit-github-acceptance-boundary.py` consumes saved JSON snapshots from read-only GitHub API calls. It reports applicable active rulesets, PR requirements, approval counts, code-owner review, required status-check names and bypass actors. Branch protection is reported independently as `inspected`, `unavailable` or `not-supplied`; absence of a snapshot is never interpreted as an empty policy.

The auditor also preserves each applicable ruleset’s `current_user_can_bypass` value separately from its configured `bypass_actors`. This is caller-relative API evidence: a missing field remains explicitly marked as absent, and the report does not infer a bypass capability from an empty actor list.\n\nThe report also keeps workflow execution separate from repository policy. A green workflow is not a required check unless the effective ruleset/branch-protection configuration names it.

## Reproduction

```sh
gh api repos/Martin-PB/govcheck > /tmp/govcheck-repository.json
gh api repos/Martin-PB/govcheck/rulesets > /tmp/govcheck-rulesets.json
# If permitted:
gh api repos/Martin-PB/govcheck/branches/main/protection > /tmp/govcheck-branch-protection.json

python3 scripts/audit-github-acceptance-boundary.py \
  --repository /tmp/govcheck-repository.json \
  --rulesets /tmp/govcheck-rulesets.json \
  --branch-protection-error "403 Resource not accessible by integration" \
  --pretty
```

If the branch-protection request succeeds, pass `--branch-protection` instead of `--branch-protection-error`. Do not pass both.

Run focused tests with:

```sh
python3 -m unittest tests/test_audit_github_acceptance_boundary.py
```

## Remaining acceptance-boundary work

1. Obtain authorized read access to the branch-protection endpoint and capture its actual response.
2. Determine whether the owner intends independent approval and exact required checks to be enforced by the ruleset. No settings are changed by this implementation.
3. Diagnose the Actions `startup_failure` at the platform boundary; do not infer a workflow-code defect from a zero-job run.
4. Demonstrate a real rejected protected-ref update in a controlled test repository, including stale, missing, failed and successful decisions.
5. Keep fork handling, exact head/base binding, receipt authentication, bypass behavior and invalidation on candidate changes as separate tested obligations.

The audit is evidence gathering only. It does not satisfy issue #45's real-refusal or deployment criteria.