# Vocabulaire RDF GovCheck des profils de correspondance sémantique v1

**Statut :** vocabulaire descriptif implémenté ; non opératoire. Il sérialise les métadonnées des profils candidats. Il ne constitue pas l'ontologie canonique de GovCheck et n'adopte aucune correspondance entre une relation source et une relation GovCheck.

## Périmètre du vocabulaire

Le vocabulaire définit uniquement trois classes de nœuds de métadonnées :

- `gc:SemanticMappingProfile`
- `gc:SourceRelation`
- `gc:CandidateRelation`

Ses déclarations de domaine et portée RDFS classent ces nœuds de métadonnées à partir de leurs identifiants descriptifs et de leurs liens. Elles ne définissent pas le sens des relations SACM, PROV-O, GSN, SysML, ReqIF ou OSLC. Les identifiants de relations sources, QName, noms des types d'extrémité et identifiants de relations candidates restent des littéraux.

Aucun `owl:sameAs`, `owl:equivalentProperty`, raffinement sémantique, entailment, satisfaction, preuve ou autorisation n'est affirmé. La projection n'accepte que les profils de schéma version 1 explicitement marqués `not-adopted` et déclarant préserver le contenu source natif.

## Utilisation

Le module de projection concatène ce vocabulaire aux données descriptives du profil et produit un manifeste contenant les empreintes SHA-256 du JSON source, du vocabulaire et du RDF généré :

    python3 -m govcheck.semantic_mapping_rdf formal/fixtures/semantic-mapping-profile.example.json --out profil.ttl --manifest projection.json

Le moteur Open Ontologies v2.1.0 réel et le vérificateur `oo-cert` exécutent cette projection dans le workflow d'intégration réelle. Voir [Architecture 0040](../../../docs/architecture/0040-open-ontologies-reasoning-adapter.fr.md).

Toute modification de ce vocabulaire modifie le sens ou le classement des métadonnées projetées et doit donc être examinée comme un artefact formel versionné. Ne pas modifier silencieusement v1 pour y introduire des correspondances sources opératoires.
