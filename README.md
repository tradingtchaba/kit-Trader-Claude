# Trader Claude

**Six outils Claude qui préparent un trade du début à la fin.** Ils scannent les marchés, posent l'entrée, le stop et l'objectif, rejouent 10 000 fois la suite de la séance dans une machine à remonter le temps, calculent ta taille de position, puis disent **VALIDÉ** ou **REFUSÉ**. Tu tapes « démarre », et ça tourne.
Outil gratuit de [@tradingtchaba](https://www.instagram.com/tradingtchaba/).

Aucun courtier branché, aucun ordre passé : tu restes en compte d'essai, et c'est toi qui décides.

## 1. Avant de commencer (une seule fois)

**Claude Code**, l'outil d'Anthropic qui fait tourner tout ça. Il demande un abonnement Claude payant (Pro ou plus).

- **Windows** : ouvre PowerShell (menu Démarrer, tape « PowerShell ») et colle cette ligne :
  ```
  irm https://claude.ai/install.ps1 | iex
  ```
- **Mac** : ouvre Terminal et colle cette ligne :
  ```
  curl -fsSL https://claude.ai/install.sh | bash
  ```

**Python 3** : installe-le depuis [python.org/downloads](https://www.python.org/downloads/). Sur Windows, coche **« Add python.exe to PATH »** au début de l'installation.

## 2. Démarrer

1. **Télécharge l'outil** : bouton vert **Code** en haut de cette page, puis **Download ZIP**. Dézippe le dossier où tu veux.
2. **Lance-le** :
   - **Windows** : double-clique sur **DEMARRER** (le fichier `DEMARRER.bat`), dans le dossier.
   - **Mac** : ouvre Terminal, tape `cd ` (avec l'espace), glisse le dossier dans la fenêtre, Entrée. Puis tape `claude "démarre"` et Entrée.
3. **La première fois**, Claude demande si tu fais confiance à ce dossier : réponds oui.

C'est tout. Claude vérifie ton installation, scanne 12 marchés, choisit le plus clair et lance les six outils dessus, dans l'ordre. Compte une minute.

## 3. Ce que tu peux taper

Les six outils, **dans l'ordre où il faut les lancer** :

| Ordre | Tu tapes | L'outil | Ce qu'il fait |
|---|---|---|---|
| 1 | `/scanner` | le scanner | classe les marchés du plus clair au moins clair : tendance du jour, volatilité, cassure de la fourchette d'ouverture |
| 2 | `/entree or` | l'entrée | où entrer, avec une règle simple : la cassure du plus haut ou du plus bas des 30 premières minutes |
| 3 | `/sortie or` | la sortie | le stop et l'objectif, posés AVANT d'entrer, et le rapport gain / risque |
| 4 | `/machine or` | la machine à remonter le temps | rejoue 10 000 fois la suite de la séance à partir des 60 derniers jours, et montre le vrai historique de la règle |
| 5 | `/budget or` | le budget | combien prendre pour ne pas risquer plus de 1 % de ton compte d'essai |
| 6 | `/risque or` | le risque | le contrôle final : perte max du jour, nombre de trades, gain / risque. Réponse : VALIDÉ ou REFUSÉ |

Et aussi :

| Tu tapes | Tu obtiens |
|---|---|
| `/trader nasdaq` | les six outils à la suite sur le marché de ton choix |
| `démarre` | le scanner, puis les six outils sur le marché le plus clair |
| `compte de 2 000 €, risque 0,5 %` | Claude change tes réglages |
| `note : -8 € sur l'or` | Claude note ton trade du jour (pour la perte max et le nombre de trades) |

Les marchés : or, Nasdaq, S&P 500, CAC 40, DAX, euro / dollar, bitcoin, Apple, Tesla, Nvidia, LVMH, Airbus. Tu peux aussi donner n'importe quel symbole Yahoo Finance.

## Ce que tu reçois

Un extrait réel :

```
MACHINE À REMONTER LE TEMPS · CAC 40 (^FCHI)
Plan testé : ACHAT 8 354,4 · stop 8 328,4 · objectif 8 406,4
10 000 suites de séance simulées (94 tranches de 5 min, bougies des 60 derniers jours à la même heure) :
  objectif d'abord      25 %
  stop d'abord          60 %
  ni l'un ni l'autre    16 % (sortie en fin de séance)
Le vrai historique de la règle : 58 séances, 57 signaux
  objectif d'abord 25 % · stop d'abord 51 % · ni l'un ni l'autre 25 %
Verdict : PILE OU FACE : aucun avantage net, ni dans un sens ni dans l'autre.
Simulation, pas une prédiction.

RISQUE · CAC 40 (^FCHI) · contrôle final
  OK   Gain / risque : 2,0 (minimum 1,5)
  OK   Perte du jour : 0,00 € + ce trade 10,00 € (maximum 30,00 €)
  OK   Trades du jour : 0 (maximum 3)
Résultat : VALIDÉ, SI le signal se déclenche (clôture 5 min au-dessus de 8 354,4) avant 16 h 30.
```

Chaque lancement complet est enregistré dans `analyses/`.

**Comment marche la machine à remonter le temps.** Pour chaque tranche de 5 minutes qui reste dans la séance, elle tire au hasard une vraie bougie du même marché, à la même heure, dans les 60 derniers jours. Elle le fait 10 000 fois et compte : objectif touché d'abord, stop d'abord, ou ni l'un ni l'autre à la fin de la séance. Puis elle applique la même règle sur chaque vraie séance des 60 derniers jours. Le passé ne dit pas ce que fera le prochain trade : c'est une simulation, pas une prédiction.

## Un souci ?

- **« claude n'est pas reconnu »** : Claude Code n'est pas installé, ou la fenêtre était déjà ouverte pendant l'installation. Refais la partie 1, ferme tout, relance.
- **« Python est introuvable »** : installe Python (partie 1) en cochant « Add python.exe to PATH », puis relance.
- **Windows affiche un avertissement sur `DEMARRER.bat`** : c'est un simple fichier texte, tu peux l'ouvrir avec le Bloc-notes pour le lire. Tu peux aussi t'en passer : dans le dossier, clique dans la barre d'adresse, tape `cmd`, Entrée, puis tape `claude`.
- **Claude demande une autorisation** : il veut lancer un outil du dossier `outils/` ou enregistrer tes réglages. Réponds oui.
- **Tout est « fermé »** : la bourse de Paris ouvre à 9 h, celle de New York à 15 h 30 (heure de Paris). En dehors, les outils montrent la dernière séance. Le bitcoin a une séance tous les jours.
- **Pas de données pour un marché** : le nom n'est peut-être pas reconnu. Essaie son symbole Yahoo Finance.
- **Autre chose** : écris ton problème à Claude, tel quel. Il connaît ce dossier.

## À savoir

- **Reste en compte d'essai.** L'outil ne se branche à aucun courtier, ne demande aucune clé et **ne passe aucun ordre**. Il analyse, c'est toi qui décides et qui cliques.
- VALIDÉ veut dire « le trade respecte tes règles », pas « il va gagner ».
- Les prix viennent de Yahoo Finance : publics, gratuits, souvent en retard de 10 à 15 minutes.
- **Ce n'est pas un conseil en investissement.** Le trading peut faire perdre de l'argent. Aucun gain n'est promis. C'est toi qui décides, toujours.
- **D'où vient l'idée** : du projet [day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill) de Jake Schincariol (licence MIT), 11 skills Claude pour le day trading en anglais. Ce kit est écrit de zéro, en français, en Python simple : il reprend l'ordre scanner, entrée, sortie, machine à remonter le temps, budget, risque, et laisse de côté le branchement à un courtier. Si tu veux l'original, son lien est juste au-dessus : tu l'installes toi-même, à tes risques.

## Ce qu'il y a dedans

| Fichier ou dossier | À quoi il sert | Tu y touches ? |
|---|---|---|
| `DEMARRER.bat` | lance l'outil sur Windows, en double-cliquant | oui, pour démarrer |
| `README.md` | cette page | à lire |
| `CLAUDE.md` | les règles que Claude suit dans ce dossier | non |
| `.claude/` | les commandes `/scanner`, `/entree`... et les autorisations ([détail](.claude/README.md)) | non |
| `outils/` | les six outils en Python ([détail](outils/README.md)) | non |
| `analyses/` | chaque lancement complet y est enregistré, et ton journal du jour ([détail](analyses/README.md)) | à lire |
| `config.exemple.json` | les réglages de départ. Claude crée ton `config.json` si tu les changes | non |
| `LICENSE` | licence MIT : tu peux modifier et partager | non |

Licence MIT.
