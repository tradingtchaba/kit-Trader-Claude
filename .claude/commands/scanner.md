---
description: "Outil 1 : le scanner. Classe les marchés du plus clair au moins clair (tendance du jour, volatilité, cassure de la fourchette d'ouverture) et dit lequel regarder."
argument-hint: (vide) | ta liste, ex. or tesla "^NDX"
---

## 1. Le calcul
Lance `python outils/scanner.py $ARGUMENTS` (sur Mac `python3`, sinon `py`). Sans liste donnée, il scanne les marchés de `config.json` (ou les 12 de base).

## 2. La réponse
Recopie le tableau du script tel quel, dans un bloc de code, sans changer l'ordre ni une note. Puis, en 3 lignes simples :
- le marché à regarder et pourquoi (ce qui se passe depuis l'ouverture, cassure ou pas) ;
- ce que veut dire « clarté » : la lecture du marché est nette, ce n'est PAS un signal d'achat ou de vente ;
- si tout est fermé : quand rouvre la prochaine séance (Paris 9 h, New York 15 h 30, heure de Paris).
Propose l'étape suivante : « /entree <marché> ».

N'envoie jamais d'ordre et ne te connecte à aucun courtier.
Termine par : « Pas un conseil : c'est toi qui décides. »
