# analyses/

- **Chaque lancement complet** (« démarre » ou `/trader`) est enregistré ici, un fichier texte par lancement, nommé avec la date, l'heure et le marché (exemple : `2026-12-08_1019_cac-40.txt`).
- **`journal.csv`** : tes trades du jour, quand tu dis à Claude par exemple « note : -8 € sur l'or ». L'outil risque s'en sert pour ta perte max du jour et ton nombre de trades. Une ligne par trade : `date;marche;resultat_eur`.

Ces fichiers restent sur ton ordinateur, rien n'est envoyé ailleurs. Tu peux les ouvrir avec n'importe quel éditeur de texte et les supprimer quand tu veux.
