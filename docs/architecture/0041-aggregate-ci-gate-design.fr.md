# 0041 — Barrière CI agrégée et vérification par préoccupation

**Statut :** architecture proposée ; ne vaut pas autorisation d'implémentation.  
**Issue :** #55.  
**Date :** 2026-11-29.  
**English :** [0041 — Aggregate CI gate and concern-scoped verification](0041-aggregate-ci-gate-design.md).

## 1. Contexte et état observé du dépôt

GovCheck dispose actuellement de plusieurs workflows GitHub Actions, avec des déclencheurs et propriétés de confiance différents :

| Workflow/check | Déclenchement | Rôle actuel | Aptitude à être un check requis |
|---|---|---|---|
| `govcheck-check` / `govcheck-check` | `pull_request` sans filtre, `push` vers main | La suite Python complète bloque ; l'appel à l'évaluateur GovCheck est explicitement report-only/continue-on-error | Check de test stable, **pas** une décision d'acceptation |
| `reference-check` / `reference-integrity` | `pull_request` sans filtre, `push` vers main | Intégrité hors ligne du catalogue et des liens | Check de base stable |
| `package-alignment` / `package-alignment` | `pull_request` sans filtre, `push` vers main | Alignement structurel méta/package | Check de base stable |
| `lean-coherence` / `Kernel-check coherence slice` | `pull_request` et `push` filtrés par chemins | Build Lean épinglé et audits d'axiomes | Ne pas exiger directement : les PR sans chemin correspondant ne créent pas ce check |
| Wrappers TLA et autres workflows de modèles | Majoritairement `pull_request` et `push` filtrés par chemins ; workflow TLC réutilisable en `workflow_call` | Model checking par préoccupation | Ne pas exiger directement les wrappers individuels |
| `govcheck-authenticated-pr-receipt` / `receipt-check` | `pull_request_target` et `issue_comment`, conditionnés par une variable de fonctionnalité | Mécanisme facultatif de reçu authentifié/invalidation ; écrit des checks | À maintenir séparé ; pas un check de base inconditionnel |

GitHub précise qu'un workflow ignoré par filtrage de chemin/branche ou par instruction dans le message de commit laisse son check en attente, ce qui peut bloquer une PR qui exige ce check. Un job ignoré par condition, en revanche, rapporte un succès. Un check requis doit être rapporté pour le SHA de commit le plus récent ; si une merge queue est utilisée, les workflows doivent aussi écouter `merge_group`. Voir [R-256](../references.fr.md#r-256) et [R-257](../references.fr.md#r-257).

L'instantané du ruleset `Protection Main` observé le 2026-11-29 est actif et exige une pull request, mais comporte zéro approbation requise, une liste vide de checks requis, une fraîcheur non stricte et aucun acteur de contournement. L'endpoint de protection classique des branches n'est pas lisible par l'intégration actuelle (HTTP 403). Cette architecture ne modifie aucun paramètre de la forge.

## 2. Problème

Exiger individuellement tous les jobs existants est fragile : les workflows ciblés par préoccupation sont filtrés par chemins, les workflows facultatifs peuvent être ignorés et les noms de checks des workflows réutilisables sont composites. N'exiger que les checks qui tournent toujours est également insuffisant : l'évaluateur GovCheck est en mode report-only et les préoccupations formelles peuvent ne pas être vérifiées sur une modification pertinente si la sélection par chemins est erronée.

Il faut un check de statut agrégé stable, toujours créé pour chaque mise à jour candidate, tout en conservant l'exécution par préoccupation et en rendant la non-applicabilité explicite au lieu de traiter silencieusement un job ignoré comme un succès.

## 3. Options

### A. Exiger chaque workflow/job individuellement

**Avantages :** configuration simple ; chaque échec est visible.  
**Inconvénients :** les workflows filtrés par chemins peuvent rester en attente ; les jobs ignorés conditionnellement peuvent rapporter un succès ; les noms des workflows réutilisables sont fragiles ; les checks de reçu facultatifs ne sont pas universels.  
**Disposition :** rejeter comme architecture de barrière par défaut. Les checks individuels restent utiles au diagnostic.

