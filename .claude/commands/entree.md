---
description: "Outil 2 : l'entrée. Où entrer sur un marché, avec la règle de la cassure de la fourchette des 30 premières minutes."
argument-hint: (vide) | un marché, ex. or, nasdaq, cac
---

## 1. Le calcul
Lance `python outils/entree.py $ARGUMENTS` (sur Mac `python3`, sinon `py`). Sans marché donné, le script prend le plus clair du scanner.

## 2. La réponse
Recopie le bloc du script tel quel, dans un bloc de code. Puis, en 3 lignes simples :
- la règle avec ses mots à elle : « on note le plus haut et le plus bas des 30 premières minutes ; si une bougie de 5 minutes clôture au-dessus, on achète ; en dessous, on vend » ;
- où on en est aujourd'hui (fourchette en construction, en attente, cassure partie, séance finie) ;
- si l'entrée est « type » (pas de vrai signal), dis-le clairement : elle sert seulement à faire tourner les outils suivants.
Propose l'étape suivante : « /sortie <marché> ».

N'envoie jamais d'ordre et ne te connecte à aucun courtier.
Termine par : « Pas un conseil : c'est toi qui décides. »
