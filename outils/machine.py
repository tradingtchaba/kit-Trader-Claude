# -*- coding: utf-8 -*-
"""Outil 4, la machine à remonter le temps.

1. Elle rejoue 10 000 fois la suite de la séance. Pour chaque tranche de 5 minutes, elle tire
   au hasard une vraie bougie passée de la MÊME heure, dans les 60 derniers jours du marché.
   Elle compte : objectif touché d'abord, stop touché d'abord, ou ni l'un ni l'autre à la fin.
2. Elle applique la même règle sur chaque vraie séance des 60 derniers jours (l'historique).
C'est une simulation, pas une prédiction : le passé ne dit pas ce que fera le prochain trade.
Usage : python outils/machine.py or
Aucun ordre passé. Pas un conseil.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402


def r_txt(r):
    return ("%+.2f fois le risque" % r).replace(".", ",")


def texte(p, m, cfg):
    f = C.fmt
    s, h = m["sim"], m["hist"]
    e = p.get("entree_maintenant") if p["mode"] == "maintenant" else p["entree"]
    quand = {"conditionnel": "si l'entrée se déclenchait maintenant",
             "maintenant": "si tu entrais maintenant",
             "signal": "au moment du signal de %s" % (C.heure_cloture(p["signal"]["t"]) if p.get("signal") else "-"),
             "type": "entrée type juste après la fourchette d'ouverture"}[p["mode"]]
    L = ["MACHINE À REMONTER LE TEMPS · %s" % C.titre(p),
         "Plan testé : %s %s · stop %s · objectif %s (%s)" % (p["sens"].upper(), f(e), f(p["stop"]), f(p["objectif"]), quand)]
    if s["n"]:
        L += ["%s suites de séance simulées (%d tranches de 5 min, bougies des 60 derniers jours à la même heure) :"
              % ("{:,}".format(s["n"]).replace(",", " "), s["tranches"]),
              "  objectif d'abord      %s" % C.pct(s["objectif"]),
              "  stop d'abord          %s" % C.pct(s["stop"]),
              "  ni l'un ni l'autre    %s (sortie en fin de séance)" % C.pct(s["aucun"]),
              "  en moyenne            %s" % r_txt(s["r_moyen"])]
    else:
        L.append("Simulation impossible : il ne reste plus de temps dans la séance.")
    if h["signaux"]:
        L += ["Le vrai historique de la règle : %d séances, %d signaux" % (h["seances"], h["signaux"]),
              "  objectif d'abord %s · stop d'abord %s · ni l'un ni l'autre %s · en moyenne %s"
              % (C.pct(h["objectif_pct"]), C.pct(h["stop_pct"]), C.pct(h["aucun_pct"]), r_txt(h["r_moyen"]))]
    else:
        L.append("Le vrai historique de la règle : aucun signal sur %d séances." % h["seances"])
    L.append("Verdict : %s" % m["verdict"])
    L.append("Simulation, pas une prédiction.")
    return L


def main():
    C.sortie_utf8()
    import scanner
    cfg = C.reglages()
    p, _ = scanner.choisir(cfg)
    print("\n".join(texte(p, C.machine(p, cfg), cfg)))
    print(C.PHRASE)


if __name__ == "__main__":
    C.executer(main)