### B. Workflow agrégé sans filtre et job final inconditionnel

Un seul workflow est déclenché pour chaque pull request (et pour les pushes sur main à des fins d'observation). Il n'a aucun filtre de chemin au niveau du workflow. Un classificateur déterministe sélectionne les jobs propres aux préoccupations et un job final `govcheck-required` s'exécute avec `if: always()` après toutes les dépendances.

**Avantages :** un seul check requis stable ; les modèles coûteux restent ciblés ; le job final distingue la non-applicabilité explicite d'un saut inattendu ; un résultat peut lier toutes les preuves au candidat exact.  
**Inconvénients :** le classificateur devient un composant critique pour la sécurité ; la logique dupliquée peut dériver si les checks ne sont pas factorisés en workflows/actions réutilisables ; une PR peut altérer son propre workflow de gate si la source du vérificateur n'est pas protégée indépendamment.  
**Disposition :** architecture candidate privilégiée, sous réserve de la frontière de confiance de la section 6.

### C. Workflow requis provenant d'une source indépendante ou vérificateur GitHub App

Un plan de contrôle protégé externe fournit le workflow/check requis et vérifie les résultats du candidat. Les rulesets GitHub peuvent épingler l'application GitHub attendue comme source d'un check requis ([R-258](../references.fr.md#r-258)).

**Avantages :** sépare l'identité et la politique du vérificateur des fichiers de workflow contrôlés par le candidat.  
**Inconvénients :** administration supplémentaire de l'application/de l'organisation, cycle de vie des identifiants et disponibilité ; peut exiger des capacités hors du plan ou du dépôt actuel ; nécessite toujours un contrat précis sur les preuves.  
**Disposition :** option future offrant la meilleure frontière de confiance ; à évaluer séparément avant toute revendication de décision d'acceptation authentifiée.

### D. Validation locale uniquement

Les mainteneurs exécutent localement les mêmes validateurs et publient les éléments probants.

**Avantages :** neutre vis-à-vis des forges et indépendant de la disponibilité de CI hébergée.  
**Inconvénients :** aucune barrière automatique de fusion distante ; les résultats peuvent être omis ou périmés sans reçu lié exigé indépendamment par la forge.  
**Disposition :** solution de repli et workflow développeur nécessaires, mais pas un substitut à l'enforcement distant.

## 4. Contrat agrégé proposé

Il s'agit d'une proposition de conception, pas d'une implémentation de workflow.

### 4.1 Déclenchement et identité du statut

- Déclencher sur chaque `pull_request` ; déclencher sur `push` vers la branche par défaut protégée pour l'observation post-fusion.
- Si une merge queue est activée, déclencher aussi sur `merge_group` ; sinon le check requis ne sera pas rapporté pour les candidats de la merge queue ([R-257](../references.fr.md#r-257)).
- Ne pas utiliser `paths`, `paths-ignore`, filtres de branche ou instructions de saut de commit au niveau du workflow requis. Les workflows de diagnostic facultatifs peuvent les conserver.
- Publier un seul nom stable de job final : **`govcheck-required`**. Le nom du job, et pas seulement le nom affiché du workflow, constitue l'identité du check.
- Configurer la source attendue du check comme étant l'application GitHub Actions uniquement après une exécution récente établissant ce check ; utiliser la sémantique stricte/à jour sauf acceptation explicite du risque de base périmée ([R-258](../references.fr.md#r-258)).

### 4.2 Sélection des préoccupations

Le classificateur produit un manifeste de sélection versionné, lié à :
- SHA de tête du candidat et SHA de base ;
- identité du merge-base/diff ;
- version du classificateur et révision de la politique ;
- révision du workflow ;
- suites sélectionnées et suites explicitement non applicables.

Les checks de base tournent toujours : tests unitaires Python complets, intégrité des références, alignement du package, validation des schémas/fixtures formels et audit du routage des workflows. Les jobs spécifiques tournent lorsque les chemins ou dépendances déclarées les sélectionnent : Lean, TLA+, ingestion SACM/XMI, diagrammes et autres vérifications de modèles.

Si le diff ne peut pas être calculé, si le classificateur manque, si le mapping de chemins est ambigu ou si le manifeste est invalide, le résultat est **UNKNOWN** et la barrière échoue en mode fermé. Il ne doit pas déduire qu'une préoccupation est sans objet.

### 4.3 Sémantique des résultats

| Résultat d'une préoccupation | Signification | Traitement agrégé |
|---|---|---|
| `PASS` | Le check sélectionné s'est achevé et son résultat exact est accepté par la politique déclarée | Éligible à un PASS agrégé |
| `FAIL` | Le check sélectionné a échoué ou un invariant requis a été violé | FAIL agrégé |
| `UNKNOWN` | Sélection absente/ambiguë, sortie absente, runner non fiable, provenance invalide, délai dépassé ou résultat invérifiable | FAIL agrégé (bloquant) |
| `CONFLICT` | Les éléments probants ou sources de politique se contredisent | FAIL agrégé (bloquant) |
| `NOT-APPLICABLE` | Le classificateur prouve explicitement que la préoccupation n'a pas été sélectionnée pour ce candidat | Autorisé pour cette seule préoccupation, avec motif et preuve du classificateur |
| `NOT-RUN` | Une préoccupation sélectionnée ne s'est pas exécutée | UNKNOWN/FAIL agrégé |

La conclusion GitHub `skipped` d'un job ne suffit pas à prouver `NOT-APPLICABLE` : GitHub traite les jobs ignorés comme réussis pour les checks dépendants. L'agrégateur doit comparer chaque job ignoré au manifeste de sélection signé/versionné. Un saut non comptabilisé est UNKNOWN, jamais PASS ([R-257](../references.fr.md#r-257)).

### 4.4 Job final

Le job final `govcheck-required` doit utiliser `if: always()` et dépendre du classificateur ainsi que de tous les jobs de base et spécifiques. Il vérifie :
1. que le classificateur a réussi et produit un manifeste de sélection complet ;
2. que chaque job sélectionné s'est terminé avec succès ;
3. que chaque job non sélectionné possède un motif explicite `NOT-APPLICABLE` ;
4. qu'aucun job sélectionné n'est ignoré, annulé, expiré ou manquant ;
5. que tous les enregistrements de résultat sont liés aux mêmes révisions candidat/base/workflow/politique.

Il produit un rapport agrégé lisible par machine contenant les résultats par préoccupation, les identifiants de check runs, l'identité de la source, les révisions, les limites et le résultat final. Seul un PASS agrégé peut satisfaire le check requis proposé. Le rapport est un élément probant de cette exécution CI, pas une preuve de théorème ni une revendication d'assurance indépendante.

## 5. Correspondance avec les workflows actuels

- Conserver `govcheck-check`, `reference-integrity` et `package-alignment` comme checks de base sans filtre ; factoriser leurs commandes en scripts/actions réutilisables avant agrégation pour éviter la dérive par copier-coller.
- Conserver les wrappers Lean et TLA ciblés par préoccupation. Le classificateur agrégé les sélectionne ; les wrappers eux-mêmes n'ont pas besoin de devenir des checks requis directs.
- Garder `govcheck-authenticated-pr-receipt` séparé. Il utilise `pull_request_target` et `checks: write`, et son exécution dépend de `GOVCHECK_RECEIPT_CHECK_ENABLED`. Il doit continuer à extraire le code de confiance depuis `main` et ne jamais exécuter de code contrôlé par le candidat dans ce contexte privilégié. Une fonctionnalité de reçu désactivée n'est pas un reçu d'acceptation réussi.
- Ne pas étiqueter la sortie report-only de l'évaluateur `govcheck-check` comme un PASS d'acceptation. Ses tests unitaires bloquent ; son rapport d'évaluation ne le fait pas.

## 6. Confiance, modèle de menace et risques résiduels

Le workflow agrégé seul ne résout pas l'auto-modification : une pull request peut changer les fichiers de workflow ou scripts qu'elle exécute. Un check issu de GitHub Actions identifie l'application productrice, mais ne prouve pas à lui seul que la logique du workflow provient d'une révision de confiance. Avant de qualifier le résultat de décision d'acceptation authentifiée, le plan de contrôle doit protéger/épingler séparément la révision du vérificateur ou utiliser un vérificateur administré indépendamment (option C).

Menaces supplémentaires :
- mapping incomplet ou adversarial entre chemins et préoccupations ;
- job ignoré/conditionnel traité à tort comme succès ;
- résultats périmés d'une autre révision de tête/base/politique/workflow ;
- déclencheur `merge_group` absent lorsqu'une merge queue est activée ;
- installation de dépendances malveillantes, code de test ou chaîne d'approvisionnement des actions ;
- exfiltration de secrets ou exposition d'un jeton privilégié ;
- falsification, troncature ou rejeu du rapport ;
- check requis dont la source attendue n'est pas épinglée.

Les permissions de base devraient être en lecture seule (`contents: read`), sans secrets de dépôt/déploiement/cloud dans les jobs exécutant le candidat, avec actions tierces épinglées, runners hébergés éphémères et artefacts bornés. La permission d'écriture limitée du workflow de reçu reste séparée. Ce sont des exigences proposées, pas des propriétés vérifiées de tous les workflows actuels.

## 7. Coûts et compromis opérationnels

- Le mainteneur a autorisé séparément l'utilisation de GitHub Actions pour ce dépôt public ; cette conception ne dépend pas de crédits Actions personnels.
- Exécuter tous les modèles Lean/TLC sur chaque PR augmente la latence et la consommation de runners ; une sélection par préoccupation est donc préférable.
- Le classificateur et l'agrégateur sont peu coûteux par rapport au model checking formel, mais deviennent des composants de confiance critiques et exigent leurs propres tests et fixtures négatives.
- Une base Python/références/package complète et sans filtre fournit des checks stables, mais peut dupliquer les jobs existants jusqu'à factorisation des workflows.
- La validation locale reste nécessaire pour le travail hors ligne et comme solution de repli neutre vis-à-vis des forges.

## 8. Procédure de validation locale

Depuis un checkout propre avec les dépendances de validation épinglées du dépôt :

```sh
python3 -m pip install --requirement requirements-validation.txt
python3 -m unittest discover -s tests -v
python3 scripts/check-reference-integrity.py
python3 scripts/check-package-alignment.py
python3 scripts/validate-formal-fixtures.py
python3 scripts/audit-ci-workflow-routing.py --root .
```

Pour les modifications de la tranche de cohérence Lean :

```sh
cd formal/lean
lake update
lake build GovCheckCoherence
lake build GovCheckCoherence.Reproductions.PartialMappingInstanceCandidates
```

Pour un modèle TLA+ spécifique, utiliser localement la version TLC et la configuration épinglées du workflow correspondant ; exécuter SANY d'abord, puis TLC, et conserver le manifeste d'exécution lié aux sources. Le rapport ordinaire de `govcheck/check.py` reste report-only et ne doit pas remplacer les validateurs bloquants ci-dessus.

## 9. Frontière d'autorisation et décision

Ce document termine uniquement le périmètre de **conception** de l'issue #55. Il n'ajoute aucun workflow, ne modifie aucun paramètre du dépôt/ruleset, n'active pas la fonctionnalité de reçu et ne déclenche aucun nouveau workflow hébergé au-delà de la validation PR ordinaire. Une autorisation explicite distincte est nécessaire avant d'implémenter le workflow agrégé, de modifier les checks requis, d'activer une merge queue ou de changer les paramètres de receipt-check.

Le mainteneur doit également décider si la source du workflow de l'option B peut être suffisamment fiable et indépendante pour le niveau d'assurance visé, ou si l'option C est nécessaire. D'ici là, les checks actuels restent des signaux de diagnostic ; GovCheck ne doit pas prétendre que la frontière d'acceptation distante est appliquée.
