# -*- coding: utf-8 -*-
"""Outil 3, la sortie : le stop et l'objectif, posés AVANT d'entrer.

Le stop est à un quart du mouvement moyen d'une journée (l'ATR sur 14 jours).
L'objectif est à 2 fois la distance du stop. Ratio gain / risque : 2.
Les deux chiffres se changent dans config.json (stop_atr, objectif_ratio).
Usage : python outils/sortie.py or
Aucun ordre passé. Pas un conseil.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402


def texte(p, cfg):
    f = C.fmt
    dist = abs(p["entree"] - p["stop"])
    L = ["SORTIE · %s · %s à %s" % (C.titre(p), p["sens"].upper(), f(p["entree"])),
         "Mouvement moyen d'une journée (ATR 14 jours) : %s" % f(p["atr"], p["prix"]),
         "Stop : %s (%s fois ce mouvement moyen, soit %s %s l'entrée)" % (
             f(p["stop"]), ("%g" % cfg["stop_atr"]).replace(".", ","), f(dist, p["entree"]),
             "sous" if p["sens"] == "achat" else "au-dessus de"),
         "Objectif : %s (%s fois la distance du stop)" % (f(p["objectif"]), ("%g" % cfg["objectif_ratio"]).replace(".", ",")),
         "Gain / risque : %s" % ("%.1f" % p["ratio"]).replace(".", ",")]
    if p.get("ratio_maintenant") is not None:
        L.append("Si tu entres maintenant à %s (en retard sur le signal) : gain / risque %s"
                 % (f(p["entree_maintenant"]), ("%.1f" % p["ratio_maintenant"]).replace(".", ",")))
    L.append("Sans objectif touché ni stop, on sort à la fin de la séance.")
    return L


def main():
    C.sortie_utf8()
    import scanner
    cfg = C.reglages()
    p, _ = scanner.choisir(cfg)
    print("\n".join(texte(p, cfg)))
    print(C.PHRASE)


if __name__ == "__main__":
    C.executer(main)
