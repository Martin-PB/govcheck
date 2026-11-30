# Architecture 0040 — Adaptateur du moteur de raisonnement Open Ontologies

**Statut :** proposition d'implémentation ; l'adaptateur et son contrat sont soumis à examen.\n\n**Référence externe :** [R-259](../references.fr.md#r-259) dans le catalogue des références. Ce document n'adopte pas Open Ontologies comme métamodèle normatif, autorité de politique ou dépendance obligatoire de GovCheck.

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

L'adaptateur utilise un répertoire temporaire et n'accepte pas un certificat fourni par un appelant non fiable : le moteur crée les fichiers et le vérificateur configuré les évalue au cours de la même invocation. L'exécutable du vérificateur reste une ancre de confiance ; son chemin et son SHA-256 sont consignés, mais l'adaptateur n'établit pas qu'il s'agit bien du vérificateur Lean construit selon les sources attendues. Le déploiement doit épingler et gouverner indépendamment cet exécutable.

L'adaptateur traite actuellement un seul document RDF/OWL explicite. Il ne reconstitue pas un graphe depuis un répertoire, un endpoint réseau, un XMI SACM ou un JSON GovCheck. Il ne lie pas encore le certificat à un sujet de cycle de vie, à une révision de gouvernance, à un arbre de dépôt, à un contexte d'autorité ou à une position du journal GovCheck. Il s'agit donc d'un adaptateur d'analyse, pas d'une barrière d'acceptation.

## 5. Reproduction

Installer le binaire amont open-ontologies 2.1.0 et construire/installer le vérificateur Lean correspondant selon la documentation amont. Puis exécuter :

    python3 -m govcheck.open_ontologies chemin/vers/ontologie.ttl --profile owl-rl --out evaluation.json

Définir OPEN_ONTOLOGIES et OO_CERT pour indiquer des chemins d'exécutables explicites si nécessaire. Les tests simulent les deux exécutables et couvrent les cas certificat accepté, refusé, portée incomplète et version incompatible ; ils ne prétendent pas que les binaires amont ont été exécutés en CI.

## 6. Obligations suivantes

- Définir et justifier une correspondance GovCheck-vers-RDF sans effacer l'identité source de SACM ni l'autorité normative.
- Lier l'empreinte du graphe, la portée et le certificat au sujet exact du cycle de vie et au contexte de gouvernance.
- Vérifier le binaire du vérificateur par rapport à une provenance de release/build épinglée séparément.
- Ajouter des fixtures négatives : RDF mal formé, sémantique de profil incorrecte, substitution de portée et discordance certificat/entrée.
- Décider séparément si l'adaptateur appartient au package réutilisable et quels dépôts l'activent.
