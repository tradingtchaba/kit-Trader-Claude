---
description: "Les six outils à la suite (scanner, entrée, sortie, machine à remonter le temps, budget, risque). Sans marché, prend le plus clair du scanner."
argument-hint: (vide) | un marché, ex. or, nasdaq, cac, bitcoin, "^NDX"
---

## 1. Le calcul
- Si un marché est donné (« $ARGUMENTS »), lance `python outils/trader.py $ARGUMENTS` (sur Mac `python3`, sinon `py`).
- Sinon lance `python outils/trader.py`. Un seul appel : il scanne et enchaîne les six outils.

## 2. La réponse
Recopie la sortie du script telle quelle, dans un bloc de code, sans changer un chiffre ni un verdict. Puis, en 4 lignes simples maximum :
- Le marché choisi et pourquoi (une phrase, d'après le scanner).
- Ce que dit la machine à remonter le temps, avec ses mots à elle (« sur 10 000 suites simulées, le stop sort plus souvent que l'objectif »), et que c'est une simulation, pas une prédiction.
- Le résultat du risque : VALIDÉ (en rappelant que ça veut dire « respecte tes règles », pas « va gagner ») ou REFUSÉ avec la règle qui bloque.
- Si tout est fermé : quand rouvre la prochaine séance (Paris 9 h, New York 15 h 30, heure de Paris).

Rappelle en une ligne : aucun courtier branché, aucun ordre passé, reste en compte d'essai.
Termine par : « Pas un conseil : c'est toi qui décides. »
