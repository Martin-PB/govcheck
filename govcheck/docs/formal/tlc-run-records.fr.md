# Enregistrements durables des exécutions TLA+/TLC

GovCheck distingue l'analyse syntaxique et sémantique SANY, le model checking TLC sous une configuration finie exacte et la preuve de théorème. Un résultat TLC n'est jamais présenté comme une preuve de théorème.

Le workflow réutilisable produit un enregistrement versionné `govcheck.tlc-run-manifest/v2`, avec les sorties SANY/TLC brutes et l'empreinte de l'outil épinglé. Il lie l'identifiant et la tentative du run, l'événement et les têtes head/base de PR lorsqu'elles sont fournies, le commit checkouté, les identités Git des blobs du modèle/de la configuration/des workflows, les versions de l'outillage, la version détectée du runtime Java, les invariants/propriétés configurés, les métriques d'états/profondeur extraites, les résultats et les SHA-256/tailles en octets des rapports bruts.

Les métriques et la conclusion sont déduites de la sortie TLC réelle. Un processus qui se termine avec succès sans marqueur de fin attendu et résumé complet de l'espace d'états est classé `incomplete-or-unparsed`, et non `no-counterexample`. Une violation signalée est distinguée d'un échec du runner/de l'outil. Les contrôles configurés sont lus dans le fichier de configuration ; cela ne prouve pas la conformité de l'implémentation.

## Intégrité et frontière de confiance

Le manifeste est un **enregistrement d'intégrité non signé**, pas une attestation authentifiée. Sa vérification détecte les dérives de sources/rapports dans le même checkout ; elle ne prouve pas qui a exécuté l'outil, ne protège pas contre un runner compromis, n'authentifie pas l'artefact téléversé et ne prouve pas le raffinement du modèle vers l'implémentation.

Le workflow téléverse les rapports bruts et le manifeste dans un artefact GitHub Actions avec une rétention explicite de 90 jours. C'est une preuve CI récupérable, pas un archivage permanent. Les résultats importants qui doivent rester disponibles au-delà de cette rétention doivent être promus dans un enregistrement d'exécution versionné et revu, lié à un commit (par exemple, un document d'architecture accompagné du rapport brut exact dans une GitHub Release). Ne pas copier un résumé positif dans le catalogue stable sans identités exactes des sources/outils et limites de l'abstraction.

## Format et vérification

- Schéma : `formal/schemas/tlc-run-manifest-v2.schema.json`
- Générateur/vérificateur : script de maintenance du dépôt `scripts/tlc-run-manifest.py`
- Tests : test du dépôt `tests/test_tlc_run_manifest.py`
- Workflow réutilisable : workflow du dépôt `.github/workflows/tla-model-reusable.yml`

```sh
python3 scripts/tlc-run-manifest.py --model GovCheckLifecycle --config GovCheckLifecycle.cfg --output tlc-run-manifest.json
python3 scripts/tlc-run-manifest.py --verify tlc-run-manifest.json
```

Une vérification d'intégrité réussie signifie uniquement que le manifeste correspond aux sources checkoutées et aux octets des rapports locaux. Elle ne modifie pas la conclusion SANY/TLC et ne transforme pas le model checking en preuve de théorème.
