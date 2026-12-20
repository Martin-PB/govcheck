# Audit de la frontière d’acceptation GitHub — 2026-12-20

**Statut :** inspection en lecture seule et auditeur reproductible d’instantanés. Il ne s’agit pas d’une garantie d’application en production et aucune configuration du dépôt n’est modifiée.

## Configuration observée

Dépôt : `Martin-PB/govcheck` ; branche par défaut : `main` ; tête observée de main : `e992c3e71c7d8323b4ea1a474f47adbcb31a81f4`.

Le ruleset actif **Protection Main** (ID `28251664`) s’applique à `~DEFAULT_BRANCH`. Sa configuration retournée contient :

- des restrictions de suppression et de non-fast-forward ;
- une règle imposant les pull requests ;
- `required_approving_review_count: 0` ;
- `require_code_owner_review: false` ;
- `require_extra_approval_for_unattributed_changes: true` ;
- une règle de contrôles de statut requis dont le tableau `required_status_checks` est vide ;
- aucun acteur de contournement (`current_user_can_bypass: never`).

La règle d’approbation supplémentaire pour les changements non attribués n’équivaut pas à une exigence minimale de revue indépendante. Le ruleset impose donc une PR mais n’impose, à lui seul, ni approbation indépendante ni contrôle de statut nommé.

L’endpoint de protection de branche `GET /repos/Martin-PB/govcheck/branches/main/protection` a retourné HTTP 403, `Resource not accessible by integration`. Il s’agit d’une **preuve inaccessible**, et non d’une configuration de protection vide. Les permissions actuelles du connecteur ne permettent donc pas d’établir toute la politique effective.

La dernière exécution observée du workflow de reçu authentifié sur la PR #288 est le run `47519390049`, avec la conclusion `startup_failure` et zéro job. C’est un échec de démarrage de la plateforme du workflow, avant la création d’un job ; ce n’est pas la preuve que le vérificateur a rejeté un reçu et cela ne rend pas le contrôle obligatoire.

## Implémentation

`scripts/audit-github-acceptance-boundary.py` consomme des instantanés JSON sauvegardés depuis les appels API GitHub en lecture seule. Il rapporte les rulesets actifs applicables, l’obligation de PR, les nombres d’approbations, la revue CODEOWNERS, les contrôles de statut requis et les acteurs de contournement. La protection de branche est rapportée séparément avec l’état `inspected`, `unavailable` ou `not-supplied` ; l’absence d’instantané n’est jamais interprétée comme une politique vide.

L’auditeur conserve également, pour chaque ruleset applicable, la valeur `current_user_can_bypass` séparément des `bypass_actors` configurés. Il s’agit d’un élément de preuve relatif à l’appelant de l’API : un champ absent reste explicitement signalé comme absent, et l’auditeur ne déduit aucune capacité de contournement de la seule absence d’acteurs dans la liste.\n\nLe rapport distingue également l’exécution d’un workflow de la politique du dépôt. Un workflow vert n’est pas un contrôle requis tant que la configuration effective du ruleset/de la protection de branche ne le nomme pas.

## Reproduction

```sh
gh api repos/Martin-PB/govcheck > /tmp/govcheck-repository.json
gh api repos/Martin-PB/govcheck/rulesets > /tmp/govcheck-rulesets.json
# Si les permissions le permettent :
gh api repos/Martin-PB/govcheck/branches/main/protection > /tmp/govcheck-branch-protection.json

python3 scripts/audit-github-acceptance-boundary.py \
  --repository /tmp/govcheck-repository.json \
  --rulesets /tmp/govcheck-rulesets.json \
  --branch-protection-error "403 Resource not accessible by integration" \
  --pretty
```

Si la requête de protection de branche réussit, passer `--branch-protection` à la place de `--branch-protection-error`. Ne pas fournir les deux.

Tests ciblés :

```sh
python3 -m unittest tests/test_audit_github_acceptance_boundary.py
```

## Travaux restants sur la frontière d’acceptation

1. Obtenir un accès en lecture autorisé à l’endpoint de protection de branche et capturer sa réponse réelle.
2. Déterminer si le propriétaire souhaite imposer une approbation indépendante et des contrôles précis via le ruleset. Cette implémentation ne modifie aucun paramètre.
3. Diagnostiquer le `startup_failure` Actions à la frontière de la plateforme ; ne pas déduire un défaut du code du workflow d’un run sans job.
4. Démontrer le rejet réel d’une mise à jour de ref protégée dans un dépôt de test contrôlé, avec décisions périmées, absentes, échouées et réussies.
5. Garder comme obligations de test distinctes la gestion des forks, la liaison exacte head/base, l’authentification du reçu, le contournement et l’invalidation après changement du candidat.

Cet audit collecte des éléments de preuve uniquement. Il ne satisfait pas les critères de l’issue #45 relatifs au refus réel et au déploiement.