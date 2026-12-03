# Témoin d'accessibilité : limite d'autorité du modèle de gouvernance historique

**Statut :** témoin exécutable borné ; démontre une incompatibilité accessible avec l'abstraction GovernanceApplicability actuelle, pas une preuve sur l'implémentation.  
**Date :** 2026-12-01  
**Modèle :** [R-273](../references.fr.md#r-273).

## 1. Contrainte du composant existant

Le modèle actuel `GovCheckGovernanceApplicability` initialise `currentAuthority = RootPrincipal` et aucune transition ne modifie `currentAuthority`. Son action `Authorize` exige `actor = currentAuthority`. Les enregistrements de décision de gouvernance ne comportent pas non plus de champ de révision d'autorité.

Le modèle intégré autorité/gouvernance permet la succession d'autorité et lie une décision au principal successeur et à sa révision.

## 2. Témoin déterministe

La spécification témoin impose cette séquence finie :

1. l'autorité racine amende l'autorité vers `bob` à la révision `authority1` ;
2. évaluer le candidat `candidate0` sous `governance0`, en proposant `governance1` ;
3. `bob` autorise la décision `decision0` ;
4. publier `governance1` sous `bob`.

La faible équité de la transition témoin empêche la trace de stutter indéfiniment avant les étapes prescrites. TLC vérifie la propriété temporelle d'accessibilité `LegacyGovernanceAuthorityMismatchReachable`.

L'état accessible a le principal d'autorité courant, l'acteur de décision et le principal de la gouvernance publiée égaux à `bob`, alors que l'autorité fixe du composant existant reste `RootPrincipal` (`alice`). Ce comportement ne peut donc pas être simulé par la transition `Authorize` actuelle de GovernanceApplicability sans étendre son état/relation de transition d'autorité.

## 3. Conséquence de conception

Ne pas prétendre que le modèle GovernanceApplicability actuel raffine le modèle intégré autorité/gouvernance, ni l'inverse, lors d'une succession d'autorité. Le composant nécessite une extension explicite de succession d'autorité, une liaison de la révision d'autorité au moment de la décision et un chemin d'annulation/réautorisation des décisions en attente invalidées par une succession.

## 4. Limites

Il s'agit d'un témoin d'accessibilité fini et déterministe utilisant le modèle intégré candidat. Il ne modifie ni n'invalide le modèle GovernanceApplicability autonome ; ce modèle reste une abstraction valide sous ses hypothèses d'autorité racine fixe. Le témoin établit seulement que ces hypothèses ne couvrent pas le comportement de succession introduit par le candidat d'intégration.
