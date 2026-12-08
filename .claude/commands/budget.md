---
description: "Outil 5 : le budget. La taille de position pour ne pas risquer plus que prévu (par défaut 1 % d'un compte d'essai de 1 000 €)."
argument-hint: (vide) | un marché, ex. or, nasdaq, cac
---

## 1. Le calcul
Lance `python outils/budget.py $ARGUMENTS` (sur Mac `python3`, sinon `py`). Sans marché donné, le script prend le plus clair du scanner.

## 2. La réponse
Recopie le bloc du script tel quel, dans un bloc de code. Puis, en 2 lignes simples :
- le calcul : argent que tu acceptes de perdre ÷ distance du stop = taille ;
- s'il y a une « Attention » (lot trop gros pour ce compte), explique ce que ça veut dire : avec ce compte, même le plus petit lot risque plus que prévu.
Propose l'étape suivante : « /risque <marché> ».

N'envoie jamais d'ordre et ne te connecte à aucun courtier.
Termine par : « Pas un conseil : c'est toi qui décides. »
