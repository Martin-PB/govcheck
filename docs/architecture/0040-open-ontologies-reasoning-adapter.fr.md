# Architecture 0040 — Adaptateur du moteur de raisonnement Open Ontologies

**Statut :** implémenté comme adaptateur facultatif. Le chemin Linux moteur/vérificateur v2.1.0 est exercé en CI réelle, avec vérification des empreintes de release et tests de certificats valides et falsifiés.\n\n**Référence externe :** [R-259](../references.fr.md#r-259) dans le catalogue des références. Ce document n'adopte pas Open Ontologies comme métamodèle normatif, autorité de politique ou dépendance obligatoire de GovCheck.

## 1. Frontière de décision

GovCheck peut appeler [Open Ontologies](https://github.com/fabio-rovai/open-ontologies) comme moteur local facultatif de raisonnement RDF/OWL, au moyen d'un adaptateur de sous-processus étroit. Le moteur n'est ni intégré au code, ni embarqué, ni hébergé, ni exposé comme service MCP obligatoire. La version amont de référence est 2.1.0 (MIT) ; l'adaptateur attend cette version de CLI et consigne l'empreinte de l'exécutable.

L'adaptateur consomme un document RDF/OWL explicite. Il ne traduit pas encore les enregistrements canoniques de gouvernance de GovCheck ni SACM en RDF. Une telle traduction exige une correspondance sémantique versionnée et justifiée séparément, tout en préservant les artefacts natifs de leur source.

## 2. Contrat d'exécution

1. L'appelant fournit un document RDF/OWL et choisit un profil de règles pris en charge : rdfs, owl-rl ou owl-rl-ext.
2. L'adaptateur exécute le moteur local dans un répertoire temporaire, via son interface batch.
3. Il demande un certificat de dérivation et exige une portée déclarée complète.
4. Il appelle l'exécutable séparé oo-cert sur les fichiers d'assertions et de dérivations produits.
5. Il émet une évaluation GovCheck lisible par machine : empreinte de l'entrée, identité/version/empreinte du moteur et du vérificateur, profil, portée, volumes, sortie du vérificateur, hypothèses et limites.
6. Le code de sortie vaut 0 uniquement pour un certificat accepté, 1 pour un refus explicite et 2 pour une exécution indisponible, incomplète, incompatible ou autrement inconnue.

L'adaptateur attend par défaut Open Ontologies 2.1.0. Tout changement de version exige un examen et une dérogation explicite ; le rapport consigne la version réelle. Le vérificateur est installé et configuré indépendamment (OO_CERT ou --checker) ; il n'est ni téléchargé ni compilé silencieusement pendant une vérification de gouvernance.

## 3. Sémantique d'assurance

Le résultat pass signifie uniquement que oo-cert a accepté le certificat de dérivation selon le théorème du vérificateur et que la portée déclarée est explicitement complète. Cela ne signifie pas que les triplets assertés sont vrais, autorisés ou exhaustifs ; que les relations conceptuelles de l'ontologie sont justifiées ; que le profil choisi couvre toute la sémantique OWL ; que le moteur a fidèlement représenté chaque source externe ; ou qu'une exigence, un risque, une exception, une release ou une décision de gouvernance GovCheck est satisfaite.

Fail signifie que le vérificateur indépendant a explicitement refusé le certificat. Unknown est bloquant par défaut : outils absents, version incompatible, échec du moteur, fichiers manquants, portée incomplète ou sortie mal formée. Validation SHACL, avis de satisfiabilité, model checking et preuve de théorème restent des méthodes et résultats distincts.

## 4. Frontière de confiance et risques résiduels

L'adaptateur utilise un répertoire temporaire et n'accepte pas un certificat fourni par un appelant non fiable : le moteur crée les fichiers et le vérificateur configuré les évalue au cours de la même invocation. L'exécutable du vérificateur reste une ancre de confiance ; l'adaptateur compare désormais son SHA-256 à l'empreinte de release amont épinglée et consigne les valeurs attendue et observée. Cela établit l'identité binaire avec l'artefact publié, pas la fiabilité de la chaîne de release ni la provenance des sources/build Lean. Le déploiement doit toujours gouverner la confiance accordée à cette release amont.

L'adaptateur traite actuellement un seul document RDF/OWL explicite. Il ne reconstitue pas un graphe depuis un répertoire, un endpoint réseau, un XMI SACM ou un JSON GovCheck. Il ne lie pas encore le certificat à un sujet de cycle de vie, à une révision de gouvernance, à un arbre de dépôt, à un contexte d'autorité ou à une position du journal GovCheck. Il s'agit donc d'un adaptateur d'analyse, pas d'une barrière d'acceptation.

## 5. Reproduction

Installer le binaire amont open-ontologies 2.1.0 et construire/installer le vérificateur Lean correspondant selon la documentation amont. Puis exécuter :

    python3 -m govcheck.open_ontologies chemin/vers/ontologie.ttl --profile owl-rl --out evaluation.json

Définir OPEN_ONTOLOGIES et OO_CERT pour indiquer des chemins d'exécutables explicites si nécessaire. Les tests unitaires ordinaires simulent les deux exécutables. Un workflow GitHub Actions distinct, filtré par chemins, télécharge les artefacts Linux v2.1.0, vérifie leurs empreintes SHA-256 publiées, exécute une dérivation RDFS réelle via l'adaptateur et vérifie l'acceptation ainsi que le refus d'un certificat délibérément falsifié.

## 6. Projection RDF des profils candidats de correspondance sémantique

`govcheck/semantic_mapping_rdf.py` et le vocabulaire versionné `govcheck/formal/ontologies/semantic-mapping-profile-v1.ttl` fournissent une passerelle volontairement étroite pour le format actuel des profils de correspondance sémantique au stade recherche. Le manifeste de projection lie le JSON source, le vocabulaire et le RDF généré par des empreintes SHA-256 distinctes. Elle sérialise les métadonnées du profil dans un vocabulaire RDF propre à GovCheck, tout en préservant les identifiants et versions des relations sources, les noms de types et cardinalités des extrémités, les identifiants des relations candidates, l'applicabilité, le statut d'autorité, les empreintes/horodatages de provenance, les obligations de preuve et les limites. Les QName sources restent des littéraux : la projection ne les développe pas en IRI externes, n'affirme pas `owl:sameAs` ou `owl:equivalentProperty` et n'active aucune correspondance candidate.

La projection refuse les profils qui ne sont pas explicitement marqués `not-adopted` ou qui ne déclarent pas préserver le contenu source natif. Elle produit un manifeste liant l'empreinte JSON source à celle du RDF généré. Les déclarations de domaine et portée RDFS classent uniquement les nœuds de métadonnées de la projection (`SemanticMappingProfile`, `SourceRelation`, `CandidateRelation`). Elles n'affirment rien sur la vérité ou la sémantique de la relation source.

Reproduire la projection :

    python3 -m govcheck.semantic_mapping_rdf formal/fixtures/semantic-mapping-profile.example.json --out profile.ttl --manifest projection.json

Le workflow d'intégration réelle fait désormais raisonner Open Ontologies sur ce RDF produit par GovCheck et vérifie le certificat obtenu. Cela démontre qu'un artefact de recherche GovCheck réel peut être traité par le moteur sans promouvoir silencieusement ses correspondances candidates.

## 7. Obligations suivantes

- Définir et justifier une correspondance GovCheck-vers-RDF sans effacer l'identité source de SACM ni l'autorité normative.
- Lier l'empreinte du graphe, la portée et le certificat au sujet exact du cycle de vie et au contexte de gouvernance.
- Examiner la provenance de la release amont et la confiance accordée à sa chaîne de publication des binaires.
- Ajouter des fixtures négatives : RDF mal formé, sémantique de profil incorrecte, substitution de portée et discordance certificat/entrée.
- Décider séparément si l'adaptateur appartient au package réutilisable et quels dépôts l'activent.
