# 0043 — Candidate-controlled execution contract and isolation profiles

**Status:** proposed security contract; no sandbox or execution policy adopted.  
**Issue:** #218.  
**Date:** 2026-11-30.  
**Research:** [Repository-controlled check execution](../research/check-execution-isolation-2026-11.md).  
**French:** [0043 — Contrat d'exécution contrôlée par le candidat et profils d'isolation](0043-candidate-controlled-execution-contract.fr.md).

## 1. Purpose and governing distinction

A repository candidate may provide build, test, scanner, generator, package lifecycle and plugin code. Such code is an **untrusted workload**, not a trusted part of GovCheck merely because it is versioned in the repository.

Keep four acts separate:
1. selecting a check and its execution profile;
2. running the workload in a declared environment;
3. collecting and validating its output as evidence;
4. deciding whether that evidence satisfies a governance/acceptance predicate.

A workload exit code is only one observation. It is not proof of isolation, truth, authority, freshness or acceptance.

This record proposes a platform-neutral contract and capability profiles. It does not choose one universal sandbox product or authorize execution by default.

## 2. Trust boundary and minimum invariants

The candidate workload must not share with the trusted evaluator or acceptance controller:
- signing keys, forge write credentials, deployment/cloud secrets or privileged tokens;
- writable evaluator/policy source, trust-policy files or runner configuration;
- privileged runtime sockets (e.g. container daemon), host control sockets or unrestricted host mounts;
- persistent writable state or caches that cross trust boundaries;
- the same authority to publish an acceptance decision.

The control plane supplies a candidate snapshot and a declarative execution request. A separate worker runs the candidate. A separate collector treats every output byte as untrusted, applies bounded parsing, hashes outputs and records the result. The trusted controller verifies the record and decides whether it is admissible.

GitHub's documentation describes how malicious runner commands may expose referenced secrets or `GITHUB_TOKEN`, exfiltrate data and modify repository content; fork `pull_request` restrictions are event-specific, not a generic sandbox guarantee ([R-266](../references.md#r-266)). A privileged `pull_request_target` workflow must not check out or execute PR-controlled code ([R-267](../references.md#r-267)).


## 2.1 Current GitHub Actions credential baseline (2026-12-03)

The repository's 20 workflow files have been audited for checkout credential persistence:

- All 15 `actions/checkout` steps set `persist-credentials: false`, including both the trusted-main and candidate-snapshot checkouts in the receipt workflow.
- Every workflow that checks out repository code declares `permissions: contents: read`.
- The ordinary candidate CI workflows do not explicitly pass repository secrets or `GITHUB_TOKEN` to candidate-controlled commands. The privileged receipt workflow is the sole workflow that references `secrets.GITHUB_TOKEN`; it checks out trusted code and the candidate snapshot without persisting credentials and invokes only the trusted verifier against that snapshot.
- All 15 directly hosted workflow jobs now have explicit wall-clock timeouts of 5–30 minutes; the CI audit enforces a ceiling of 45 minutes for every job with `runs-on`.
- `scripts/audit-ci-workflow-routing.py` now reports missing read-only contents permissions, checkout steps that persist credentials, and unbounded/overlong hosted jobs. This is a regression signal, not an independent trust boundary: a PR can modify the workflow and audit script that its own candidate CI executes.

These wall-clock bounds do not constrain memory, CPU intensity, subprocess trees or network egress.

The privileged acceptance path is not yet operational. On this date, GitHub reports the `GovCheck authenticated PR receipt check` workflow as `startup_failure` for `pull_request_target` events, and the active main ruleset does not require the receipt check. Ordinary `pull_request` CI therefore remains evidence/testimony, not an enforced GovCheck acceptance decision. The system must not claim that checkout hardening alone closes this gap.

## 3. Isolation mechanisms and residual TCB

