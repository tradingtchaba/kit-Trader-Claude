# -*- coding: utf-8 -*-
"""Les six outils à la suite, dans l'ordre : scanner, entrée, sortie, machine à remonter
le temps, budget, risque. C'est ce que lance « démarre ».

Usage : python outils/trader.py         (scanner, puis la chaîne sur le marché le plus clair)
        python outils/trader.py or      (la chaîne sur ce marché, sans scanner)
Le résultat est aussi enregistré dans analyses/ (un fichier texte par lancement).
Aucun ordre passé. Pas un conseil.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402
import scanner  # noqa: E402
import entree  # noqa: E402
import sortie  # noqa: E402
import machine  # noqa: E402
import budget  # noqa: E402
import risque  # noqa: E402


def chaine(p, cfg):
    m = C.machine(p, cfg)
    b = C.budget(p, cfg)
    r = C.risque(p, m, b, cfg)
    L = []
    for bloc in (entree.texte(p), sortie.texte(p, cfg), machine.texte(p, m, cfg), budget.texte(p, b, cfg), risque.texte(p, r)):
        L += [""] + bloc
    return L


def main():
    C.sortie_utf8()
    cfg = C.reglages()
    syms = C.lire_arguments(un_seul=True)
    L = []
    if syms:
        p = C.plan(C.charger(syms[0]), cfg)
    else:
        lus, illisibles = scanner.classer(C.charger_plusieurs(cfg["marches"]), cfg)
        best = scanner.le_plus_clair(lus)
        if not best:
            print("Aucun marché lisible pour le moment. Vérifie ta connexion internet et relance.")
            return
        L += scanner.texte(lus, illisibles, n=6)
        p = best["p"]
    L += chaine(p, cfg)
    L += ["", "Heures en heure de Paris. Données Yahoo Finance, souvent en retard de 10 à 15 min.", C.PHRASE]
    texte = "\n".join(L)
    print(texte)
    dossier = os.path.join(C.ICI, "analyses")
    try:
        os.makedirs(dossier, exist_ok=True)
        nom = "%s_%s.txt" % (time.strftime("%Y-%m-%d_%H%M"), p["nom"].lower().replace(" / ", "-").replace(" ", "-"))
        with open(os.path.join(dossier, nom), "w", encoding="utf-8") as f:
            f.write(texte + "\n")
        print("(enregistré dans analyses/%s)" % nom)
    except OSError:
        pass


if __name__ == "__main__":
    C.executer(main)
