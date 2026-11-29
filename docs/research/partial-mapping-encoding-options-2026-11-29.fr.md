# Contrat de correspondance sémantique partielle : options d'encodage — 2026-11-29

**Statut :** comparaison Lean non normative pour l'issue #210. Aucune option n'est adoptée et le `SemanticBridge` de production dans `Mapping.lean` reste inchangé.

## Motif de cette comparaison

La PR #234 a établi la limite précise du pont actuel indexé par des propositions : puisque ses indices source et cible sont de type `Prop`, l'irrélevance des preuves empêche le prédicat de domaine de sélectionner des sous-ensembles arbitraires d'instances source distinctes. La représentation actuelle exprime une relation partielle au niveau propositionnel, mais pas un sous-ensemble général d'instances.

Le candidat Lean isolé se trouve dans [PartialMappingInstanceCandidates.lean](../../formal/lean/GovCheckCoherence/Reproductions/PartialMappingInstanceCandidates.lean). Il n'est volontairement pas importé par la racine de cohérence de production. Le workflow compile son [rapport d'axiomes](../../formal/lean/GovCheckCoherence/PartialMappingInstanceCandidatesAxiomReport.lean) et rejette tout axiome non autorisé.

## Trois encodages candidats

### A. Porteur d'instances source de type `Type`

`TypeIndexedPartialMapping S T` utilise un prédicat de domaine `S → Prop`, une fonction `S → T` et une preuve que les membres du domaine satisfont le prédicat cible.

- **Avantage :** le domaine peut distinguer des instances source individuelles. La fixture Bool inclut `true` et exclut `false`.
- **Limite :** un porteur de type `Type` autorise toujours un domaine vide. Il ne suffit pas pour l'usage opérationnel.

### B. Témoin dépendant attaché à la correspondance

`WitnessedPartialMapping S T` associe la correspondance à un témoin `∃ s, domain s`.

- **Avantage :** un domaine vide ne peut pas habiter ce type.
- **Limite :** la couverture est couplée à l'enregistrement de correspondance. L'expiration, la révocation, la réévaluation ou l'attribution d'autorité indépendantes exigent une structure de cycle de vie supplémentaire.

### C. Revendication de couverture séparée et liée aux révisions

`CoverageClaim mapping` est un enregistrement distinct qui contient un témoin de domaine habité et un lien vers les révisions exactes du modèle source, du modèle cible et du profil de correspondance. `OperativePartialMapping` exige cette revendication.

- **Avantage :** la description de la correspondance et l'assertion de couverture restent deux actes logiques distincts. La revendication peut disposer de son propre cycle de vie d'autorité, de validité, de remplacement et de révocation sans réécrire la proposition de correspondance.
- **Limite :** le modèle doit préciser qui peut émettre la revendication, quelles preuves/éléments probants suffisent et comment le lien est vérifié. Ces règles ne sont pas implémentées ici.

Le candidat conserve également `proposed`, `approximate`, `traceabilityOnly`, `unsupported`, `unknown`, `conflict`, `stale` et `revoked` dans un type distinct de proposition non opérationnelle. Ces valeurs ne peuvent pas être utilisées comme `OperativePartialMapping`.

## Résultats vérifiés par le noyau Lean

Le workflow Lean vérifie désormais :

1. un domaine indexé par instances distingue `true` de `false` ;
2. une correspondance indexée par `Type` peut malgré tout avoir un domaine vide ;
3. aucune `CoverageClaim` ne peut exister pour un domaine vide ;
4. toute correspondance avec témoin ou opérationnelle expose un témoin de domaine habité.

Les déclarations candidates sont compilées isolément et leur sortie `#print axioms` est auditée avec une liste d'autorisation vide. Le modèle n'introduit aucun axiome ni `sorry`.

## Évaluation technique provisoire (non adoptée)

L'option A est une amélioration de représentation nécessaire si GovCheck doit décrire des sous-ensembles d'instances, mais elle ne résout pas le problème du domaine vide. L'option B est la garde minimale d'habitabilité. L'option C est le candidat le plus adapté au cycle de vie de GovCheck, car la couverture est une revendication indépendante, révisable et liée à des révisions, qui peut devenir périmée ou être révoquée séparément de la correspondance.

Cette évaluation ne constitue pas une décision du mainteneur. Avant toute adoption normative, l'autorité doit décider :
- si une correspondance opérationnelle exige un domaine habité ou autorise une relation vide explicitement déclarée ;
- quelle classe de preuve/élément probant peut établir la couverture ;
- si la revendication est émise par l'auteur de la correspondance, un évaluateur ou une autorité déléguée distincte ;
- comment invalider les revendications lorsque la source, la cible, le profil de correspondance ou les hypothèses changent.

## Effets explicitement exclus

- `Mapping.lean` et son `SemanticBridge` indexé par `Prop` ne changent pas.
- Aucune relation du métamodèle canonique n'est ajoutée.
- Aucune relation approximative, de provenance seule ou de traçabilité seule ne devient opérationnelle.
- Aucune preuve ni aucun élément probant n'est déduit de la présence d'un enregistrement de correspondance.
- L'issue #210 reste ouverte dans l'attente d'un arbitrage explicite de l'autorité.
