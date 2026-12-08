# -*- coding: utf-8 -*-
"""Outil 2, l'entrée : où entrer, selon une règle simple et expliquée.

La règle : on regarde le plus haut et le plus bas des 30 premières minutes de la séance
(la « fourchette d'ouverture »). La première bougie 5 minutes qui CLÔTURE au-dessus donne
un achat, en dessous une vente. Pas de nouvelle entrée dans la dernière heure.
Usage : python outils/entree.py or        (un nom ou un symbole Yahoo)
        python outils/entree.py           (le plus clair du scanner)
Aucun ordre passé. Pas un conseil.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402


def texte(p):
    f = C.fmt
    L = ["ENTRÉE · %s · séance du %s (%s, heure de Paris)" % (C.titre(p), p["jour"][8:10] + "/" + p["jour"][5:7], p["horaires"]),
         "Règle : cassure de la fourchette des %d premières minutes (clôture 5 min au-dessus = achat, en dessous = vente)."
         % (p["nb_fourchette"] * 5)]
    if p["fourchette_haut"] is not None:
        L.append("Fourchette d'ouverture : haut %s · bas %s" % (f(p["fourchette_haut"]), f(p["fourchette_bas"])))
    L.append("Tendance de fond : %s (prix %s sa moyenne des 20 derniers jours, %s)"
             % (p["fond"], "au-dessus de" if p["fond"] == "hausse" else "sous", f(p["moyenne20"])))
    L.append("Dernier prix : %s à %s%s" % (f(p["prix"]), C.heure_paris(p["heure_donnees"]),
                                            "" if p["ouverte"] else " (la séance retenue est terminée)"))
    sens = p["sens"].upper()
    e = p["etat"]
    if e == "construction":
        L.append("État : la fourchette se construit encore. Pas d'entrée avant la fin des %d premières minutes."
                 % (p["nb_fourchette"] * 5))
        L.append("Pour la suite on prend une entrée type : %s au dernier prix %s (sens de la tendance de fond)." % (sens, f(p["entree"])))
    elif e == "attente":
        autre = "VENTE si une bougie 5 min clôture sous %s" % f(p["fourchette_bas"]) if p["sens"] == "achat" \
            else "ACHAT si une bougie 5 min clôture au-dessus de %s" % f(p["fourchette_haut"])
        L.append("État : le prix est encore dans la fourchette, pas de cassure pour l'instant.")
        L.append("Entrée prévue : %s si une bougie 5 min clôture %s %s (côté de la tendance de fond)."
                 % (sens, "au-dessus de" if p["sens"] == "achat" else "sous", f(p["entree"])))
        L.append("L'autre côté : %s." % autre)
    elif e == "en_cours":
        L.append("État : cassure à la %s à %s, entrée %s à %s. Le trade est encore ouvert."
                 % ("hausse" if p["sens"] == "achat" else "baisse", C.heure_cloture(p["signal"]["t"]), sens, f(p["entree"])))
        L.append("Entrer maintenant, ce serait au prix actuel : %s." % f(p["entree_maintenant"]))
    elif e == "fini":
        r = p["resultat"]
        issue = {"objectif": "objectif touché à %s" % C.heure_cloture(r["t"]) if r["t"] else "",
                 "stop": "stop touché à %s" % C.heure_cloture(r["t"]) if r["t"] else "",
                 "aucun": "ni stop ni objectif à la clôture (%s fois le risque)" % ("%+.1f" % r["r"]).replace(".", ",")}[r["issue"]]
        L.append("État : cassure à la %s à %s, entrée %s à %s. Ce qui s'est passé : %s."
                 % ("hausse" if p["sens"] == "achat" else "baisse", C.heure_cloture(p["signal"]["t"]), sens, f(p["entree"]), issue))
        L.append("Le trade de cette séance est joué : pas de nouvelle entrée. Prochaine chance : la prochaine séance.")
    elif e == "sans_signal":
        L.append("État : aucune cassure pendant la séance. Pas d'entrée : c'est aussi une réponse.")
        L.append("Pour la suite on prend une entrée type : %s au dernier prix %s (sens de la tendance de fond)." % (sens, f(p["entree"])))
    else:
        L.append("État : séance trop courte pour appliquer la règle.")
        L.append("Pour la suite on prend une entrée type : %s au dernier prix %s." % (sens, f(p["entree"])))
    return L


def main():
    C.sortie_utf8()
    import scanner
    p, _ = scanner.choisir(C.reglages())
    print("\n".join(texte(p)))
    print(C.PHRASE)


if __name__ == "__main__":
    C.executer(main)
