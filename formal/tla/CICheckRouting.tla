-------------------------- MODULE CICheckRouting --------------------------
EXTENDS FiniteSets

Categories ==
  {"LifecycleSource", "LifecycleConfig", "LifecycleSemantics",
   "AssuranceSource", "AssuranceConfig", "AssuranceSemantics",
   "AuthoritySource", "AuthorityConfig", "AuthoritySemantics",
   "AuthorityGovernanceBindingSource", "AuthorityGovernanceBindingConfig",
   "AuthorityGovernanceCompositionSource", "AuthorityGovernanceCompositionConfig",
   "AuthorityGovernanceRefinementSource", "AuthorityGovernanceRefinementConfig",
   "GovernanceAuthorityBoundarySource", "GovernanceAuthorityBoundaryConfig",
   "LifecycleWorkflow", "AssuranceWorkflow", "AuthorityWorkflow",
   "SharedTLCWorkflow", "AdapterSource", "AdapterConfig", "UnrelatedArchitecture", "OrdinaryDocumentation"}

ModelSpecific ==
  {"LifecycleSource", "LifecycleConfig", "LifecycleSemantics",
   "AssuranceSource", "AssuranceConfig", "AssuranceSemantics",
   "AuthoritySource", "AuthorityConfig", "AuthoritySemantics",
   "AuthorityGovernanceBindingSource", "AuthorityGovernanceBindingConfig",
   "AuthorityGovernanceCompositionSource", "AuthorityGovernanceCompositionConfig",
   "AuthorityGovernanceRefinementSource", "AuthorityGovernanceRefinementConfig",
   "GovernanceAuthorityBoundarySource", "GovernanceAuthorityBoundaryConfig", "AdapterSource", "AdapterConfig"}

VARIABLE changed
vars == <<changed>>

Init == changed \in SUBSET Categories
Next == UNCHANGED vars
Spec == Init /\ [][Next]_vars

LifecycleInputs ==
  {"LifecycleSource", "LifecycleConfig", "LifecycleSemantics", "LifecycleWorkflow"}
AssuranceInputs ==
  {"AssuranceSource", "AssuranceConfig", "AssuranceSemantics", "AssuranceWorkflow"}
AuthorityInputs ==
  {"AuthoritySource", "AuthorityConfig", "AuthoritySemantics",
   "AuthorityGovernanceBindingSource", "AuthorityGovernanceBindingConfig",
   "AuthorityGovernanceCompositionSource", "AuthorityGovernanceCompositionConfig",
   "AuthorityGovernanceRefinementSource", "AuthorityGovernanceRefinementConfig",
   "GovernanceAuthorityBoundarySource", "GovernanceAuthorityBoundaryConfig", "AuthorityWorkflow"}
AdapterInputs ==
  {"AdapterSource", "AdapterConfig", "LifecycleWorkflow"}

RunLifecycle == changed \cap (LifecycleInputs \cup {"SharedTLCWorkflow"}) # {}
RunAssurance == changed \cap (AssuranceInputs \cup {"SharedTLCWorkflow"}) # {}
RunAuthority == changed \cap (AuthorityInputs \cup {"SharedTLCWorkflow"}) # {}
RunAdapter == changed \cap (AdapterInputs \cup {"SharedTLCWorkflow"}) # {}

TypeOK == changed \subseteq Categories

NoUnrelatedDocumentationTriggersTLC ==
  changed \subseteq {"UnrelatedArchitecture", "OrdinaryDocumentation"}
  => ~RunLifecycle /\ ~RunAssurance /\ ~RunAuthority /\ ~RunAdapter

LifecycleIsolation ==
  changed \subseteq LifecycleInputs /\ changed # {}
  => RunLifecycle /\ ~RunAssurance /\ ~RunAuthority

AssuranceIsolation ==
  changed \subseteq AssuranceInputs /\ changed # {}
  => RunAssurance /\ ~RunLifecycle /\ ~RunAuthority /\ ~RunAdapter

AuthorityIsolation ==
  changed \subseteq AuthorityInputs /\ changed # {}
  => RunAuthority /\ ~RunLifecycle /\ ~RunAssurance /\ ~RunAdapter

SharedRunnerInvalidatesAll ==
  "SharedTLCWorkflow" \in changed
  => RunLifecycle /\ RunAssurance /\ RunAuthority /\ RunAdapter

LifecycleCoverage ==
  changed \cap LifecycleInputs # {} => RunLifecycle
AssuranceCoverage ==
  changed \cap AssuranceInputs # {} => RunAssurance
AuthorityCoverage ==
  changed \cap AuthorityInputs # {} => RunAuthority
AdapterCoverage ==
  changed \cap AdapterInputs # {} => RunAdapter

THEOREM Spec => []TypeOK
THEOREM Spec => []NoUnrelatedDocumentationTriggersTLC
THEOREM Spec => []LifecycleIsolation
THEOREM Spec => []AssuranceIsolation
THEOREM Spec => []AuthorityIsolation
THEOREM Spec => []SharedRunnerInvalidatesAll
THEOREM Spec => []LifecycleCoverage
THEOREM Spec => []AssuranceCoverage
THEOREM Spec => []AuthorityCoverage
THEOREM Spec => []AdapterCoverage

=============================================================================
