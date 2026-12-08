# outils/

Le moteur. **Tu n'as rien à faire ici** : Claude lance ces scripts tout seul.

| Fichier | À quoi il sert |
|---|---|
| `scanner.py` | outil 1 : classe les marchés du plus clair au moins clair |
| `entree.py` | outil 2 : l'entrée, cassure de la fourchette des 30 premières minutes |
| `sortie.py` | outil 3 : le stop (un quart du mouvement moyen d'une journée) et l'objectif (2 fois le stop) |
| `machine.py` | outil 4 : la machine à remonter le temps, 10 000 suites de séance simulées + le vrai historique |
| `budget.py` | outil 5 : la taille de position pour le risque choisi |
| `risque.py` | outil 6 : le contrôle final, VALIDÉ ou REFUSÉ |
| `trader.py` | les six à la suite (c'est ce que lance « démarre ») |
| `commun.py` | les calculs partagés : téléchargement des prix, séances, règle, simulation |

Curieux ? Tu peux les lancer à la main, depuis le dossier de l'outil :

```
python outils/scanner.py
python outils/trader.py or
python outils/machine.py nasdaq
```

(Sur Mac : `python3`.) Les prix viennent de Yahoo Finance, publics et gratuits. Ces scripts n'utilisent que Python, rien d'autre à installer. Ils lisent des prix et font des calculs : aucun courtier, aucune clé, aucun ordre.
