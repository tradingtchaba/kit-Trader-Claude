# -*- coding: utf-8 -*-
"""Outil 1, le scanner : classe les marchés du plus clair au moins clair.

Pour chaque marché, sur la dernière séance : la tendance du jour (le chemin fait depuis
l'ouverture, comparé au mouvement moyen d'une journée), la volatilité, et la cassure
de la fourchette d'ouverture. Puis une note de clarté sur 100.
Usage : python outils/scanner.py              (les marchés de base)
        python outils/scanner.py or tesla     (ta liste : noms ou symboles Yahoo)
Aucun ordre passé. Pas un conseil.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402

SEUIL = 60


def noter(p):
    """Note de clarté sur 100 et une phrase qui dit pourquoi."""
    atr = p["atr"] or 1e-9
    depart = p["ouverture_seance"]
    mouvement = (p["prix"] - depart) / atr if p["ouverte"] else (p["seances"][-1][1][-1]["c"] - depart) / atr
    plage = (p["haut_seance"] - p["bas_seance"]) / atr
    sens_jour = "hausse" if mouvement > 0 else "baisse"
    note = min(1.0, abs(mouvement) / 0.6) * 40
    sig = p["signal"]
    if sig:
        meme = (sig["sens"] == "achat") == (mouvement > 0)
        note += 25 if meme else 5
    elif p["etat"] == "attente":
        note += 10
    if p["fond"] == sens_jour:
        note += 20
    if 0.3 <= plage <= 1.2:
        note += 15
    elif plage < 0.3:
        note += 5
    # la phrase
    var = (p["prix"] / depart - 1) * 100 if p["ouverte"] else (p["seances"][-1][1][-1]["c"] / depart - 1) * 100
    morceaux = ["%s %s %% depuis l'ouverture" % ("monte" if var > 0 else "descend", ("%+.2f" % var).replace(".", ","))]
    if sig:
        morceaux.append("cassure à la %s à %s" % ("hausse" if sig["sens"] == "achat" else "baisse", C.heure_cloture(sig["t"])))
    elif p["etat"] == "construction":
        morceaux.append("fourchette en construction")
    elif p["etat"] == "attente":
        morceaux.append("encore dans la fourchette")
    else:
        morceaux.append("pas de cassure")
    morceaux.append("a déjà fait %d %% de son mouvement moyen" % round(plage * 100))
    return round(note), sens_jour, ", ".join(morceaux), plage


def classer(donnees, cfg):
    lus, illisibles = [], []
    for d in donnees:
        if "erreur" in d:
            illisibles.append((d["sym"], d["erreur"]))
            continue
        try:
            p = C.plan(d, cfg)
            note, sens_jour, phrase, plage = noter(p)
            lus.append(dict(p=p, d=d, note=note, sens_jour=sens_jour, phrase=phrase))
        except Exception as e:
            illisibles.append((d["sym"], str(e)[:100]))
    # les marchés ouverts d'abord, puis la note
    lus.sort(key=lambda x: (not x["p"]["ouverte"], -x["note"]))
    return lus, illisibles


def le_plus_clair(lus):
    ouverts = [x for x in lus if x["p"]["ouverte"]]
    return (ouverts or lus or [None])[0]


def choisir(cfg):
    """Le marché tapé après la commande, sinon le plus clair du scanner. Renvoie (plan, données)."""
    syms = C.lire_arguments(un_seul=True)
    if syms:
        d = C.charger(syms[0])
        return C.plan(d, cfg), d
    lus, _ = classer(C.charger_plusieurs(cfg["marches"]), cfg)
    best = le_plus_clair(lus)
    if not best:
        raise RuntimeError("aucun marché lisible pour le moment (connexion internet ?)")
    return best["p"], best["d"]


def texte(lus, illisibles, n=None):
    L = ["SCANNER · %d marchés · dernière séance de chacun" % (len(lus) + len(illisibles)),
         "    Marché                      Séance   Clarté   Ce qui se passe"]
    for i, x in enumerate(lus[:n] if n else lus, 1):
        p = x["p"]
        L.append("%2d. %-27s %-8s %3d/100  %s" % (i, C.titre(p)[:27], "ouverte" if p["ouverte"] else "fermée",
                                                 x["note"], x["phrase"]))
    if illisibles:
        L.append("Illisibles : " + ", ".join("%s (%s)" % s for s in illisibles))
    best = le_plus_clair(lus)
    if best:
        p = best["p"]
        if not p["ouverte"]:
            L.append("Aucun marché ouvert en ce moment. Le plus clair sur sa dernière séance : %s (%d/100)."
                     % (C.titre(p), best["note"]))
        elif best["note"] >= SEUIL:
            L.append("À regarder : %s, %s, clarté %d/100." % (C.titre(p), best["sens_jour"], best["note"]))
        else:
            L.append("Rien de vraiment clair (aucun marché ouvert à %d/100). Le moins flou : %s, %d/100."
                     % (SEUIL, C.titre(p), best["note"]))
    return L


def main():
    C.sortie_utf8()
    cfg = C.reglages()
    syms = C.lire_arguments() or cfg["marches"]
    lus, illisibles = classer(C.charger_plusieurs(syms), cfg)
    print("\n".join(texte(lus, illisibles)))
    print("Heures en heure de Paris. Données Yahoo Finance, souvent en retard de 10 à 15 min.")
    print(C.PHRASE)


if __name__ == "__main__":
    C.executer(main)
