# 0043 — Contrat d'exécution contrôlée par le candidat et profils d'isolation

**Statut :** contrat de sécurité proposé ; aucun sandbox ni politique d'exécution adopté.  
**Issue :** #218.  
**Date :** 2026-11-30.  
**Recherche :** [Exécution des contrôles fournis par un dépôt](../research/check-execution-isolation-2026-11.fr.md).  
**English :** [0043 — Candidate-controlled execution contract and isolation profiles](0043-candidate-controlled-execution-contract.md).

## 1. Objectif et distinction directrice

Un candidat de dépôt peut fournir du code de build, test, scan, génération, hooks de gestionnaire de paquets et plugins. Ce code est une **charge non fiable**, pas une partie de confiance de GovCheck au seul motif qu'il est versionné dans le dépôt.

Séparer quatre actes :
1. sélectionner un contrôle et son profil d'exécution ;
2. exécuter la charge dans un environnement déclaré ;
3. collecter et valider sa sortie comme élément probant ;
4. décider si cet élément satisfait un prédicat de gouvernance/acceptation.

Un code de sortie est une observation parmi d'autres. Il ne prouve ni isolation, vérité, autorité, fraîcheur ni acceptation.

Ce document propose un contrat indépendant des plateformes et des profils de capacités. Il ne choisit pas un produit de sandbox universel et n'autorise pas l'exécution par défaut.

## 2. Frontière de confiance et invariants minimaux

La charge candidate ne doit pas partager avec l'évaluateur ou le contrôleur d'acceptation de confiance :
- clés de signature, identifiants d'écriture de forge, secrets de déploiement/cloud ou jetons privilégiés ;
- sources de l'évaluateur/politique, fichiers de politique de confiance ou configuration runner inscriptibles ;
- sockets runtime privilégiées (par ex. daemon de conteneur), sockets de contrôle hôte ou montages hôte non restreints ;
- état persistant inscriptible ou caches traversant les frontières de confiance ;
- la même autorité pour publier une décision d'acceptation.

Le plan de contrôle fournit un snapshot candidat et une requête d'exécution déclarative. Un worker séparé exécute le candidat. Un collecteur séparé traite chaque octet de sortie comme non fiable, applique un parsing borné, hache les sorties et enregistre le résultat. Le contrôleur de confiance vérifie l'enregistrement et décide de son admissibilité.

La documentation GitHub décrit comment des commandes malveillantes sur un runner peuvent exposer des secrets ou `GITHUB_TOKEN` référencés, exfiltrer des données et modifier le contenu du dépôt ; les restrictions des forks en `pull_request` dépendent de l'événement et ne constituent pas une garantie générique de sandbox ([R-266](../references.fr.md#r-266)). Un workflow privilégié `pull_request_target` ne doit pas extraire ni exécuter du code contrôlé par la PR ([R-267](../references.fr.md#r-267)).


## 2.1 État actuel des identifiants GitHub Actions (2026-12-03)

Les 20 fichiers de workflow du dépôt ont été audités quant à la persistance des identifiants de checkout :

- Les 15 étapes `actions/checkout` définissent `persist-credentials: false`, y compris les checkouts du code de confiance sur `main` et du snapshot candidat dans le workflow de reçu.
- Chaque workflow qui extrait du code du dépôt déclare `permissions: contents: read`.
- Les workflows CI ordinaires du candidat ne transmettent explicitement ni secrets du dépôt ni `GITHUB_TOKEN` aux commandes contrôlées par le candidat. Le workflow privilégié de reçu est le seul à référencer `secrets.GITHUB_TOKEN` ; il extrait le code de confiance et le snapshot candidat sans persister les identifiants, puis invoque uniquement le vérificateur de confiance sur ce snapshot.
- Les 15 jobs directement hébergés ont désormais des délais explicites de 5 à 30 minutes ; l'audit CI impose un plafond de 45 minutes à chaque job utilisant `runs-on`.
- `scripts/audit-ci-workflow-routing.py` signale désormais les permissions de contenu non limitées à la lecture, les checkouts qui persistent les identifiants et les jobs hébergés sans délai borné ou trop long. Il s'agit d'un signal de non-régression, pas d'une frontière de confiance indépendante : une PR peut modifier le workflow et le script d'audit exécutés par sa propre CI candidate.

Ces bornes temporelles ne limitent ni la mémoire, ni l'intensité CPU, ni les arbres de sous-processus, ni les sorties réseau.

