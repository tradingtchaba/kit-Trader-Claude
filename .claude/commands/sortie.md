---
description: "Outil 3 : la sortie. Le stop et l'objectif, posés avant d'entrer, et le rapport gain / risque."
argument-hint: (vide) | un marché, ex. or, nasdaq, cac
---

## 1. Le calcul
Lance `python outils/sortie.py $ARGUMENTS` (sur Mac `python3`, sinon `py`). Sans marché donné, le script prend le plus clair du scanner.

## 2. La réponse
Recopie le bloc du script tel quel, dans un bloc de code. Puis, en 2 lignes simples :
- pourquoi le stop est là : un quart du mouvement moyen d'une journée, assez loin pour ne pas sauter au moindre bruit ;
- ce que veut dire le gain / risque (2 = l'objectif rapporte deux fois ce que le stop coûte). Si une entrée en retard fait tomber le ratio sous 1,5, dis-le.
Propose l'étape suivante : « /machine <marché> ».

N'envoie jamais d'ordre et ne te connecte à aucun courtier.
Termine par : « Pas un conseil : c'est toi qui décides. »
