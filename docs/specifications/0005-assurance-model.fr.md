# Spécification 0005 — Assurance, affirmations et preuves

**Statut :** architecture proposée, prête pour revue. **English:** [0005](0005-assurance-model.md).

## Objet et vocabulaire

Indiquer exactement ce qui est établi, par quelle méthode, sur quel sujet/état et sous quelles hypothèses. Ne jamais confondre exécution de tests, model checking, preuve de théorème, conformité de l'implémentation, fidélité normative et acceptation sous un « vérifié » générique.

Chaque dossier distingue affirmation (proposition réfutable et bornée), argument, preuve (résultat d'une méthode/outil), hypothèse, contexte, limite/réfutation possible et décision autorisée. Une affirmation sur un modèle ne porte pas sur le programme sans argument de conformité distinct.

## Classes de méthodes non interchangeables

Les classes de méthodes sont l'axe principal ; le mot « niveaux » est réservé au seul sous-ensemble empirique (SLSA, Common Criteria EAL et DO-178C DAL utilisent « levels » sur d'autres axes).

Pour la reconstruction détaillée de ces distinctions (auto-certification vs vérification, témoignage vs preuve, les trois questions d'assurance, statuts des preuves), voir l'enregistrement d'architecture [0010 — Assurance, témoignage, preuve et conformité](../architecture/0010-assurance-proof-and-conformance.fr.md), qui complète cette spécification sans la remplacer.

### Classe 1 — Exécution empirique (sous-niveaux)

| Sous-niveau | Exemples | Établit | N'établit pas |
|---|---|---|---|
| 1a. Tests unitaires | assert_eq!, Vitest | Le comportement attendu sur les cas exécutés | Toute généralité au-delà |
| 1b. Tests d'intégration | plusieurs composants exécutés ensemble | Le chemin fonctionnel testé fonctionne | La composition complète du système |
| 1c. Tests de propriétés | entrées générées, vérification d'invariants | Des propriétés tiennent sur un ensemble élargi d'entrées | Une preuve, même sur le domaine généré |
| 1d. Analyse statique | Clippy, TypeScript strict, linters | Certaines catégories d'erreurs détectées sans exécution | Le comportement réel à l'exécution |

> Une suite de tests, même très complète, n'est pas une preuve formelle.

### Classes formelles et de gouvernance

2. **Model checking :** exploration d'un modèle selon bornes/hypothèses (TLA+/TLC, Alloy, Spin, CSP/FDR pour les modèles de processus concurrents) ; ne dit rien automatiquement de l'implémentation.
3. **Vérification de programmes :** établit des propriétés du programme ou de ses spécifications dans un cadre logique précis (Kani, Verus, Dafny, Lean).
4. **Preuve de théorème :** vérification d'une dérivation dans une logique/noyau (Lean, Coq, Isabelle) ; consigner axiomes, imports, hypothèses et échappements.
5. **Conformité de l'implémentation :** relation et méthode explicites de raffinement/conformité entre programme et spécification.
6. **Fidélité normative :** traçabilité entre règles approuvées, IDs formels et projections humaines fidèles.
7. **Acceptation :** décision de gouvernance pour un candidat exact ; ne prouve pas que toutes les affirmations sont vraies.

B et Z sont également des notations candidates de spécification/raffinement formels ; CSP/FDR est une famille d'algèbre de processus et de model checking pour la concurrence. Ces méthodes complètent les classes précédentes sans être interchangeables avec le model checking, la vérification de programmes, la preuve de théorèmes, la conformité de l'implémentation, la fidélité normative ou l'acceptation. Voir [R-89](../references.fr.md#r-89), [R-90](../references.fr.md#r-90) et [R-91](../references.fr.md#r-91).

## Chaîne de conformité prouvable (langage naturel → formel → implémentation)

La conformité à un texte en langage naturel (ex. AGENTS.md) ne se déduit pas automatiquement d'un programme. Elle s'établit par une chaîne tracée :

    texte normatif → interprétation approuvée (autorité humaine compétente, datée, versionnée)
                   → spécification formelle (règle formelle à ID stable)
                   → implémentation prouvée conforme à cette spécification

- Chaque maillon est consigné dans un registre d'interprétations (ID de règle stable, révision et empreinte du texte source, approbateur, date, spécification formelle référencée).
- Prouver le dernier maillon ne prouve pas les précédents.
- GovCheck ne déclare jamais « conforme » un cas insuffisamment vérifié (l'indéterminé n'est pas un succès).
- La projection vers l'humain est déterministe : générée par script depuis les artefacts formels (diagrammes Mermaid, diagrammes de séquence issus de traces TLC), jamais produite directement par un LLM. La documentation HTML générée servie aux validateurs est un artefact versionné avec contrôle de dérive, comme le diagramme de cycle de vie.

## Enregistrement des preuves

Lier IDs stables de preuve/claims ; type et identité native immuable du sujet ; dépôt et empreintes exactes base/candidat ; révision/sémantique du paquet de gouvernance ; révision de spécification/modèle ; méthode/portée ; outil/version/configuration/invocation ; environnement, hypothèses, bornes, entrées externes ; résultat brut ou référence protégée ; résultat/date/producteur/provenance ; limites et dépendances d'invalidation. Un code retour seul ne prouve que le résultat de cette invocation.

Les claims déclarent méthodes acceptables, portée, fraîcheur et corroboration. Une preuve soutient, réfute ou laisse indécis. Les contradictions restent visibles. Les arguments décomposent les claims en sous-claims, hypothèses et preuves ; un raisonnement circulaire n'est pas présenté comme preuve.

## Méthodes formelles et socle de confiance

Pour une preuve, consigner logique, noyau/vérificateur et version, axiomes, théorèmes importés, obligations admises, fonctionnalités unsafe, oracles et reproductibilité. Si Lean est choisi, comptabiliser explicitement sorry, axiomes non examinés, unsafe, oracles natifs et confiance dans les dépendances.

Pour le model checking, consigner révision, configuration/constantes, réductions, équité, nombres d'états/transitions, bornes et complétude. Une exploration bornée/partielle n'est jamais dite exhaustive.

Pour la conformité : révisions programme/spécification, relation de raffinement, frontière d'abstraction et méthode. Pour la fidélité normative : approbateurs et traçabilité source-règle-projection.

## Provenance, confiance et fraîcheur

Hashes/signatures peuvent établir intégrité/origine sous hypothèses de clés, pas correction sémantique, autorisation ni vérité externe. Les faits externes exigent source, date de collecte, validité et classification de confiance. Divulguer le TCB : évaluateur, parseur/canonicalisation, adaptateurs VCS, vérificateurs, bibliothèques crypto, runtime et autorités distantes.

Chaque preuve déclare ses dépendances. Modification, compromission d'outil/clé, correction de source ou défaut découvert peuvent l'invalider. Conserver l'historique ; exclure les preuves invalidées des décisions actuelles sauf revalidation.

## Rapports et objectifs de conformité

Rapporter claims, statut, preuves, hypothèses, limites, état lié, provenance, réfutations non résolues et décision exacte. Distinguer non exécuté, non applicable, non pris en charge, incomplet, échoué et réussi ; éviter les scores opaques.

Une implémentation conforme lie les preuves aux états/révisions exacts, expose hypothèses/TCB, conserve contradictions et invalidations, distingue exploration bornée/exhaustive, comptabilise axiomes/noyau et exige des preuves de conformité avant toute affirmation sur le programme. Aucun moteur ni dispositif de preuve n'existe encore.

## Exemples de chaînes mixtes (illustratifs, sans adoption)

Les exemples fictifs suivants rendent concrètes les frontières entre affirmation, évidence, conformité et décision. Ce sont des enregistrements explicatifs, pas des résultats de tests GovCheck ni des règles normatives d'acceptation.

### Exemple A — chaîne mixte dont les limites sont préservées

| Enregistrement | Relation/méthode | Portée exacte | Résultat et limite |
|---|---|---|---|
| `REQ-17@r4` | Interprétation humaine approuvée d'une phrase d'exigence | Digest du document source, fragment, interprète, approbateur et date | Établit uniquement l'interprétation approuvée ; le texte naturel original n'est pas prouvé mécaniquement. |
| `MODEL-17@c8` | Formalisation de cette interprétation | Digest de la proposition, révision du modèle, hypothèses `H1,H2` et justification du mapping | Le modèle représente l'interprétation ; sa fidélité reste une affirmation distincte. |
| `PROOF-17@p2` | Vérification du théorème `M17` par le noyau Lean | Proposition exacte, version Lean/noyau, clôture des théorèmes importés et axiomes | Établit `M17` sous `H1,H2` ; ne prouve ni l'interprétation ni la correction de l'implémentation. |
| `MC-17@run9` | Model checking TLC | Module/configuration TLA+ exacts, constantes, bornes, digest outil et état d'achèvement | Aucun contre-exemple dans l'espace fini exploré ; pas un théorème non borné. |
| `TEST-17@run12` | Exécution de tests sur des cas sélectionnés de l'implémentation | Candidat exact, environnement, version des tests et jeu d'entrées | Les cas sélectionnés réussissent ; c'est un témoignage empirique, pas une preuve de raffinement. |
| `CONF-17` | Affirmation de conformité implémentation-vers-modèle | Nécessite une relation de raffinement déclarée et une méthode de conformité séparée | **Inconnu / non établi** tant que l'obligation n'est pas satisfaite. |
| `DEC-17` | Décision d'autorité sur le candidat exact | Identités candidat/base/gouvernance, autorité, portée et événement d'effet | Acte séparé ; ne se déduit pas de `PROOF-17`, `MC-17` ou `TEST-17`. |

Résumé fidèle : **« Le théorème du modèle a été vérifié par le noyau sous H1/H2 ; le model checking borné s'est terminé sans contre-exemple ; certains tests de l'implémentation ont réussi ; la conformité de l'implémentation et l'acceptation ne sont pas établies par ces résultats. »**

### Exemple B — résumé compressé invalide

Le résumé **« L'implémentation est formellement vérifiée puisque les tests passent et que TLC n'a trouvé aucun contre-exemple »** est invalide. Il confond trois sujets et méthodes : les tests portent sur des cas sélectionnés de l'implémentation ; TLC porte sur le modèle/configuration bornés exacts ; le théorème Lean porte sur la proposition et les hypothèses exactes. Aucun lien de raffinement/conformité ne les relie dans cet exemple.

### Exemple C — la provenance n'est pas une dérivation sémantique

Une assertion PROV-O `wasDerivedFrom` de `artifact-B@b2` vers `artifact-A@a5` enregistre une filiation de provenance. Elle n'établit pas que l'exigence B découle logiquement de A, que B raffine A ou que B est vraie. Une affirmation GovCheck de dérivation sémantique `derives` exige son propre profil de relation, sa règle/justification et une obligation de preuve/évidence. Préserver séparément le lien de provenance natif ([R-24](../references.fr.md#r-24), [R-102](../references.fr.md#r-102)).

### Exemple D — un verdict de vérification n'est pas une décision

Un résultat de vérification SysML `Inconclusive` ou `Error` ne doit pas être normalisé en `Pass` ou `Fail`. Le verdict source, la méthode, le sujet/configuration et le contexte restent intacts ; toute conversion GovCheck est un mapping spécifié séparément. Un verdict `Pass` n'autorise pas non plus la publication : l'acceptation est une décision liée à l'autorité (voir [R-245](../references.fr.md#r-245) pour une question grammaticale de source, pas une correction sémantique adoptée).

Ces exemples complètent [l'Architecture 0021](../architecture/0021-assurance-claims-and-freshness.fr.md) et la [Spécification 0008](0008-interoperable-assurance-attestations.fr.md). Un rapport ne peut résumer une chaîne que s'il préserve chaque hypothèse importante, sujet/révision, méthode, résultat, état de fraîcheur et lien non résolu.

## Références bibliographiques

- [R-05 — Modélisation par transitions d'états TLA+ / TLC](../references.fr.md#r-05)
- [R-07 — Niveaux d'assurance de la chaîne logicielle SLSA](../references.fr.md#r-07)
- [R-20 — Assistant de preuve Lean](../references.fr.md#r-20)
- [R-35 — Common Criteria / ISO/IEC 15408 et évaluation EAL](../references.fr.md#r-35)
- [R-36 — Assurance logicielle aéronautique RTCA DO-178C / EUROCAE ED-12C](../references.fr.md#r-36)
- [R-37 — Modélisation relationnelle et analyse Alloy](../references.fr.md#r-37)
- [R-38 — Model checking de systèmes concurrents SPIN / Promela](../references.fr.md#r-38)
- [R-39 — Vérificateur de programmes Rust Kani](../references.fr.md#r-39)
- [R-40 — Vérification Rust Verus](../references.fr.md#r-40)
- [R-41 — Spécification et vérification de programmes Dafny](../references.fr.md#r-41)
- [R-42 — Assistant de preuve Coq / Rocq](../references.fr.md#r-42)
- [R-43 — Assistant de preuve Isabelle](../references.fr.md#r-43)
- [R-89 — spécification/raffinement formels par la méthode B et Atelier B](../references.fr.md#r-89)
- [R-90 — notation de spécification formelle Z (ISO/IEC 13568)](../references.fr.md#r-90)
- [R-91 — Communicating Sequential Processes et vérification de raffinement FDR](../references.fr.md#r-91)
