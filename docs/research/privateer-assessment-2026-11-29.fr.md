# Étude d'intégration Privateer / OSPS — 2026-11-29

**Statut :** étude d'intégration fondée sur les sources pour l'issue #57 ; aucune adoption. **English:** [Privateer / OSPS integration study](privateer-assessment-2026-11-29.md).

## 1. Identité et maturité actuelle

La cible est **[Privateer Core (`pvtr`)](../references.fr.md#r-250)**, maintenu par `privateerproj`, et non le dépôt distinct `privateer-agent` ni le seul plugin scanner GitHub.

- Dépôt Core : [privateerproj/pvtr](https://github.com/privateerproj/pvtr).
- Dernière version observée au 2026-11-29 : **v0.24.3**, publiée le 2026-11-14 ; le tag de release est l'identité source reproductible de cet instantané.
- Licence : Apache-2.0.
- Le projet a rejoint l'[OpenSSF Sandbox](../references.fr.md#r-254) le 2026-10-13. La participation Sandbox est un signal de développement/maturité du projet, pas une certification de sécurité ni une graduation.
- Core orchestre des plugins. La [documentation officielle](../references.fr.md#r-251) précise que **toute la logique de validation réside dans les plugins ; Core ne vérifie rien lui-même**.

## 2. Architecture et sorties ([R-251](../references.fr.md#r-251))

Privateer sépare cinq rôles :

1. **[OSPS Baseline](../references.fr.md#r-252)** — catalogue externe de contrôles de sécurité.
2. **[Gemara Layer 2](../references.fr.md#r-253)** — catalogue/exigences de contrôle lisibles par machine.
3. **Plugin** — collecte des données d'une cible et exécution des étapes d'évaluation.
4. **Privateer Core / SDK** — lancement des plugins, application de configuration/applicabilité et collecte des résultats.
5. **Gemara Layer 5 EvaluationLog** — enregistrement structuré d'évaluation ; Privateer peut aussi produire des rapports JSON/SARIF et publier les résultats via des services externes.

Le scanner de dépôt GitHub est le plugin OpenSSF [ossf/pvtr-github-repo-scanner](../references.fr.md#r-255), distinct de Core. Son README actuel indique que le catalogue `osps-baseline` embarqué suit la dernière Baseline incluse (2026-08), avec des versions de catalogue épinglables. Il précise que les contrôles de maturité 1 sont les plus rigoureusement testés ; les niveaux 2 et 3 peuvent être moins rigoureusement testés et certaines évaluations nécessitent une revue humaine.

## 3. Sémantique des résultats — ne pas les réduire aux statuts GovCheck

Privateer rapporte six résultats de contrôle :

| Résultat Privateer | Signification dans sa chaîne d'évaluation | Traitement GovCheck proposé |
|---|---|---|
| `Passed` | Le plugin a observé que l'exigence était satisfaite | Témoignage externe uniquement ; ni acceptation GovCheck ni preuve |
| `Failed` | Le plugin a observé une exigence non satisfaite | Préserver le constat source ; mapping vers une affirmation GovCheck soumis à un profil de relation |
| `NeedsReview` | Donnée absente/ambiguë ou décision humaine requise | Préserver comme non résolu ; jamais normaliser en réussite |
| `NotApplicable` | Le contrôle ne s'applique pas à la cible | Préserver justification d'applicabilité et portée source |
| `NotRun` | L'étape d'évaluation n'a pas été exécutée | Évidence manquante, ni négative ni positive |
| `Unknown` | Le plugin n'a pas pu évaluer, souvent à cause d'un payload inutilisable | Inconnu bloquant ; préserver l'erreur du loader/plugin |

Un code de sortie zéro signifie que Privateer considère tous les contrôles du run comme réussis. C'est le résultat d'un run d'outil, pas une preuve de correction du plugin, de sa collecte de données, de son interprétation du catalogue ni d'une décision de gouvernance GovCheck.

## 4. Relation avec Gemara et OSPS Baseline

- **Gemara** est le modèle structuré utilisé par l'écosystème d'évaluation ; ce n'est pas lui-même l'évaluateur.
- **OSPS Baseline** est un catalogue publié de contrôles de sécurité de projets. La page de release 2026.08.28 précise que les mappings vers des frameworks externes sont des références à des contrôles liés, pas des correspondances garanties ni des équivalences fonctionnelles.
- **Privateer** est un harness d'évaluation qui applique des plugins à des contrôles sélectionnés et produit des logs.
- **Le scanner de dépôt GitHub** est un plugin particulier ; sa maturité d'implémentation/test ne représente pas celle de tous les plugins Privateer.

Ne pas inférer qu'un log Gemara, un contrôle OSPS, un résultat Privateer et une affirmation d'assurance GovCheck ont des sémantiques interchangeables.

## 5. Adaptateur GovCheck possible

**Potentiellement utile :** un importeur en lecture seule d'un Gemara EvaluationLog épinglé, si GovCheck a ultérieurement besoin d'évaluations OSPS externes comme éléments probants.

L'importeur devrait préserver au minimum :
- identité exacte de la cible/dépôt et révision ;
- versions/digests de Privateer Core, SDK et plugin ;
- ID/version du catalogue et filtre d'applicabilité ;
- ID du run, horodatage, environnement et provenance de collecte ;
- ID du contrôle source, résultat, confiance/message et enregistrement source complet ;
- digest du rapport et résultat de vérification de signature/provenance ;
- résultats source `NeedsReview`, `NotApplicable`, `NotRun` et `Unknown` sans les fusionner.

Seul un profil de relation examiné séparément pourrait relier un contrôle OSPS à une exigence ou affirmation GovCheck. L'import d'un EvaluationLog créerait une évidence/un témoignage, pas une politique adoptée, une preuve, une décision d'autorité ni une autorisation de publication.

## 6. Risques et limites

- Toute la logique d'évaluation réside dans les plugins ; confiance et qualité sont spécifiques à chaque plugin.
- Les plugins peuvent accéder à des API distantes et nécessiter des identifiants ; portée et complétude de collecte sont importantes.
- Un résultat `Passed` est une observation produite par l'implémentation, pas un théorème.
- Le scanner OSPS documente une maturité inégale selon les niveaux de contrôle et des résultats nécessitant une revue manuelle.
- Le statut OpenSSF Sandbox n'est ni audit de sécurité ni garantie d'aptitude à la production.
- Privateer n'est pas un système de gouvernance du cycle de vie d'un dépôt : il ne remplace pas le modèle d'autorité GovCheck, le journal logique, l'arbitrage applicabilité/publication, les exceptions, la révocation prospective ni la frontière d'acceptation du dépôt.

## 7. Disposition

**Ne pas adopter Privateer Core ni le scanner OSPS comme dépendance obligatoire ou autorité d'acceptation GovCheck.** Conserver Privateer comme fournisseur possible d'évidence externe. Si un adaptateur est ultérieurement justifié, commencer par un importeur de fixtures EvaluationLog hors ligne et épinglé, avec un profil explicite de mapping contrôle-vers-affirmation ; ne pas lancer de plugins depuis le chemin de l'évaluateur de confiance GovCheck.

La question de recherche de l'issue #57 est close au niveau de la recommandation. Cela n'autorise ni implémentation ni adoption.
