# Source-identification findings for historical issues #64–#66

**Status:** source-grounded research snapshot, 2026-11-29. **French:** [résultats d'identification des sources](source-identification-issues-64-66-2026-11-29.fr.md).

The source archive is `Évaluer l’intégration des dépôts.pdf` (224 pages). It is a historical conversation/documentation compilation, not a primary source for the products or concepts it mentions.

## Issue #64 — Agent Package Manager / Microsoft APM

**PDF location:** page 174, section C, “Agent Package Manager : gouverner les instructions et les dépendances des agents”.

The passage explicitly names **Microsoft Agent Package Manager** and describes versioned dependencies for agent instructions, skills and MCP servers. The PDF's visible link text is truncated (`microsoft.githu…`), so the archive alone does not provide a complete URL.

**Identity status: confirmed.** The current official project is [`microsoft/apm`](https://github.com/microsoft/apm), with official documentation at [microsoft.github.io/apm](https://microsoft.github.io/apm/). Its project description identifies it as APM / Agent Package Manager and documents manifests, lockfiles, dependency installation and policy. This is a strong name-and-function match to the archived passage; it is catalogued as [R-246](../references.md#r-246).

**GovCheck disposition:** decision-informing candidate for distribution/reproducibility of agent-facing context. Not adopted as the normative governance authority, and not treated as proof that instruction semantics are correct or that all harness actions are controlled.

## Issue #65 — EPIC

**PDF search:** no occurrence of `EPIC` was found in the searchable text of the 224-page archive.

**Prior conversation provenance:** the earlier GovCheck discussion records only the phrase **“décision EPIC”** in a DMN/PEAK reflection (2026-11-07). No expansion, project/product URL, primary source or screenshot was supplied. This mention is outside the identified PDF passage and is not enough to disambiguate the acronym.

**Identity status: unknown.** Do not expand EPIC by plausibility and do not add a catalogue entry. The missing provenance question remains: which project, source or artifact was meant?

## Issue #66 — Tarski

**PDF locations:**
- Page 143: the archived discussion mentions “Tarski, Lean” as possible existing verification tools while rejecting a chain of verifiers that would verify GovCheck.
- Page 146, section “Et Tarski ?”: the text explicitly says not to choose Tarski without identifying the project or tool.

The passage does **not** establish that the name means Alfred Tarski, nor does it identify a specific software package or formal system.

A primary-source check shows distinct Tarski-named projects, including:
- [Tarski AI Planning Modeling Framework (R-247)](../references.md#r-247), a Python framework for planning representations such as PDDL/FSTRIPS/RDDL;
- [Tarski's World (R-248)](../references.md#r-248), an educational tool for first-order-logic semantics;
- [Tarski semi-algebraic formula system (R-249)](../references.md#r-249).

None is established as the intended verifier in the archived conversation. The first is a planning framework, the second an educational semantics tool, and the third a symbolic computation system; none should be silently substituted for the unknown referent.

**Identity status: unknown.** Preserve the page-level provenance, but do not claim Alfred Tarski, select a Tarski project, or add a reference to GovCheck's catalogue until the intended source is identified.

## Outcome

- #64: identity confirmed; official source added as [R-246](../references.md#r-246), with explicit use and limits.
- #65: unknown retained; no expansion or catalogue entry.
- #66: unknown retained; pages 143/146 recorded; no project or catalogue entry adopted.

The latter two issues remain open for provenance clarification. These findings do not authorize a new dependency or change GovCheck's formal-verification architecture.