La voie d'acceptation privilégiée n'est pas encore opérationnelle. À cette date, GitHub signale le workflow `GovCheck authenticated PR receipt check` en `startup_failure` pour les événements `pull_request_target`, et le ruleset actif de `main` n'exige pas ce contrôle. La CI ordinaire `pull_request` reste donc une preuve/attestation, pas une décision d'acceptation GovCheck effectivement imposée. Le dépôt ne doit pas prétendre que le seul durcissement des checkouts comble cette lacune.

## 3. Mécanismes d'isolation et TCB résiduelle

| Mécanisme | Contribution adaptée | Limite/TCB résiduel |
|---|---|---|
| Processus/utilisateur non privilégié dédié | Supprime les identifiants ambiants et sépare les permissions de fichiers ordinaires | Pas une forte frontière contre code hostile à lui seul ; descripteurs hérités, environnement et chemins hôte importants |
| Namespaces Linux + cgroups v2 | Séparent certaines vues de ressources ; imposent budgets CPU, mémoire, PID et E/S | Noyau hôte partagé ; namespaces ≠ quotas ; hiérarchie cgroup/runtime parente reste de confiance ([R-238](../references.fr.md#r-238)) |
| Landlock | Restrictions additives non privilégiées sur les chemins/accès | ABI et couverture des accès gérés variables ; pas une frontière complète syscall/réseau/ressources ([R-236](../references.fr.md#r-236)) |
| seccomp-BPF | Réduit la surface d'appels système via un filtre déclaré | Pas une politique générale de chemins, quota ou filtre de sortie complet ; architecture/correction du filtre importantes ([R-237](../references.fr.md#r-237)) |
| Conteneur OCI, de préférence rootless | Configuration standard des montages, namespaces, capacités, seccomp, LSM et cgroups ; rootless réduit les privilèges du daemon/runtime ([R-239](../references.fr.md#r-239), [R-264](../references.fr.md#r-264), [R-265](../references.fr.md#r-265)) | Noyau hôte partagé ; mode privilégié, socket daemon, montages/réseau hôte, capacités ou namespaces hérités peuvent défaire la frontière |
| Sandbox de build Nix | Limite les entrées de build et la visibilité du système de fichiers pour les opérations de build Nix | Pas toute commande arbitraire ; exigences plateforme/root et exceptions réseau des sorties fixes subsistent ([R-242](../references.fr.md#r-242)) |
| gVisor | Noyau applicatif en espace utilisateur qui limite l'exposition directe au noyau hôte | cgroups/réseau et configuration hôte restent de confiance ; pas de minimisation des secrets ni de politique egress complète ([R-263](../references.fr.md#r-263)) |
| VM/microVM jetable | Noyau invité séparé et état candidat jetable ; une microVM peut ajouter jailer et restrictions hôte ([R-240](../references.fr.md#r-240)) | Noyau/hyperviseur/superviseur hôte restent dans le TCB ; egress invité à filtrer hors invité |
| Runner hébergé éphémère | Calcul jetable et cycle de vie géré par fournisseur | Fournisseur et permissions workflow restent de confiance ; réutilisation de runner auto-hébergé crée un risque de persistance ; artefacts/caches restent non fiables |

Aucune ligne ne prouve à elle seule un sandbox sûr. Enregistrer la configuration **effective** et tester le backend/profil exact, pas seulement le nom du produit.

## 4. Profils d'exécution candidats

Ces profils sont proposés, pas des exigences adoptées.

### P0 — Aucune exécution du candidat (défaut recommandé)

GovCheck n'invoque aucune commande contrôlée par le candidat. Il peut inspecter des données déclaratives bornées et vérifier des preuves détachées provenant d'un producteur configuré indépendamment. Une preuve d'exécution manquante reste `NOT-RUN` ou `UNKNOWN`, jamais PASS par inférence.

### P1 — Exécution locale restreinte explicite

Un opérateur choisit le profil pour le développement local. Utiliser une identité non privilégiée dédiée, un environnement nettoyé, aucun secret dépôt/forge/cloud/signature, snapshot candidat en lecture seule, scratch borné, timeout de l'arbre de processus et nettoyage. Sous Linux, namespaces, Landlock, seccomp et cgroups peuvent être combinés ; ailleurs, backend nommé et limites explicites. P1 ne doit pas être décrit comme confinement fort du code hostile sans réussite des tests négatifs de la plateforme exacte.

### P2 — Worker isolé jetable (base candidate si du code public doit être exécuté)

Créer une VM/worker neuve et jetable par candidat ou lot de confiance équivalente. Garder évaluateur, politique, clés et contrôleur d'acceptation hors du worker. Par défaut, aucun secret et aucune sortie réseau. Si l'accès aux dépendances est nécessaire, utiliser un proxy/cache contraint avec destinations explicites, digests de contenu et exceptions enregistrées. Détruire worker et état inscriptible après collecte ; ne jamais réutiliser les caches contrôlés par un candidat entre frontières de confiance.

### P3 — Exécution à haut risque

Utiliser une microVM ou VM jetable d'isolation équivalente, un superviseur/jailer minimal durci, filtrage egress côté hôte et quotas par VM. Le collecteur hôte valide et hache la sortie indépendamment. Profil facultatif, justifié par le risque et la capacité opérationnelle — pas exigence universelle.

Si le backend ne peut fournir le profil demandé, GovCheck doit refuser ou retourner UNKNOWN/NOT-RUN. Il ne doit pas abaisser silencieusement vers un profil plus faible.

## 5. Enveloppe d'exécution déclarative

Une future requête d'exécution et son enregistrement de preuve doivent lier :

| Groupe | Champs minimaux |
|---|---|
| Identité | ID d'exécution ; dépôt/VCS ; révisions natives/arbre/digests candidat et base ; ref cible ; révision/digest de gouvernance/politique |
| Commande | identité/digest exécutable/outil ; argv ; répertoire courant ; entrées déclarées ; toolchain/dépendances |
| Environnement | liste d'autorisation de variables ou digest ; politique de secrets ; environnement hérité refusé par défaut ; jamais de valeurs secrètes sérialisées |
| Système de fichiers | snapshot candidat ; montages lecture/écriture ; flags ; chemins autorisés ; politique symlink ; quota scratch ; résultat nettoyage |
| Réseau | mode désactivé/liste autorisée/proxy ; DNS/egress ; identité du filtre ; destinations et justification d'exception |
| Isolation | ID/version profil/backend ; versions OS/noyau/hyperviseur/runtime ; namespaces ; ABI/règles Landlock ; digest seccomp ; capacités ; limites cgroup |
| Budgets | timeout mur ; CPU ; mémoire/swap ; PID/threads ; descripteurs ; disque/inodes ; octets réseau ; stdout/stderr ; taille artefact |
| Résultat | démarrage/achèvement ; code de sortie ; raison de terminaison ; logs bornés ; digests de sortie/preuve ; état nettoyage |
| Provenance | digest image worker ; identité runner ; version superviseur ; politique/profil exact ; producteur ; dates et intégrité |

Un enregistrement d'exécution est une preuve d'une exécution particulière. Il n'atteste pas une frontière sûre sauf si le superviseur et le profil sont indépendamment fiables et que le profil a été testé.

## 6. Sémantique des résultats

| État | Signification | Traitement d'acceptation |
|---|---|---|
| `NOT-RUN` | Aucune exécution demandée ou démarrée | Ne satisfait pas une exigence d'exécution |
| `REFUSED` | Profil/backend demandé non supporté ou indisponible | Bloquant/UNKNOWN |
| `RUNNING` | Charge non terminée | Pas encore de résultat |
| `PASSED` | Commande achevée et tous les checks/sorties validés dans le profil exact | Preuve éligible à l'évaluation de revendication seulement |
| `FAILED` | Échec déclaré de commande ou invariant requis violé | Rejeter la revendication concernée |
| `INCOMPLETE` | Sortie partielle, rapport requis absent ou collecte interrompue | Bloquant/UNKNOWN |
| `TIMED-OUT` | Budget temps dépassé | Bloquant ; jamais PASS |
| `RESOURCE-EXHAUSTED` | Budget CPU/mémoire/PID/disque/sortie dépassé | Bloquant ; conserver l'événement de limite |
| `CLEANUP-FAILED` | Worker/processus/état non détruit de manière fiable | Bloquant ; isoler/quarantainer le worker |
| `UNKNOWN` | Provenance, profil, résultat ou frontière invérifiable | Bloquant |

Un code de sortie zéro ne suffit pas. PASS exige achèvement réussi, sorties requises, structure validée, liaison candidat/politique exacte, respect des budgets et nettoyage réussi. La décision d'acceptation ultérieure reste distincte.

## 7. Traitement des sorties, caches et artefacts

- Traiter stdout, stderr, rapports de tests, fichiers de couverture, archives, caches et artefacts téléversés comme données hostiles.
- Parser avec limites de taille, profondeur, temps et décompression ; rejeter traversées de chemins, échappements symlink, clés JSON dupliquées et encodages non supportés.
- Ne pas exécuter les artefacts produits par le candidat dans un collecteur privilégié ou un job de confiance ultérieur.
- Ne pas partager de caches inscriptibles entre jobs non fiables et fiables. Si un cache est nécessaire, le lier au candidat/toolchain/profil exact, le valider comme entrée non fiable et empêcher le transport d'identifiants.
- Garder les secrets hors environnement, système de fichiers, logs, artefacts et URLs de dépendances de la charge. La redaction des secrets est une commodité, pas une frontière de sécurité.
- Collecter les sorties via un canal étroit et les hacher après passage dans le collecteur de confiance.

## 8. Tests adversariaux requis

Un backend/profil n'est pas admissible à une forte revendication d'isolation tant que sa suite de tests exacte plateforme/version ne couvre pas au minimum :

1. lire un sentinel hôte hors du système de fichiers autorisé ;
2. inspecter l'environnement et tenter de lire un sentinel secret ;
3. se connecter à un endpoint externe et tenter une exfiltration DNS/HTTP ;
4. accéder aux sockets runtime, namespaces PID/réseau hôte ou périphériques privilégiés ;
5. écrire hors scratch et s'échapper via symlink, hardlink ou traversée de chemin ;
6. persister via processus d'arrière-plan, cache ou état partagé inscriptible ;
7. épuiser budgets CPU, mémoire, PID, disque, inode, descripteurs et sortie ;
8. terminer/suspendre la charge et vérifier timeout/nettoyage des processus ;
9. remplacer, tronquer ou empoisonner un artefact et vérifier son rejet par le collecteur ;
10. tenter de modifier évaluateur, politique, matériel de signature ou décision d'acceptation.

Les cas positifs doivent montrer que des commandes déclarées ordinaires fonctionnent sans élargir les permissions. Les tests rapportent plateforme/backend/ABI et limites exactes. Une réussite sur une plateforme ne démontre pas une garantie portable.

## 9. Frontière de gouvernance et décisions non résolues

Ce document :
- n'active pas l'exécution du candidat dans GovCheck ;
- ne rend pas Docker, Nix, Landlock, gVisor, Firecracker ou un fournisseur hébergé obligatoire ;
- n'autorise ni réseau, ni secrets, ni caches persistants ;
- ne prétend pas que le workflow GitHub Actions actuel est un sandbox ;
- ne transforme pas hooks/runners locaux en frontière d'enforcement.

La conception recommandée est P0 comme repli universel et P2 lorsque du code candidat public doit s'exécuter. L'adoption par le mainteneur reste requise pour le profil par défaut, le vocabulaire des profils, la matrice de plateformes, la politique de budgets et la possibilité d'exiger un profil selon le niveau d'assurance du dépôt.

L'issue #218 reste ouverte pour ces décisions et pour l'implémentation/tests négatifs sur une plateforme choisie. En attendant, la frontière d'exécution GovCheck est **sans revendication de sandboxing**.

## 10. Références

- [R-236–R-242 — contrôles Linux, OCI, Firecracker, runners GitHub et Nix](../references.fr.md#r-236)
- [R-263 — modèle de sécurité gVisor](../references.fr.md#r-263)
- [R-264 — mode rootless Docker](../references.fr.md#r-264)
- [R-265 — seccomp Docker](../references.fr.md#r-265)
- [R-266 — runners GitHub Actions compromis](../references.fr.md#r-266)
- [R-267 — usage sécurisé de pull_request_target](../references.fr.md#r-267)


## 11. Enveloppe machine-vérifiable — tranche proposée

Le schéma [`candidate-execution-request.schema.json`](../../formal/schemas/candidate-execution-request.schema.json) et le fixture P0 [`candidate-execution-request.example.json`](../../formal/fixtures/candidate-execution-request.example.json) rendent l'enveloppe d'exécution vérifiable par JSON Schema. L'auditeur [`audit-candidate-execution-request.py`](../../scripts/audit-candidate-execution-request.py) vérifie la cohérence du profil demandé/effectif (pas de downgrade silencieux), l'absence de secrets, la politique réseau, l'entrée candidat en lecture seule, l'absence de montages/sockets hôte, les budgets positifs, le consentement explicite et l'image/worker éphémère pour P2/P3.

L'auditeur indique toujours `executionPerformed=false` et `executionAuthorizedByAuditor=false`. Les tests synthétiques rejettent notamment secrets, wildcard réseau, worker P2 non éphémère, budget manquant, montage hôte, commande P0 et profil rétrogradé. Cela teste le **contrat d'enveloppe**, pas un sandbox ni un runner réel. AC-022 passe à `tested-unit` ; le déploiement reste `not-demonstrated` et l'issue #218 reste ouverte.
