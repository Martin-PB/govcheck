import GovCheckCoherence.Mapping

/-!
Non-normative candidate encodings for instance-level partial semantic mappings.

This file is intentionally not imported by the production coherence root. It
compiles as an isolated research module from the pinned Lean workflow. It does
not alter the current Prop-indexed SemanticBridge or select a normative
contract for GovCheck.
-/

namespace GovCheck.Coherence.Reproductions

open GovCheck.Coherence

/-- A mapping whose source domain is indexed by actual source instances. -/
structure TypeIndexedPartialMapping (SourceInstance TargetInstance : Type) where
  domain : SourceInstance → Prop
  map : SourceInstance → TargetInstance
  targetPredicate : TargetInstance → Prop
  soundOnDomain : ∀ source, domain source → targetPredicate (map source)

/-- Option B: keep a non-empty-domain witness directly with the mapping. -/
structure WitnessedPartialMapping (SourceInstance TargetInstance : Type) where
  mapping : TypeIndexedPartialMapping SourceInstance TargetInstance
  inhabitedDomain : ∃ source, mapping.domain source

/-- Exact source/target/profile binding for a separately issued coverage claim. -/
structure MappingRevisionBinding where
  sourceModel : ArtifactRef
  targetModel : ArtifactRef
  profileIdentity : String
  profileRevision : String

/-- Option C: an independently typed, revision-bound claim that a mapping's
    domain is inhabited. The constructor itself requires a concrete witness. -/
structure CoverageClaim
    {SourceInstance TargetInstance : Type}
    (mapping : TypeIndexedPartialMapping SourceInstance TargetInstance) where
  revisionBinding : MappingRevisionBinding
  inhabitedDomain : ∃ source, mapping.domain source

/-- An operative partial mapping requires a separate active coverage claim.
    Candidate/unknown/conflict/stale proposals are not instances of this type. -/
structure OperativePartialMapping (SourceInstance TargetInstance : Type) where
  mapping : TypeIndexedPartialMapping SourceInstance TargetInstance
  coverage : CoverageClaim mapping

/-- Non-operative proposals retain uncertainty without pretending to satisfy
    the inhabited-domain obligation. -/
inductive NonOperativeMappingStatus
  | proposed
  | approximate
  | traceabilityOnly
  | unsupported
  | unknown
  | conflict
  | stale
  | revoked
  deriving DecidableEq, Repr

structure NonOperativeMappingProposal where
  status : NonOperativeMappingStatus
  description : String
  limitations : List String

/-- The instance-indexed carrier can select one source instance but not another. -/
def boolInstanceMapping : TypeIndexedPartialMapping Bool Bool where
  domain := fun source => source = true
  map := fun source => source
  targetPredicate := fun target => target = true
  soundOnDomain := by
    intro source sourceInDomain
    exact sourceInDomain

theorem bool_domain_distinguishes_instances :
    boolInstanceMapping.domain true ∧ ¬ boolInstanceMapping.domain false := by
  constructor <;> simp [boolInstanceMapping]

/-- A Type-indexed mapping can still be empty; the carrier alone is insufficient. -/
def emptyBoolMapping : TypeIndexedPartialMapping Bool Bool where
  domain := fun _ => False
  map := fun source => source
  targetPredicate := fun _ => True
  soundOnDomain := by
    intro _ _
    exact True.intro

theorem empty_domain_cannot_have_coverage_claim
    {SourceInstance TargetInstance : Type}
    (mapping : TypeIndexedPartialMapping SourceInstance TargetInstance)
    (empty : ∀ source, ¬ mapping.domain source) :
    ¬ Nonempty (CoverageClaim mapping) := by
  intro claimExists
  rcases claimExists with ⟨claim⟩
  rcases claim.inhabitedDomain with ⟨source, sourceInDomain⟩
  exact empty source sourceInDomain

theorem empty_mapping_cannot_have_coverage_claim :
    ¬ Nonempty (CoverageClaim emptyBoolMapping) :=
  empty_domain_cannot_have_coverage_claim emptyBoolMapping (by
    intro source
    simp [emptyBoolMapping])

theorem empty_mapping_cannot_be_operative :
    ¬ Nonempty { operative : OperativePartialMapping Bool Bool //
      operative.mapping = emptyBoolMapping } := by
  intro operativeExists
  rcases operativeExists with ⟨operative, mappingIsEmpty⟩
  exact empty_mapping_cannot_have_coverage_claim ⟨mappingIsEmpty ▸ operative.coverage⟩

theorem witnessed_mapping_has_covered_source
    {SourceInstance TargetInstance : Type}
    (mapping : WitnessedPartialMapping SourceInstance TargetInstance) :
    ∃ source, mapping.mapping.domain source :=
  mapping.inhabitedDomain

theorem operative_mapping_has_covered_source
    {SourceInstance TargetInstance : Type}
    (mapping : OperativePartialMapping SourceInstance TargetInstance) :
    ∃ source, mapping.mapping.domain source :=
  mapping.coverage.inhabitedDomain

def emptyDomainUnknownProposal : NonOperativeMappingProposal where
  status := .unknown
  description := "No source instance is currently covered."
  limitations := ["Not an operative semantic bridge.", "Coverage must be established separately."]

end GovCheck.Coherence.Reproductions