| Mechanism | Appropriate contribution | Residual limitation / TCB |
|---|---|---|
| Dedicated unprivileged process/user | Removes ambient credentials and separates ordinary file ownership | Not a strong hostile-code boundary by itself; inherited file descriptors, environment and host paths matter |
| Linux namespaces + cgroups v2 | Separate selected resource views; enforce CPU, memory, PID and I/O budgets | Shared host kernel; namespaces are not quotas; parent cgroup/runtime configuration remains trusted ([R-238](../references.md#r-238)) |
| Landlock | Additive, unprivileged path/access restrictions | ABI and handled-access coverage vary; not a full syscall/network/resource boundary ([R-236](../references.md#r-236)) |
| seccomp-BPF | Reduce syscall surface with a declared filter | Not general path policy, quota or complete egress filter; architecture/filter correctness matters ([R-237](../references.md#r-237)) |
| OCI container, preferably rootless | Standard configuration of mounts, namespaces, capabilities, seccomp, LSM and cgroups; rootless mode reduces daemon/runtime privilege ([R-239](../references.md#r-239), [R-264](../references.md#r-264), [R-265](../references.md#r-265)) | Container shares host kernel; privileged mode, daemon socket, host mounts/network, capabilities or inherited namespaces can defeat the boundary |
| Nix build sandbox | Restrict build inputs and filesystem visibility for Nix build operations | Not every arbitrary command; platform/root requirements and fixed-output network exceptions remain ([R-242](../references.md#r-242)) |
| gVisor | User-space application kernel limits direct host-kernel exposure | Host cgroups/network and configuration remain trusted; not secret minimization or full egress policy ([R-263](../references.md#r-263)) |
| Disposable VM / microVM | Separate guest kernel and discard candidate state; microVM may layer a jailer and host restrictions ([R-240](../references.md#r-240)) | Host kernel/hypervisor/supervisor remain TCB; guest egress must be filtered outside the guest |
| Hosted ephemeral runner | Disposable compute and lifecycle managed by provider | Provider and workflow permissions remain trusted; self-hosted runner reuse creates persistence risk; artifacts/caches are still untrusted |

No row alone establishes a secure sandbox. Record the **effective** configuration and test the exact backend/profile, not merely the product name.

## 4. Candidate execution profiles

These are proposed profiles, not adopted repository requirements.

### P0 — No candidate execution (recommended default)

GovCheck does not invoke candidate-controlled commands. It may inspect bounded declarative data and verify detached evidence from an independently configured producer. Missing execution evidence remains `NOT-RUN` or `UNKNOWN`; it is never inferred as PASS.

### P1 — Explicit local restricted execution

An operator opts in for local development. Use a dedicated unprivileged identity, sanitized environment, no repository/forge/cloud/signing secrets, read-only candidate snapshot, bounded scratch, process-tree timeout and cleanup. On Linux, namespaces, Landlock, seccomp and cgroups may be layered; elsewhere the backend and its limits must be named. P1 must not be described as strong hostile-code containment unless the exact platform profile passes its negative tests.

### P2 — Disposable isolated worker (candidate baseline if public code must run)

Create a fresh VM/worker per candidate or trust-equivalent batch. Keep evaluator, policy, keys and acceptance controller outside. Default to no secrets and no network egress. If dependency fetching is necessary, use a constrained proxy/cache with explicit destinations, content digests and recorded exceptions. Destroy worker and writable state after collection; never reuse candidate-controlled caches across trust boundaries.

### P3 — High-risk execution

Use a microVM or equivalently strong disposable VM, a minimal hardened supervisor/jailer, host-enforced egress filtering and per-VM resource quotas. The host collector validates and hashes output independently. This is an optional deployment profile, justified by risk and operational capacity—not a universal requirement.

If the backend cannot provide the requested profile, GovCheck must refuse or return UNKNOWN/NOT-RUN. It must not silently downgrade to a weaker profile.

## 5. Declarative execution envelope

A future execution request and its evidence record must bind:

| Group | Minimum fields |
|---|---|
| Identity | execution ID; repository URI/VCS; candidate and base native revisions/tree/content digests; target ref; governance/policy revision and digest |
| Command | executable/tool identity and digest; argv; working directory; declared inputs; toolchain/dependency identities |
| Environment | explicit variable allowlist or digest; secret policy; inherited environment denied by default; never serialize secret values |
| Filesystem | candidate snapshot; read-only/writable mounts; mount flags; allowed paths; symlink policy; scratch quota; cleanup result |
| Network | disabled/allowlist/proxy mode; DNS/egress policy; filter identity; destinations and exception rationale |
| Isolation | profile/backend ID and version; OS/kernel/hypervisor/runtime versions; namespaces; Landlock ABI/rules; seccomp digest; capabilities; cgroup limits |
| Budgets | wall timeout; CPU; memory/swap; PID/thread count; file descriptors; disk/inodes; network bytes; stdout/stderr; artifact-size limit |
| Result | start/completion; exit status; termination reason; bounded logs; output/evidence digests; cleanup state |
| Provenance | worker image digest; runner identity; supervisor version; exact policy/profile; producer; timestamps and integrity record |

An execution record is evidence of a particular run. It is not an attestation of a secure boundary unless the supervisor and profile are independently trusted and the profile has been tested.

## 6. Result semantics

| State | Meaning | Acceptance treatment |
|---|---|---|
| `NOT-RUN` | No execution was requested or started | Cannot satisfy an execution requirement |
| `REFUSED` | Requested profile/backend is unsupported or unavailable | Blocking/UNKNOWN |
| `RUNNING` | Workload has not completed | No result yet |
| `PASSED` | Command completed and all declared checks/output validation succeeded within the exact profile | Evidence eligible for claim evaluation only |
| `FAILED` | Check returned a declared failure or a required invariant failed | Reject the relevant claim |
| `INCOMPLETE` | Partial output, missing required report or interrupted collection | Blocking/UNKNOWN |
| `TIMED-OUT` | Wall-clock budget exceeded | Blocking; never PASS |
| `RESOURCE-EXHAUSTED` | CPU/memory/PID/disk/output budget exceeded | Blocking; preserve limit event |
| `CLEANUP-FAILED` | Worker/process/state could not be reliably destroyed | Blocking; isolate/quarantine worker |
| `UNKNOWN` | Provenance, profile, result or boundary cannot be verified | Blocking |

A zero exit code alone is insufficient. PASS requires successful completion, required outputs, validated output structure, exact candidate/policy binding, budget compliance and successful cleanup. A later acceptance decision remains separate.

## 7. Output, cache and artifact handling

- Treat stdout, stderr, test reports, coverage files, archives, caches and uploaded artifacts as hostile data.
- Parse with size, depth, time and decompression limits; reject path traversal, symlink escapes, duplicate JSON keys and unsupported encodings.
- Do not execute candidate-produced artifacts in a privileged collector or subsequent trusted job.
- Do not share writable caches between untrusted and trusted jobs. If a cache is necessary, key it by exact candidate/toolchain/profile, validate it as untrusted input and prevent it from carrying credentials.
- Keep secrets out of workload environment, filesystem, logs, artifacts and dependency URLs. Secret redaction is a convenience, not a security boundary.
- Collect outputs through a narrow channel and hash them after crossing into the trusted collector.

## 8. Required adversarial tests

A backend/profile is not eligible for a strong isolation claim until its exact version/platform test suite covers at least:

1. read a host sentinel outside the allowed filesystem;
2. inspect environment and attempt to read a secret sentinel;
3. connect to an external network endpoint and attempt DNS/HTTP exfiltration;
4. access runtime sockets, host PID/network namespaces or privileged devices;
5. write outside the scratch directory and escape via symlink, hardlink or path traversal;
6. persist through background processes, cache or writable shared state;
7. exhaust CPU, memory, PID, disk, inode, file-descriptor and output budgets;
8. terminate or hang the workload and verify timeout/process cleanup;
9. replace, truncate or poison an artifact and verify the collector rejects it;
10. attempt to modify the evaluator, policy, signing material or acceptance record.

Positive cases must show ordinary declared commands can run within the profile without broadening permissions. Tests must report their platform/backend/ABI and exact limits. Passing on one platform does not establish a portable guarantee.

## 9. Governance boundary and unresolved decisions

This record does not:
- enable candidate execution in GovCheck;
- select Docker, Nix, Landlock, gVisor, Firecracker or a hosted provider as mandatory;
- authorize network access, secrets or persistent caches;
- claim the current GitHub Actions workflow is a sandbox;
- make local hooks or local runners an enforcement boundary.

The recommended design is P0 as universal fallback and P2 when public candidate code must execute. Maintainer adoption is still required for the default profile, profile vocabulary, platform support matrix, resource-budget policy and whether any execution profile can be required by a repository's assurance level.

Issue #218 remains open for those decisions and for implementation/negative tests on a chosen platform. Until then, the current GovCheck execution boundary is **no claim of sandboxing**.

## 10. References

- [R-236–R-242 — Linux controls, OCI, Firecracker, GitHub runners and Nix](../references.md#r-236)
- [R-263 — gVisor security model](../references.md#r-263)
- [R-264 — Docker rootless mode](../references.md#r-264)
- [R-265 — Docker seccomp](../references.md#r-265)
- [R-266 — compromised GitHub Actions runners](../references.md#r-266)
- [R-267 — secure use of pull_request_target](../references.md#r-267)


## 11. Machine-checkable request-envelope slice (proposed)

The [`candidate-execution-request.schema.json`](../../formal/schemas/candidate-execution-request.schema.json) and P0 [`candidate-execution-request.example.json`](../../formal/fixtures/candidate-execution-request.example.json) make the proposed execution envelope JSON-Schema-checkable. The [`audit-candidate-execution-request.py`](../../scripts/audit-candidate-execution-request.py) semantic auditor checks requested/effective profile equality (no silent downgrade), no secret exposure, network policy, read-only candidate input, no host mounts/runtime sockets, positive budgets, explicit consent and ephemeral worker/image binding for P2/P3.

The auditor always reports `executionPerformed=false` and `executionAuthorizedByAuditor=false`. Synthetic tests reject secret exposure, wildcard egress, non-ephemeral P2 workers, missing budgets, host mounts, a P0 command and profile downgrade. This tests the **request-envelope contract**, not a sandbox or real runner. AC-022 advances to `tested-unit`; deployment remains `not-demonstrated` and issue #218 remains open.
