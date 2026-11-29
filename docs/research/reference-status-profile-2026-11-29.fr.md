# Profil candidat de statut des références

**Statut :** proposition de recherche pour l'issue #74 ; ce n'est ni un schéma de catalogue adopté ni une affectation de statut aux 187 références actuelles. **English:** [candidate reference-status profile](reference-status-profile-2026-11-29.md).

## 1. Problème et non-objectif

L'existence d'une entrée, le type de source, le nombre de citations ou son usage dans un document ne signifie pas que GovCheck adopte cette source. Le catalogue fournit actuellement provenance, usage prévu et limites, mais pas encore de statut de cycle de vie lisible par machine pour chaque entrée.

Cette proposition définit un statut distinct :
- du statut normatif propre à la source dans son domaine d'origine ;
- de l'adoption par GovCheck d'une règle ou d'un engagement précis ;
- du statut d'implémentation d'une capacité ;
- du statut d'assurance d'une affirmation ou d'un artefact.

Elle **n'affecte aucun statut** aux entrées existantes et ne modifie aucun engagement normatif. Les exemples ci-dessous sont uniquement des enregistrements candidats illustratifs.

## 2. Vocabulaire de statut proposé

| Statut | Signification | Garde minimale |
|---|---|---|
| `normative-for-commitment` | Un engagement GovCheck précis s'appuie explicitement sur une clause/version déterminée de la source. | Décision adoptée, identité de l'engagement, portée, révision source et événement d'effet requis. Jamais global ni déduit d'une citation. |
| `decision-informing` | La source informe une recherche ou une décision ; elle n'est pas adoptée en elle-même. | Justification et provenance traçable du catalogue/de la source. |
| `candidate` | La source ou son interprétation est évaluée pour une question/profil déterminé. | Contexte candidat et frontière explicitement non-opérationnelle. |
| `rejected` | Un usage/adoption proposé a été examiné et rejeté. | Décision/événement de rejet et justification ; conserver source et historique. |
| `historical-withdrawn` | L'entrée est conservée pour la provenance mais n'est plus actuelle pour l'usage indiqué. | Événement de retrait, statut précédent et références successeurs (éventuellement vides) ; ne jamais supprimer l'identité historique. |

Le statut s'applique à **l'usage de la référence par GovCheck**, pas à la publication source dans son ensemble. Une source peut informer une décision pour une question et être candidate pour une autre ; si cette distinction est importante, créer des enregistrements de statut distincts et bornés plutôt que réécrire l'historique.

## 3. Forme de l'enregistrement et transitions

Le schéma JSON candidat est [reference-status-record-v1.schema.json](../schemas/reference-status-record-v1.schema.json). Un enregistrement lie :
- l'identifiant stable `referenceId` et la justification du statut ;
- la révision/chemin/ancre exacts du catalogue et la version source si connue ;
- l'auteur de l'enregistrement, l'identité de l'événement et sa révision ;
- un historique append-only des statuts.

Les champs spécifiques sont requis conditionnellement :
- statut normatif : décision adoptée, engagement, portée et événement d'effet ;
- statut candidat : contexte d'évaluation ;
- statut rejeté : décision de rejet ;
- statut retiré : événement de retrait, statut précédent et relation de successeur conservée.

Règle de transition proposée : chaque changement ajoute un élément d'historique lié à un événement autorisé ; il ne modifie ni n'efface le statut antérieur. Le statut `normative-for-commitment` n'est permis qu'après adoption de la décision d'engagement par l'autorité GovCheck actuelle. Ce profil ne décide pas de toutes les transitions possibles dans les futurs régimes de gouvernance.

## 4. Réconciliation avec le catalogue

Un futur validateur déterministe devrait exiger :
1. un enregistrement de statut par ID de catalogue, sans ID inconnu ;
2. les mêmes ID et ancres dans les catalogues EN/FR ;
3. la résolution de la révision du catalogue et de l'ancre de chaque entrée ;
4. la résolution de chaque backlink vers un document qui cite réellement l'entrée ;
5. la validité des champs conditionnels et de l'historique ;
6. la conservation des entrées retirées/rejetées, avec liens vers les successeurs connus ;
7. la résolution de chaque statut normatif vers une décision adoptée et un engagement/une portée précis.

Une citation n'est pas une transition de statut. La suppression d'une citation ne justifie ni la suppression d'une référence ni son passage à rejetée/retirée. Inversement, une entrée peut informer une décision même si peu de documents la citent.

## 5. Enregistrements d'exemple

[Les exemples lisibles par machine](reference-status-examples-2026-11-29.json) illustrent deux sources comme « décision-informante ». Ils n'affectent aucun statut canonique ; le registre est explicitement candidat et lié à l'instantané du catalogue utilisé lors de sa préparation.

## 6. Travaux résiduels

- Examiner/adopter le vocabulaire et le schéma par l'autorité applicable.
- Classer individuellement chaque référence actuelle ; ne pas affecter un statut en masse par inférence.
- Ajouter un registre complet et un validateur déterministe des catalogues EN/FR, ID et backlinks.
- Définir les événements autorisés de transition et la réconciliation de l'historique avec le journal canonique.
- Préserver la distinction entre provenance source, adoption GovCheck, implémentation et assurance.

Le validateur est désormais exécuté dans le workflow GovCheck report-only sur le sous-ensemble d'exemples uniquement ; les dérives de schéma/instantané font échouer ce job CI. Il n'applique pas une politique de statut des références. Tant que le registre complet et les événements de transition autorisés n'existent pas, le catalogue actuel reste la bibliographie source ; ce profil candidat n'est pas une règle d'application.
