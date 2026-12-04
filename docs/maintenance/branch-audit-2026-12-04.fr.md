# Inventaire des branches et candidats à revue de nettoyage — 2026-12-04

**Statut :** instantané API en lecture seule et comparaisons d'ascendance ciblées ; aucune branche supprimée.  
**Snapshot main :** `2a7439ec414330d35509c6c083e75b0e25cc2a85`.  
**English:** [branch inventory](branch-audit-2026-12-04.md).  
**Instantané précédent :** [inventaire du 2026-11-30](branch-audit-2026-11-30.fr.md).

## 1. Instantané et classifications

L'endpoint GitHub des branches a retourné **94 refs**. Les 100 derniers enregistrements de pull requests retournent **0 PR ouverte**. L'association aux PR donne :

| Classification | Nombre | Disposition |
|---|---:|---|
| Branche par défaut protégée | 1 | Conserver |
| Branches associées à des PR fusionnées | 85 | Revue de nettoyage seulement ; aucune n'est déclarée supprimable sans risque |
| Branches associées à des PR fermées non fusionnées | 4 | Conserver ; commits uniques confirmés |
| Branches sans association PR | 4 | Revue individuelle |
| **Total** | **94** | |

Le script en lecture seule `scripts/audit-branch-inventory.py` classe uniquement les associations aux PR. Il ne prouve pas l'équivalence des arbres, n'inspecte pas les refs externes et n'autorise aucune suppression. L'association à une PR fusionnée ne suffit pas : une fusion squash/rebase peut laisser des commits uniques sur la branche.

## 2. Branches sans association — comparaison exacte avec main

Les comparaisons utilisent le SHA exact de chaque branche et le snapshot main indiqué ci-dessus.

| Branche | SHA de tête | En avance | En retard | Fichiers modifiés dans la comparaison | Disposition |
|---|---|---:|---:|---:|---|
| `formalize/justification-chain-record-contract-2026-11-29` | `2dd60be3748dbfa46b83a7e9f778eece3680c2e9` | 0 | 179 | 0 | Aucun commit unique dans la comparaison d'ascendance ; conserver en attente d'une décision du propriétaire et d'une vérification finale de l'arbre/des références |
| `maintenance/branch-inventory-snapshot-2026-12-03` | `fbab9b51a11990d042160209acf9cb392947493c` | 3 | 6 | 3 | Préserver : contient un instantané d'inventaire et des modifications associées de l'auditeur/tests |
| `research/computational-ontology-and-specifications-2026-12-03` | `3441c64d475e3fb008d8912e9b709f376181afa0` | 0 | 6 | 0 | Aucun commit unique dans la comparaison d'ascendance ; conserver en attente d'une décision du propriétaire et d'une vérification finale de l'arbre/des références |
| `verification/tlc-report-replay-binding-2026-11-29` | `97e1761cb230e9bbef3517ca4af5e6a6e9ddf156` | 8 | 263 | 6 | Préserver : implémentation unique du manifeste de rapports TLC et travaux de workflow |

Une avance de zéro signifie qu'aucun commit unique n'est détecté par rapport au snapshot main choisi ; cela ne constitue pas, à lui seul, une autorisation du propriétaire de supprimer la ref.

## 3. Branches de PR fermées sans fusion — travail unique confirmé

| Branche | PR | SHA de tête | En avance | En retard | Disposition |
|---|---:|---|---:|---:|---|
| `formalize/intermodel-assurance-authority-contract-2026-11-30` | #256 | `8683679077d94ae49bd89f16cf3cbf92cf43ab61` | 26 | 138 | Conserver ; contient un travail distinct sur les contrats intermodèles et TLA+ |
| `maintenance/branch-audit-2026-11-29` | #231 | `94d2cb7ec46eef3e8033065b4e86069c1c0f2764` | 9 | 263 | Conserver en attente de revue de la documentation unique |
| `research/privateerproj-assessment-2026-11-29` | #233 | `bc961f56ece469cc93393172f77518e1da8b7f41` | 7 | 263 | Conserver ; contient des recherches et modifications du catalogue de références |
| `research/source-identification-issues-64-66-2026-11-29` | #232 | `a3fefa243d579ba8f1cd5ec68ffd75fc16675052` | 14 | 263 | Conserver ; contient des recherches et modifications du catalogue de références |

Ces branches ne sont pas candidates au nettoyage. Leurs PR ont été fermées sans fusion et leurs têtes contiennent des commits absents de main.

## 4. Refs associées à des PR fusionnées

Cet instantané compte 85 refs associées à des PR fusionnées. Ce sont uniquement des **candidates à une revue**. Avant toute suppression, il faut vérifier pour chacune :
- l'égalité exacte entre la tête de branche et la tête enregistrée de la PR fusionnée ;
- l'existence de commits uniques par rapport à main (pas seulement l'équivalence du patch) ;
- les fichiers, tags, références externes ou preuves uniques non archivés ailleurs ;
- tout travail propre à la branche qui reste utile.

Cet instantané n'effectue pas 85 revues d'ascendance/arbre et ne déclare donc aucune de ces refs supprimable sans risque.

## 5. Reproduction

Avec GitHub CLI authentifié en lecture :

```sh
gh api --paginate --slurp repos/Martin-PB/govcheck/branches > /tmp/govcheck-branches.json
gh api --paginate --slurp 'repos/Martin-PB/govcheck/pulls?state=all&per_page=100' > /tmp/govcheck-pulls.json
python3 scripts/audit-branch-inventory.py --branches /tmp/govcheck-branches.json --pulls /tmp/govcheck-pulls.json --default-branch main --pretty > /tmp/govcheck-branch-inventory.json
```

Pour les comparaisons d'ascendance, utiliser les SHA exacts de ce document avec `gh api repos/Martin-PB/govcheck/compare/<sha-main>...<sha-branche>`.

## 6. Frontière de décision du propriétaire

Aucune branche n'a été supprimée. Les quatre branches sans association et les quatre branches de PR fermées/non fusionnées sont explicitement préservées. Les 85 refs associées à des PR fusionnées restent candidates à une revue ultérieure, pas des suppressions approuvées. Le retrait d'une branche exige une décision explicite distincte du propriétaire après vérification des commits, de l'arbre et des références. L'issue #76 reste ouverte.
