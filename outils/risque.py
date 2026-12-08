# -*- coding: utf-8 -*-
"""Outil 6, le risque : le contrôle final, VALIDÉ ou REFUSÉ.

Chaque règle est vérifiée : il y a un signal, la séance est ouverte, gain / risque assez grand,
risque du trade sous ton maximum, perte du jour sous ta limite, pas trop de trades dans la
journée, et la machine à remonter le temps n'est pas défavorable. Une seule règle non
respectée = REFUSÉ. VALIDÉ veut dire « respecte tes règles », pas « va gagner ».
Les trades du jour se notent dans analyses/journal.csv.
Usage : python outils/risque.py or
Aucun ordre passé. Pas un conseil.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402


def texte(p, r):
    L = ["RISQUE · %s · contrôle final" % C.titre(p)]
    for ok, t in r["controles"]:
        L.append("  %s  %s" % ("OK " if ok else "NON", t))
    if r["valide"]:
        if p["mode"] == "conditionnel":
            L.append("Résultat : VALIDÉ, SI le signal se déclenche (clôture 5 min %s %s) avant %s."
                     % ("au-dessus de" if p["sens"] == "achat" else "sous", C.fmt(p["entree"]), C.heure_fin_entrees(p)))
        else:
            L.append("Résultat : VALIDÉ.")
        L.append("Le trade respecte tes règles. Ça ne veut pas dire qu'il va gagner.")
    else:
        L.append("Résultat : REFUSÉ. Au moins une règle n'est pas respectée : on ne prend pas ce trade.")
    return L


def main():
    C.sortie_utf8()
    import scanner
    cfg = C.reglages()
    p, _ = scanner.choisir(cfg)
    m = C.machine(p, cfg)
    b = C.budget(p, cfg)
    print("\n".join(texte(p, C.risque(p, m, b, cfg))))
    print(C.PHRASE)


if __name__ == "__main__":
    C.executer(main)
