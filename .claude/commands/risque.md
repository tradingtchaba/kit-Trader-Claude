---
description: "Outil 6 : le risque. Le contrôle final (signal, séance, gain / risque, perte max du jour, nombre de trades, machine) puis VALIDÉ ou REFUSÉ."
argument-hint: (vide) | un marché, ex. or, nasdaq, cac
---

## 1. Le calcul
Lance `python outils/risque.py $ARGUMENTS` (sur Mac `python3`, sinon `py`). Sans marché donné, le script prend le plus clair du scanner.

## 2. La réponse
Recopie le bloc du script tel quel, dans un bloc de code, sans changer le résultat. Puis, en 2 lignes simples :
- REFUSÉ : la règle qui bloque, avec ses mots à elle ;
- VALIDÉ : rappelle que ça veut dire « respecte tes règles », pas « va gagner », et qu'on reste en compte d'essai.
Rappelle que les trades du jour se notent en écrivant par exemple « note : -8 € sur l'or ».

N'envoie jamais d'ordre et ne te connecte à aucun courtier.
Termine par : « Pas un conseil : c'est toi qui décides. »
