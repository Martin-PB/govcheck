import GovCheckCoherence.Mapping

namespace GovCheck.Coherence.Reproductions

/--
Non-normative reproduction of the representation boundary tracked by #210.

SemanticBridge currently indexes source and target by propositions (Prop).
Consequently, a domain predicate on a source proposition cannot distinguish
its proof terms: proof irrelevance makes every two proofs of that proposition
equal. This means the present interface cannot represent arbitrary distinct
source-instance subsets by inspecting proposition proofs.
-/
theorem proposition_domain_is_proof_irrelevant
    {source : Prop}
    (domain : source → Prop)
    (left right : source) :
    domain left = domain right :=
  congrArg domain (Subsingleton.elim left right)

/-- If a proposition-indexed domain is inhabited, it covers every proof of
    that proposition. This is a property of the current Prop-indexed encoding,
    not a general statement about domains over instance types. -/
theorem inhabited_proposition_domain_covers_all_proofs
    {source : Prop}
    (domain : source → Prop)
    (witness : source)
    (covered : domain witness) :
    ∀ sourceProof : source, domain sourceProof := by
  intro sourceProof
  exact Eq.mp
    (proposition_domain_is_proof_irrelevant domain witness sourceProof)
    covered

/-- The domain formula used when composing two partial bridges. -/
def composedPartialDomain
    {source middle : Prop}
    (firstDomain : source → Prop)
    (secondDomain : middle → Prop)
    (firstMap : ∀ sourceProof, firstDomain sourceProof → middle) :
    source → Prop :=
  fun sourceProof =>
    ∃ firstDomainProof : firstDomain sourceProof,
      secondDomain (firstMap sourceProof firstDomainProof)

/--
Under the current Prop-indexed encoding, if both input domains are inhabited
and the first mapping is defined on a source witness, the composed domain is
also inhabited. The encoding therefore cannot express the disjoint
instance-domain scenario discussed in the design analysis: source instances
need a Type-valued carrier (or a separate typed coverage object).
-/
theorem composed_proposition_domain_is_inhabited
    {source middle : Prop}
    (firstDomain : source → Prop)
    (secondDomain : middle → Prop)
    (firstMap : ∀ sourceProof, firstDomain sourceProof → middle)
    (sourceWitness : source)
    (sourceCovered : firstDomain sourceWitness)
    (middleWitness : middle)
    (middleCovered : secondDomain middleWitness) :
    ∃ sourceProof : source,
      composedPartialDomain firstDomain secondDomain firstMap sourceProof := by
  refine ⟨sourceWitness, ?_⟩
  exact ⟨sourceCovered,
    inhabited_proposition_domain_covers_all_proofs
      secondDomain middleWitness middleCovered
      (firstMap sourceWitness sourceCovered)⟩

#check proposition_domain_is_proof_irrelevant
#check inhabited_proposition_domain_covers_all_proofs
#check composed_proposition_domain_is_inhabited

end GovCheck.Coherence.Reproductions
