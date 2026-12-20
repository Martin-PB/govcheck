# Registre des éléments de travail GovCheck

**Statut :** import initial soumis à revue. Les éléments importés sont des candidats, sauf indication explicite contraire. Le registre du dépôt est canonique ; les numéros d'issues GitHub sont des correspondances d'adaptateur et des références de provenance. Les identifiants stables suivent la forme govcheck.work.<slug> et ne sont jamais réutilisés.

La [version anglaise du registre](work-items.md) contient l'inventaire détaillé, les résultats attendus, les classifications, les dispositions et les correspondances vers les issues sources. Les descriptions et discussions d'origine restent conservées sur GitHub pendant la transition ; elles constituent des sources de provenance, pas des décisions adoptées.

## Portefeuilles thématiques

| Identifiant | Domaine | Vue GitHub conservée |
|---|---|---|
| govcheck.portfolio.governance | Gouvernance, autorité, décisions | [#78](https://github.com/Martin-PB/govcheck/issues/78) |
| govcheck.portfolio.assurance | Tranche verticale, évaluation, assurance | [#79](https://github.com/Martin-PB/govcheck/issues/79) |
| govcheck.portfolio.enforcement | Enforcement, CI, opérations | [#80](https://github.com/Martin-PB/govcheck/issues/80) |
| govcheck.portfolio.formal | Modèles formels et cycle de vie | [#81](https://github.com/Martin-PB/govcheck/issues/81) |
| govcheck.portfolio.bootstrap | Bootstrap, paquet, distribution | [#82](https://github.com/Martin-PB/govcheck/issues/82) |
| govcheck.portfolio.research | Références, état de l'art, provenance | [#83](https://github.com/Martin-PB/govcheck/issues/83) |
| govcheck.portfolio.collaboration | Collaboration multi-agents et attribution | [#84](https://github.com/Martin-PB/govcheck/issues/84) |
| govcheck.portfolio.quality | Schémas, fixtures, qualité documentaire | [#85](https://github.com/Martin-PB/govcheck/issues/85) |

## Dispositions importantes

- #41 est le fil de décision sur la révision de gouvernance applicable ; #86 porte la formalisation technique. Le compte rendu bilingue 0008 consigne les onze choix explicitement sélectionnés par le propriétaire ; ils restent des entrées de conception arrêtées, mais leur adoption normative est un acte distinct réservé à cette même autorité. Les PR #90, #96 et #98 sont intégrées dans `main` (Architectures 0031–0033). Le modèle de reprise/rollback de l'Architecture 0035 et la Spécification 0007 proposée sont maintenant préparés dans la PR de remplacement [#123](https://github.com/Martin-PB/govcheck/pull/124), empilée sur le dossier du métamodèle [#122](https://github.com/Martin-PB/govcheck/pull/122). La PR #122 établit le principe selon lequel toute correspondance sémantique utilisée dans un raisonnement doit être formellement démontrée ; la Spécification 0007 applique cette exigence à l'identité commune de candidats VCS. Les modèles restent des abstractions finies distinctes ; les limites restantes incluent le multi-écrivain distribué, la durabilité d'un stockage concret, les adaptateurs VCS exécutables, la résolution des conflits, la fraîcheur complète des preuves, l'acceptation structurée du risque, les tests de conformité et le raffinement de l'implémentation. #41 n'est pas adopté par ce travail technique.
- #33 reste un candidat atomique, sans décomposition artificielle.
- #46 est considéré terminé à la suite de la PR #39 fusionnée et de l'ADR 0005 ; sa clôture GitHub est différée jusqu'à l'acceptation de la migration du registre.
- #61 est un doublon historique remplacé par #62.
- **#62 — Bootstrap des dépôts existants :** les PR #267 et #268 ont renforcé la sécurité des chemins et la propriété des fichiers suivis au rollback ; la PR #270 a ajouté une mise à niveau explicite, limitée aux fichiers GovCheck non modifiés ; la PR #282 lie aussi le plan d'installation à sa cible et à ses capacités. Restent les migrations de schéma/profil, les fixtures multi-versions sur dépôts hétérogènes, la reprise après panne partielle et des garanties transactionnelles plus fortes. L'issue reste ouverte.
- #75 reste ouvert jusqu'à la décision formelle d'adoption de l'architecture 0028 et du registre.
- Les issues historiques #23, #26, #30, #35 et #37 restent liées comme provenance. Leur fermeture antérieure ne signifie pas que toutes leurs recommandations ont été adoptées.
- **#50 — Évaluations asynchrones et courses :** la PR #289 ajoute le modèle candidat `GovCheckLifecycleAsync`, avec démarrage/fin/annulation distincts, instantanés exacts du tuple et des preuves, rejet d'une fin tardive et séparation des rôles auteur/évaluateur/réviseur. TLC 1.7.4 explore 5 858 états distincts sans contre-exemple. Le périmètre reste borné à une exécution active, une obligation et un historique limité ; aucun raffinement du modèle atomique n'est revendiqué. La [note de recherche bilingue](../research/lifecycle-async-evaluation-2026-12-04.fr.md) consigne les limites et la suite prévue ; #50 reste ouverte.

## Règles de migration

Les issues #40 et #78–#85 restent ouvertes comme vues de navigation/coordination. Les issues individuelles restent des adaptateurs de coordination pendant la transition. Aucun contenu, commentaire ou historique source n'est supprimé. La clôture d'une issue exige une résolution typée et un lien vers le résultat, successeur ou enregistrement canonique ; l'import seul ne suffit pas.

La priorité, l'ouverture, l'assignation, la colonne Projects et la relation parent/enfant ne confèrent jamais d'autorisation. Le registre du dépôt est l'autorité documentaire ; une modification GitHub ne le remplace pas silencieusement.

Les modifications du registre doivent passer par une branche/canal de changement, une revue d'un candidat exact et un événement ajouté au journal. Le journal est append-only par politique, mais son application automatique, la réplication indépendante et les protections anti-altération ne sont pas encore implémentées.


## Issue #86 — mise à jour de l'avancement technique — 2026-11-10

Les onze choix sélectionnés par l'autorité racine restent des entrées techniques arrêtées ; aucune nouvelle délibération ni adoption normative n'est impliquée. La PR #98 ajoute le modèle borné des évaluateurs, exceptions et révocation (Architecture 0033). La PR #99 ajoute le modèle distinct de durabilité, reprise et rollback du journal canonique (Architecture 0035) : le modèle fini exact a réussi SANY/TLC avec 178 549 états générés / 38 434 distincts, zéro restant, six invariants et `AppendOnly` (WP-EVT-000012). Ces résultats n'établissent ni l'implémentation ni la durabilité en production. Restent notamment la conception et l'implémentation réelles du journal/persistance, l'intégration compare-and-append, les sémantiques de stockage résistantes aux pannes, les adaptateurs de provenance Git/Pijul et la réconciliation des répliques divergentes, les tests de conformité exécutables et les éléments de raffinement. #86 reste ouverte.


## Issue #86 — contrat de protocole du journal proposé — 2026-11-10

Une Spécification 0007 bilingue et indépendante des technologies est proposée dans la PR #100. Elle définit l'identité et l'enveloppe des événements du journal, compare-and-append, le commit durable et les nouvelles tentatives idempotentes, la reprise après panne, la distinction des actes d'évaluation/autorisation/publication, les adaptateurs VCS limités à la provenance, la réconciliation des répliques, le vocabulaire des résultats bloquants et douze scénarios sémantiques de conformité. Elle ne sélectionne volontairement ni moteur de stockage, ni sérialisation, ni schéma de hachage/signature, ni produit de consensus, ni VCS ou forge. Le contrat reste proposé à la revue et n'est pas adopté normativement. Il doit guider les fixtures exécutables de conformité et les travaux d'implémentation ultérieurs ; #86 reste ouverte.


## Issue #86 — précisions proposées après revue — 2026-11-10

La PR [#104](https://github.com/Martin-PB/govcheck/pull/104), empilée sur la PR #100, traite des lacunes relevées dans le protocole de journal proposé : identité explicite du périmètre sans fixer la cardinalité dépôt/domaine, liaison de la genèse à l'ancre de confiance, propriétés minimales d'intégrité/authenticité, sémantique exacte et rétention des clés d'idempotence, ainsi que références primaires [R-194](../references.fr.md#r-194), [R-195](../references.fr.md#r-195) et [R-196](../references.fr.md#r-196). Elle corrige aussi la description EN/FR de l'Architecture 0035 sur la différence entre l'hypothèse d'équité et les propriétés de vivacité effectivement vérifiées. Il s'agit uniquement de précisions techniques ; la Spécification 0007 reste proposée et aucune adoption normative ni implémentation n'est revendiquée. #86 reste ouverte.

## Réconciliation de l'intégration #41 / #86 — 2026-11-11

- **#41 :** reste ouverte au stade `needs-decision`. Les onze choix figurent dans le [compte rendu 0008](../decisions/0008-governance-applicability-arbitration-session.fr.md) comme choix de séance ; aucune adoption normative n'est intervenue et l'Architecture 0023 n'est pas modifiée.
- **#86 :** reste ouverte au stade `in-progress`. La PR [#90](https://github.com/Martin-PB/govcheck/pull/90) est fusionnée dans `main` au commit `5af21e58ef597480061a2712aaf94a3e2980ba7f`), la PR [#96](https://github.com/Martin-PB/govcheck/pull/96) au commit `934000a73aa0f34acd9b692b072d29b7877a8f2b`), et la PR [#98](https://github.com/Martin-PB/govcheck/pull/98) au commit `a9ea85796e9864296bef4c0ff33d174d63dc3b75`.
- **PR #99 :** GitHub la marque fusionnée dans l'ancienne branche `work/issue-86-governance-controls-model`, pas dans `main`. Sa tête `e9a57ad63f223a2d934e9ec44f272b4684499dbd` diverge de `main` (48 commits en avance, 1 en retard ; base commune `502e43d4ea55a4a5beec07573dab80c69a6796a0`). Le modèle de reprise/rollback n'était donc pas intégré à `main`.
- **Propositions empilées :** la PR [#100](https://github.com/Martin-PB/govcheck/pull/100) reste ouverte/non-draft, basée sur `work/issue-86-journal-recovery-model` ; la PR [#104](https://github.com/Martin-PB/govcheck/pull/104) reste ouverte/non-draft, basée sur `work/issue-86-journal-protocol-spec`. Aucune des deux n'est fusionnée dans `main`.
- **Dernière validation enregistrée de la PR #104 :** l'exécution [42891011411](https://github.com/Martin-PB/govcheck/actions/runs/42891011411) a échoué au contrôle hors ligne d'intégrité des références (17 erreurs, 8 avertissements) ; l'alignement du package et le contrôle GovCheck report-only ont réussi. Les défauts portaient sur l'index thématique et les backlinks R-194 à R-196, le backlink [R-107](../references.fr.md#r-107) obsolète, les mentions non liées et l'écart de citations EN/FR. Le présent candidat corrige ces défauts documentaires. Aucune nouvelle exécution Actions n'a été déclenchée.
- **Candidat courant :** la [PR #107](https://github.com/Martin-PB/govcheck/pull/107) est ouverte, non-draft, cible `main` et est actuellement mergeable ; la branche `work/issue-41-formalization-reconciliation` transporte les artefacts #99/#100/#104 et réconcilie les documents bilingues, modèles, références et registre. Aucune issue n'est fermée, aucune adoption normative n'est inférée et aucune implémentation n'est revendiquée.
- **Références du protocole :** [R-194](../references.fr.md#r-194), [R-195](../references.fr.md#r-195) et [R-196](../references.fr.md#r-196).


## Avancement — #45 enforcement de la frontière d'acceptation

Le modèle borné de frontière d'acceptation, le contrat de décision authentifiée, le vérificateur détaché et le gate local Git pre-receive avec tests d'intégration existent désormais (Architectures 0037–0039 ; Spécification 0010). Le ruleset réel `Protection Main` (ID `28251664`, instantané en lecture seule du 30-11-2026) est actif, limité à la branche par défaut et exige les pull requests. Il a `required_approving_review_count=0`, `require_extra_approval_for_unattributed_changes=true`, une règle de checks requis avec une liste vide, une fraîcheur non stricte et aucun acteur de bypass. L'endpoint de protection classique renvoie HTTP 403 à l'intégration ; cela ne prouve pas l'absence de protection classique. Le contrôle d'approbation séparé signalé par le mainteneur n'est donc ni confirmé ni contredit par cette seule lecture. Aucun rejet GitHub réel n'est démontré et aucun paramètre n'a été modifié. Prochain incrément : source de check autorisée et tests réels de rejet de référence protégée/bypass. L'enforcement distant Pijul reste distinct. L'issue #45 est canonique ; le doublon #152 a été fermé. Recherche : [EN](../research/acceptance-boundary-enforcement-2026-11.md) / [FR](../research/acceptance-boundary-enforcement-2026-11.fr.md), Architecture 0037 EN/FR, Spécification 0010 EN/FR. Les sources [R-221](../references.fr.md#r-221), [R-222](../references.fr.md#r-222), [R-223](../references.fr.md#r-223), [R-224](../references.fr.md#r-224) et [R-225](../references.fr.md#r-225) sont cataloguées.

## Source SACM — provenance du digest

La première capture source-native du métamodèle OMG SACM 2.4 Beta 1 réutilise la valeur de comparaison SHA-256 publiée par l'audit indépendant [R-128](../references.fr.md#r-128) et les règles de multiplicité UML 2.5 de [R-220](../references.fr.md#r-220). Le workflow GovCheck l'a vérifiée sur les 524 243 octets téléchargés depuis l'URL officielle (exécution [43444619765](https://github.com/Martin-PB/govcheck/actions/runs/43444619765)). La branche d'implémentation est [PR #126](https://github.com/Martin-PB/govcheck/pull/126) ; l'inventaire MOF/XMI et les correspondances dérivées de la source restent à réaliser.


## État de l'intégration source-native SACM

La PR #126 est fusionnée. L'incrément suivant produit un inventaire structurel XMI lié à la source OMG SACM 2.4 Beta 1 épinglée par digest. Le résultat est décrit dans le [rapport bilingue d'inventaire structurel](../research/sacm-xmi-structural-inventory.fr.md), généré par [`scripts/parse-sacm-xmi.py`](../../scripts/parse-sacm-xmi.py) et résumé dans [`metamodel-inventory-summary.json`](../../formal/sources/sacm-2.4-beta1/metamodel-inventory-summary.json).

L'inventaire recense 1 616 identifiants XMI uniques, 121 classes, 121 associations, 355 propriétés, 167 généralisations, 8 énumérations, 37 littéraux et 40 contraintes. Il compte 1 371 références internes résolues, 63 références externes conservées et aucune référence interne non résolue parmi les attributs reconnus.

Il s'agit d'une extraction structurelle, pas d'une interprétation sémantique UML/MOF, d'une preuve de raffinement du parseur ou d'une correspondance vers GovCheck. La comparaison PDF/XML, les conflits de source, les preuves de raffinement et les correspondances sémantiques restent ouverts. La PR de cet incrément est non normative ; l'issue #73 reste ouverte.


## Nouveaux chantiers ouverts — 2026-11-13

- **[#130 — Reproduction de la critique externe #129](https://github.com/Martin-PB/govcheck/issues/130)** : reproduire et qualifier les constats sur la révision source exacte, y compris tests Python, TLA+/TLC, Lean et enforcement CI. Le triage bilingue sur sources est préparé ; les exécutions restent à reproduire.
- **[#131 — Sémantiques probabilistes, floues et risque assumé](https://github.com/Martin-PB/govcheck/issues/131)** : proposition technique terminée et issue clôturée comme livrable non normatif. Recherche bilingue, le catalogue central de références, distinction PEAK/évaluation/traitement/acceptation et prototype Lean rationnel exact avec 17 théorèmes vérifiés sans dépendance axiomatique. Aucune adoption du métamodèle, aucun score universel ni politique d'acceptation n'est impliqué.

### Avancement — décision transversale et risque PEAK

L'Architecture 0013 EN/FR présente un chemin de traçabilité sans décision terminale et définit la décision comme objet transversal de premier rang. L'Architecture 0025 EN/FR distingue le risque assumé PEAK de l'évaluation, du traitement, du risque résiduel et de l'acceptation autorisée [R-193](../references.fr.md#r-193). Voir l'[addendum de recherche bilingue](../research/decision-and-assumed-risk-crosscutting-2026-11.fr.md). Ces éléments restent des propositions.



- **[#44 — Attestation interopérable](https://github.com/Martin-PB/govcheck/issues/44)** : PR #154 fusionnée ; profil in-toto/DSSE, schéma et constructeur de Statement disponibles. La vérification cryptographique détachée, les racines de confiance et l'association signataire/rôle restent à implémenter.
- **[#45 — Frontière d'acceptation](https://github.com/Martin-PB/govcheck/issues/45)** : PR #153 a livré un prototype borné et PR #157 le backend de journal local ; l'issue reste ouverte. La protection Main actuelle bloque suppression et mises à jour non fast-forward, sans exiger encore PR/checks ; l'authentification des décisions/reçus et leur intégration à la barrière réelle restent à démontrer.
- **[#155 — Journal canonique local](https://github.com/Martin-PB/govcheck/issues/155)** : PR #157 fusionnée. Backend SQLite local, genesis explicite, append compare-and-append, reçus durables idempotents, vérification de chaîne, CLI et tests hors ligne. Les identités Git/Pijul typées et l'intégration #44/#45 restent à faire ; aucun service hébergé n'est requis.

- **[#118 — Adaptateur natif de portefeuille pour les forges](https://github.com/Martin-PB/govcheck/issues/118)** : première tranche GitHub REST v3 terminée par les PR #119–#121 fusionnées. Adaptateur stdlib-only, tests hors ligne, identifiants de registre canoniques, lecture des checks/protections, writes explicites et capacité de bootstrap. GitLab/Gitea/Forgejo et synchronisation bidirectionnelle restent hors périmètre de cette tranche.

- **[#158 — Vérificateur DSSE détaché](https://github.com/Martin-PB/govcheck/issues/158)** : PR #159 fusionnée. Fournisseur Ed25519/OpenSSL facultatif, politique de confiance et clés/binaires épinglés, validité/révocation, liaisons candidat/politique, parsing DSSE canonique strict et tests synthétiques positifs/négatifs. L'intégration à l'évaluateur/barrière et les opérations de confiance restent à faire ; aucune revue indépendante réelle n'est revendiquée.

### Avancement — provenance historique (issues #64–#66)

- **Issue #64 — Agent Package Manager :** identité Microsoft APM confirmée à la page 174 du PDF historique ; entrée informative [R-246](../references.fr.md#r-246) proposée dans la PR #232.
- **Issue #65 — EPIC :** aucune occurrence dans le texte indexable du PDF ; seule la mention « décision EPIC » dans une réflexion DMN/PEAK antérieure est connue. Expansion et provenance restent inconnues.
- **Issue #66 — Tarski :** pages 143 et 146 ; le projet ou l'outil visé n'est pas identifié. Aucun homonyme n'est adopté comme référent.

### Avancement — conception de la barrière CI agrégée (#55)

- **[#55 — Architecture de la barrière CI agrégée](../architecture/0041-aggregate-ci-gate-design.fr.md)** : conception EN/FR terminée. Elle compare les checks individuels, le workflow agrégateur inconditionnel, le vérificateur indépendant et la validation locale ; définit la sélection des préoccupations, les résultats PASS/FAIL/UNKNOWN/NOT-APPLICABLE, les risques de jobs ignorés, le déclencheur `merge_group`, la frontière de confiance et les commandes locales. Aucun workflow ni paramètre de ruleset n'a été modifié. Une autorisation explicite distincte reste nécessaire avant implémentation.


### Avancement — justification d'assurance typée (#69)

- Architecture 0042 EN/FR et profil machine-vérifiable proposés : schéma du graphe, fixture mixte synthétique, auditeur sémantique et tests adversariaux. PR #250 ajoute un invariant TLC vérifiant la même correspondance méthode/type pour le fixture à deux revendications ; SANY/TLC et les autres checks passent. Les rattachements directs sont vérifiés, sans réinterpréter le test de la sous-revendication comme preuve de la revendication parente. Le profil reste non normatif ; l'équivalence pour des graphes JSON arbitraires et l'arbitrage du contrat restent ouverts.


### Avancement — corpus adversarial v1.9.0 (#72)

- **AC-019 / AC-024 — rapports d'axiomes Lean :** l'auditeur vérifie que chaque directive `#print axioms` des rapports sélectionnés a exactement une entrée dans la sortie capturée ; il rejette les déclarations absentes, ambiguës, dupliquées ou non demandées. Le workflow audite le rapport principal, les rapports de composition, de risque, le mapping indexé par instance et le fixture hostile. La complétude reste relative aux directives explicites, pas à l'inventaire automatique de tous les modules importés.
- **AC-022 — enveloppe d'exécution :** corpus v1.8.0 épinglé sur `9a519db4a65bea115994435898ea70296984900a` ; les tests ajoutent le rejet structuré des types de profil malformés et des limites de scratch booléennes. Cela reste une validation d'enveloppe, pas un test de sandbox.
- **AC-025 — délais des jobs CI :** PR #284 fusionnée ; l'audit rejette désormais les déclarations `timeout-minutes` dupliquées, y compris lorsqu'une première valeur respecte la limite et qu'une seconde la dépasse. Le corpus v1.9.0 lie ce cas à un test de régression. Cela corrige une ambiguïté du parseur contraint, sans authentifier la CI ni isoler les processus.


### Avancement — isolation des contrôles candidats (#218)

- **Architecture 0043 EN/FR** formalise le contrat d'exécution : frontière de confiance, comparaison des mécanismes, profils P0–P3, enveloppe d'exécution, états de résultat, traitement des artefacts/caches et matrice de tests adversariaux. Le dossier de recherche est actualisé avec les sources officielles GitHub Actions, Docker et gVisor ([R-263](../references.fr.md#r-263), [R-264](../references.fr.md#r-264), [R-265](../references.fr.md#r-265), [R-266](../references.fr.md#r-266), [R-267](../references.fr.md#r-267)). PR #252 corrige le traitement fail-closed des types de profil malformés et des budgets booléens ; PR #253 actualise AC-022 dans le corpus v1.8.0. P0 (aucune exécution) reste le défaut recommandé ; aucun sandbox, runner ou profil universel n'est adopté. Les décisions de plateforme, réseau/secrets et budgets restent ouvertes.


### Avancement — audit des branches (#76)

- Snapshot 2026-12-04 : 94 refs observées, 0 PR ouverte parmi les 100 derniers enregistrements consultés. 85 refs associées à des PR fusionnées restent en revue seulement ; 4 branches de PR fermées sans fusion sont conservées (7 à 26 commits en avance) ; 4 branches sans association sont classifiées individuellement. Les comparaisons exactes identifient le travail unique à préserver sur le replay TLC (+8/−263), l'instantané d'inventaire (+3/−6) et les quatre têtes de PR non fusionnées. Deux refs sans association ont 0 commit en avance, mais nécessitent encore une décision propriétaire et une vérification finale de l'arbre/des références. Nouvel inventaire [EN](../maintenance/branch-audit-2026-12-04.md) / [FR](../maintenance/branch-audit-2026-12-04.fr.md). Aucune suppression ; approbation explicite du propriétaire toujours requise.


### Avancement — enveloppe d'exécution candidate (#218 / AC-022)

- Ajout d'un schéma JSON proposé, d'un fixture P0 sans exécution et d'un auditeur sémantique qui ne lance jamais de code. Les tests couvrent secrets, egress, montages/sockets hôte, budgets, consentement, downgrade et worker éphémère. AC-022 est désormais `tested-unit` pour l'enveloppe seulement ; aucune charge hostile ni backend n'a été exécuté, le déploiement reste non démontré. Architecture 0043 et issue #218 restent ouvertes pour les décisions et tests plateforme.
- PR #279 est fusionnée (`5a16e166f236019b76dc9d533bca6c843679731b`) : les 15 jobs hébergés déclarent désormais un délai de 5 à 30 minutes et l'audit refuse les délais absents ou supérieurs à 45 minutes. Cette limite borne uniquement la durée murale ; elle ne confine ni mémoire, ni CPU, ni arbres de processus, ni disque, ni réseau. Elle ne constitue pas un sandbox et ne démontre aucune exécution isolée.
