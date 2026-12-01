# Reachability witness: legacy governance authority boundary

**Status:** bounded executable witness; demonstrates a reachable incompatibility with the current GovernanceApplicability abstraction, not a proof about implementation.  
**Date:** 2026-12-01  
**Model:** [R-273](../references.md#r-273).

## 1. Existing component constraint

The current `GovCheckGovernanceApplicability` model initializes `currentAuthority = RootPrincipal` and has no transition that changes `currentAuthority`. Its `Authorize` action requires `actor = currentAuthority`. Governance decision records also lack an authority-revision field.

The integrated authority/governance model permits authority succession and binds a decision to the successor principal and revision.

## 2. Deterministic witness

The witness specification forces this finite sequence:

1. root authority amends the authority to `bob` at revision `authority1`;
2. evaluate candidate `candidate0` under `governance0`, proposing `governance1`;
3. `bob` authorizes decision `decision0`;
4. publish `governance1` under `bob`.

Weak fairness of the witness transition prevents the trace from stuttering forever before the prescribed steps. TLC checks the temporal reachability property `LegacyGovernanceAuthorityMismatchReachable`.

The reachable state has the current authority, decision actor and published governance authority equal to `bob`, while the existing component's fixed authority remains `RootPrincipal` (`alice`). Therefore this behavior cannot be simulated by the existing GovernanceApplicability `Authorize` transition without extending that component's authority state/transition relation.

## 3. Design consequence

Do not claim that the current GovernanceApplicability model refines the integrated authority/governance model, or vice versa, across authority succession. The component needs an explicit authority-succession extension, decision-time authority revision binding, and a cancellation/re-authorization path for pending decisions invalidated by succession.

## 4. Limits

This is a finite, deterministic reachability witness using the integrated candidate model. It does not modify or invalidate the standalone GovernanceApplicability model; that model remains a valid abstraction under its fixed-root-authority assumptions. The witness only establishes that those assumptions do not cover the successor-authority behavior introduced by the integration candidate.

Catalogue entry: [R-273](../references.md#r-273). [French version](governance-applicability-authority-boundary-2026-12-01.fr.md).
