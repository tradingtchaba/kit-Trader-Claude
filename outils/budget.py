# -*- coding: utf-8 -*-
"""Outil 5, le budget : combien prendre pour ne jamais risquer plus que prévu.

Taille = (argent que tu acceptes de perdre) ÷ (distance du stop).
Par défaut : compte d'essai de 1 000 €, risque 1 % par trade = 10 €.
Les deux se changent dans config.json (compte_eur, risque_par_trade_pct).
Usage : python outils/budget.py or
Aucun ordre passé. Pas un conseil.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C  # noqa: E402

SIGNE = {"USD": "$", "EUR": "€"}


def nombre(x, dec=2):
    return ("{:,.%df}" % dec).format(x).replace(",", " ").replace(".", ",")


def texte(p, b, cfg):
    f = C.fmt
    dev = SIGNE.get(p["devise"], p["devise"])
    L = ["BUDGET · %s · %s à %s, stop %s" % (C.titre(p), p["sens"].upper(), f(b["entree"]), f(p["stop"])),
         "Compte d'essai : %s € · risque max %s %% par trade = %s €" % (
             nombre(cfg["compte_eur"], 0), ("%g" % cfg["risque_par_trade_pct"]).replace(".", ","), nombre(b["risque_eur"])),
         "Distance du stop : %s" % f(b["distance_stop"], b["entree"])]
    if b.get("erreur"):
        L.append("Taille impossible à calculer (%s)." % b["erreur"])
        return L
    q, u = b["quantite"], b["unite"]
    if u == "point":
        L.append("Taille : %s %s par point (si le prix bouge d'un point, tu gagnes ou perds %s %s)"
                 % (nombre(q), dev, nombre(q), dev))
    elif u == "action":
        L.append("Taille : %s actions%s" % (nombre(q), " (arrondi : %d)" % b["quantite_arrondie"] if b.get("quantite_arrondie") else ""))
    elif u == "once":
        L.append("Taille : %s onces d'or, soit %s lot (1 lot = 100 onces)" % (nombre(q), nombre(b["lots"], 3)))
    elif u == "euro":
        L.append("Taille : %s euros, soit %s lot (1 lot = 100 000 €)" % (nombre(q, 0), nombre(b["lots"], 3)))
    else:
        L.append("Taille : %s %s" % (nombre(q, 5), u))
    L.append("Valeur de la position : %s € (%s fois ton compte)" % (nombre(b["valeur_eur"], 0), nombre(b["effet_levier"], 1)))
    L.append("Si le stop est touché : -%s € · si l'objectif est touché : +%s €" % (nombre(b["risque_eur"]), nombre(b["gain_objectif_eur"])))
    if p["devise"] != "EUR":
        L.append("(conversion : 1 € = %s %s)" % (nombre(b["taux"], 4), dev))
    if b.get("note"):
        L.append("Attention : " + b["note"])
    L.append("Vérifie chez ton courtier la taille d'un lot ou d'un contrat : elle change d'un courtier à l'autre.")
    return L


def main():
    C.sortie_utf8()
    import scanner
    cfg = C.reglages()
    p, _ = scanner.choisir(cfg)
    print("\n".join(texte(p, C.budget(p, cfg), cfg)))
    print(C.PHRASE)


if __name__ == "__main__":
    C.executer(main)
