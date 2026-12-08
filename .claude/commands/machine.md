---
description: "Outil 4 : la machine à remonter le temps. Rejoue 10 000 fois la suite de la séance à partir des 60 derniers jours, plus le vrai historique de la règle."
argument-hint: (vide) | un marché, ex. or, nasdaq, cac
---

## 1. Le calcul
Lance `python outils/machine.py $ARGUMENTS` (sur Mac `python3`, sinon `py`). Sans marché donné, le script prend le plus clair du scanner.

## 2. La réponse
Recopie le bloc du script tel quel, dans un bloc de code, sans changer un pourcentage ni le verdict. Puis, en 3 lignes simples :
- comment elle marche : pour chaque tranche de 5 minutes qui reste, elle tire au hasard une vraie bougie passée de la même heure, 10 000 fois ;
- ce que disent les chiffres (objectif d'abord, stop d'abord, ni l'un ni l'autre) et l'historique, en une phrase ;
- c'est une simulation, pas une prédiction : le passé ne dit pas ce que fera le prochain trade.
Propose l'étape suivante : « /budget <marché> ».

N'envoie jamais d'ordre et ne te connecte à aucun courtier.
Termine par : « Pas un conseil : c'est toi qui décides. »
