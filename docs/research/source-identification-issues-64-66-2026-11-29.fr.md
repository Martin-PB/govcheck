# Résultats d'identification des sources pour les issues historiques #64–#66

**Statut :** instantané de recherche fondée sur les sources, 2026-11-29. **English:** [source-identification findings](source-identification-issues-64-66-2026-11-29.md).

L'archive source est `Évaluer l’intégration des dépôts.pdf` (224 pages). Il s'agit d'une compilation historique de conversation et de documentation, pas d'une source primaire des produits ou concepts cités.

## Issue #64 — Agent Package Manager / Microsoft APM

**Emplacement PDF :** page 174, section C, « Agent Package Manager : gouverner les instructions et les dépendances des agents ».

Le passage nomme explicitement **Microsoft Agent Package Manager** et le décrit comme un gestionnaire de dépendances versionnées pour les instructions agents, skills et serveurs MCP. Le lien visible dans le PDF est tronqué (`microsoft.githu…`) ; l'archive seule ne fournit donc pas une URL complète.

**Statut d'identité : confirmé.** Le projet officiel actuel est [`microsoft/apm`](https://github.com/microsoft/apm), avec sa documentation officielle sur [microsoft.github.io/apm](https://microsoft.github.io/apm/). Sa description identifie APM / Agent Package Manager et documente manifestes, lockfiles, installation de dépendances et politiques. Le nom et les fonctions correspondent fortement au passage historique ; la source est cataloguée [R-246](../references.fr.md#r-246).

**Disposition GovCheck :** candidat informatif pour la distribution/reproductibilité du contexte destiné aux agents. Il n'est pas adopté comme autorité normative de gouvernance et ne prouve ni la correction sémantique des instructions ni le contrôle de toutes les actions de chaque harness.

## Issue #65 — EPIC

**Recherche dans le PDF :** aucune occurrence de `EPIC` n'a été trouvée dans le texte indexable de l'archive de 224 pages.

**Provenance de conversation antérieure :** la discussion GovCheck précédente n'enregistre que l'expression **« décision EPIC »** dans une réflexion DMN/PEAK (2026-11-07). Aucune expansion, URL de projet/produit, source primaire ni capture d'écran n'a été fournie. Cette mention est extérieure au passage PDF identifié et ne suffit pas à désambiguïser l'acronyme.

**Statut d'identité : inconnu.** Ne pas développer EPIC par plausibilité et ne pas ajouter d'entrée au catalogue. La question de provenance reste ouverte : quel projet, source ou artefact était visé ?

## Issue #66 — Tarski

**Emplacements PDF :**
- Page 143 : la discussion archivée mentionne « Tarski, Lean » comme vérificateurs existants possibles, tout en rejetant une chaîne de vérificateurs chargés de vérifier GovCheck.
- Page 146, section « Et Tarski ? » : le texte dit explicitement de ne pas choisir Tarski sans identifier le projet ou l'outil.

Le passage **n'établit pas** que le nom désigne Alfred Tarski, ni n'identifie un logiciel ou système formel précis.

Une vérification de sources primaires révèle plusieurs projets distincts portant le nom Tarski :
- [Tarski AI Planning Modeling Framework (R-247)](../references.fr.md#r-247), framework Python pour représentations de planification telles que PDDL/FSTRIPS/RDDL ;
- [Tarski's World (R-248)](../references.fr.md#r-248), outil pédagogique de sémantique de la logique du premier ordre ;
- [Système de formules semi-algébriques Tarski (R-249)](../references.fr.md#r-249).

Aucun n'est identifié comme le vérificateur visé dans la conversation archivée. Le premier est un framework de planification, le deuxième un outil pédagogique de sémantique, le troisième un système de calcul symbolique ; aucun ne doit être substitué silencieusement au référent inconnu.

**Statut d'identité : inconnu.** Conserver la provenance par page, mais ne pas affirmer Alfred Tarski, choisir un projet Tarski ou ajouter une référence au catalogue GovCheck tant que la source visée n'est pas identifiée.

## Résultat

- #64 : identité confirmée ; source officielle ajoutée comme [R-246](../references.fr.md#r-246), avec usage et limites explicites.
- #65 : inconnu conservé ; aucune expansion ni entrée au catalogue.
- #66 : inconnu conservé ; pages 143/146 enregistrées ; aucun projet ni référence adopté.

Les deux dernières issues restent ouvertes pour clarification de provenance. Ces résultats n'autorisent aucune nouvelle dépendance et ne modifient pas l'architecture de vérification formelle de GovCheck.
