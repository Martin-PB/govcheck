import GovCheckCoherence.Composition

namespace GovCheck.Coherence.Reproductions

/--
Non-normative reproduction of the composition limitation tracked by issue #210.

Both input partial bridges have inhabited domains. The first maps the source
to the middle instance containing `false`; the second has an inhabited
domain selecting the middle instance containing `true`. Their composed
domain is empty.

This is a proof about the current constructor/composition definitions. It does
not adopt a requirement that every operative partial mapping be inhabited.
-/
def firstPartialBridge :
    SemanticBridge True (∃ value : Bool, True) .partialMapping :=
  SemanticBridge.partialMapping
    (fun _ : True => True)
    (fun _ _ => ⟨false, True.intro⟩)

/-- The second bridge has a non-empty domain: it covers the `true` instance. -/
def secondPartialBridge :
    SemanticBridge (∃ value : Bool, True) True .partialMapping :=
  SemanticBridge.partialMapping
    (fun middle => match middle with
      | ⟨value, _⟩ => value = true)
    (by
      intro _ _
      exact True.intro)

/-- Extract the domain predicate from a partial bridge for this reproduction. -/
def partialBridgeDomain
    {source target : Prop}
    (bridge : SemanticBridge source target .partialMapping) :
    source → Prop := by
  cases bridge with
  | partialMapping domain _ => exact domain

/--
The composition is known to remain partial. The equality transports the
composition result into the indexed coverage required by this definition.
-/
def composedPartialBridge : SemanticBridge True True .partialMapping := by
  let composed := composeSemanticBridges firstPartialBridge secondPartialBridge
  have coverage :
      composed.1 = .partialMapping :=
    compose_partial_second_remains_partial
      firstPartialBridge secondPartialBridge
  exact coverage ▸ composed.2

theorem first_partial_domain_is_inhabited :
    ∃ source : True, partialBridgeDomain firstPartialBridge source :=
  ⟨True.intro, True.intro⟩

theorem second_partial_domain_is_inhabited :
    ∃ middle : (∃ value : Bool, True),
      partialBridgeDomain secondPartialBridge middle :=
  ⟨⟨true, True.intro⟩, rfl⟩

/-- Every source instance is excluded from the composed domain. -/
theorem composed_partial_domain_is_empty :
    ∀ source : True,
      ¬ partialBridgeDomain composedPartialBridge source := by
  intro source
  simp [partialBridgeDomain, composedPartialBridge,
    composeSemanticBridges, firstPartialBridge, secondPartialBridge]

/-- Consequently, the composed partial bridge has no covered source instance. -/
theorem composed_partial_domain_not_inhabited :
    ¬ ∃ source : True,
      partialBridgeDomain composedPartialBridge source := by
  rintro ⟨source, covered⟩
  exact composed_partial_domain_is_empty source covered

#check first_partial_domain_is_inhabited
#check second_partial_domain_is_inhabited
#check composed_partial_domain_is_empty
#check composed_partial_domain_not_inhabited

end GovCheck.Coherence.Reproductions
