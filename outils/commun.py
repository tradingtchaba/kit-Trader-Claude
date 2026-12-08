# -*- coding: utf-8 -*-
"""Trader Claude : le moteur partagé par tous les outils du dossier.

Python 3 seul, rien à installer. Les prix viennent de Yahoo Finance (données publiques,
gratuites, souvent en retard de 10 à 15 minutes). Ce fichier LIT des prix et fait des calculs.
Il ne passe aucun ordre, ne se connecte à aucun courtier, ne demande aucune clé.
"""
import json
import math
import os
import statistics
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHRASE = "Pas un conseil : c'est toi qui décides."

# Les marchés de base. zone = horaires de la séance retenue :
#  "ny"     : 15 h 30 - 22 h heure de Paris (séance de New York)
#  "europe" : 9 h - 17 h 30 heure de Paris
MARCHES = {
    "GC=F": dict(nom="Or", zone="ny", unite="once", lot=100, lot_min=0.01),
    "^NDX": dict(nom="Nasdaq 100", zone="ny", unite="point"),
    "^GSPC": dict(nom="S&P 500", zone="ny", unite="point"),
    "^FCHI": dict(nom="CAC 40", zone="europe", unite="point"),
    "^GDAXI": dict(nom="DAX", zone="europe", unite="point"),
    "EURUSD=X": dict(nom="Euro / dollar", zone="europe", unite="euro", lot=100000, lot_min=0.01),
    "BTC-USD": dict(nom="Bitcoin", zone="ny", unite="bitcoin"),
    "AAPL": dict(nom="Apple", zone="ny", unite="action", entier=True),
    "TSLA": dict(nom="Tesla", zone="ny", unite="action", entier=True),
    "NVDA": dict(nom="Nvidia", zone="ny", unite="action", entier=True),
    "MC.PA": dict(nom="LVMH", zone="europe", unite="action", entier=True),
    "AIR.PA": dict(nom="Airbus", zone="europe", unite="action", entier=True),
}

# Les noms que la personne peut taper à la place des symboles
ALIAS = {
    "or": "GC=F", "gold": "GC=F", "xauusd": "GC=F",
    "nasdaq": "^NDX", "nasdaq100": "^NDX", "ndx": "^NDX", "us100": "^NDX",
    "sp500": "^GSPC", "s&p500": "^GSPC", "s&p": "^GSPC", "spx": "^GSPC", "us500": "^GSPC",
    "cac": "^FCHI", "cac40": "^FCHI", "fra40": "^FCHI",
    "dax": "^GDAXI", "dax40": "^GDAXI", "ger40": "^GDAXI",
    "euro": "EURUSD=X", "eurusd": "EURUSD=X", "eur/usd": "EURUSD=X", "euro/dollar": "EURUSD=X",
    "bitcoin": "BTC-USD", "btc": "BTC-USD", "btcusd": "BTC-USD",
    "apple": "AAPL", "tesla": "TSLA", "nvidia": "NVDA", "lvmh": "MC.PA", "airbus": "AIR.PA",
}

ZONES = {"ny": dict(ouverture=(9, 30), fermeture=(16, 0)), "europe": dict(ouverture=(9, 0), fermeture=(17, 30))}

REGLAGES = {
    "compte_eur": 1000,
    "risque_par_trade_pct": 1,
    "perte_max_jour_pct": 3,
    "trades_max_jour": 3,
    "ratio_min": 1.5,
    "fourchette_minutes": 30,
    "stop_atr": 0.25,
    "objectif_ratio": 2,
    "simulations": 10000,
    "marches": list(MARCHES),
}


def sortie_utf8():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def reglages():
    """config.json si la personne a changé ses réglages, sinon les réglages de départ."""
    r = dict(REGLAGES)
    for nom in ("config.json", "config.exemple.json"):
        p = os.path.join(ICI, nom)
        if os.path.exists(p):
            try:
                with open(p, encoding="utf-8") as f:
                    r.update({k: v for k, v in json.load(f).items() if k in REGLAGES})
            except Exception:
                pass
            break
    return r


def symbole(texte):
    t = texte.strip()
    cle = t.lower().replace("’", "'")
    for debut in ("l'", "le ", "la ", "les ", "du ", "de l'", "de la ", "de "):
        if cle.startswith(debut):
            cle = cle[len(debut):]
    cle = cle.replace(" ", "")
    if cle in ALIAS:
        return ALIAS[cle]
    if cle.replace("-", "") in ALIAS:
        return ALIAS[cle.replace("-", "")]
    return t.upper()


def info(sym):
    return MARCHES.get(sym, dict(nom=sym, zone="ny", unite="unité"))


# ---------- les heures (sans base de fuseaux : règles d'heure d'été écrites à la main) ----------

def _dimanche(annee, mois, rang):
    """rang 1 = premier dimanche du mois, 2 = deuxième, -1 = dernier."""
    if rang > 0:
        d = datetime(annee, mois, 1, tzinfo=timezone.utc)
        d += timedelta(days=(6 - d.weekday()) % 7)
        return d + timedelta(weeks=rang - 1)
    d = datetime(annee, mois + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - 6) % 7)


def decalage_heures(ts, zone):
    """Écart avec l'heure universelle : New York (-5 ou -4) ou Paris (+1 ou +2)."""
    d = datetime.fromtimestamp(ts, timezone.utc)
    if zone == "ny":
        debut = _dimanche(d.year, 3, 2) + timedelta(hours=7)
        fin = _dimanche(d.year, 11, 1) + timedelta(hours=6)
        return -4 if debut <= d < fin else -5
    debut = _dimanche(d.year, 3, -1) + timedelta(hours=1)
    fin = _dimanche(d.year, 10, -1) + timedelta(hours=1)
    return 2 if debut <= d < fin else 1


def heure_locale(ts, zone):
    return datetime.fromtimestamp(ts, timezone.utc) + timedelta(hours=decalage_heures(ts, zone))


def heure_paris(ts):
    d = heure_locale(ts, "europe")
    return "%d h %02d" % (d.hour, d.minute)


def heure_cloture(ts):
    """Heure de clôture d'une bougie 5 minutes (heure de début + 5 min)."""
    return heure_paris(ts + 300)


def nb(x, dec=2):
    """Un nombre à la française : virgule, espace pour les milliers."""
    return ("{:,.%df}" % dec).format(x).replace(",", " ").replace(".", ",")


def date_paris(ts):
    return heure_locale(ts, "europe").strftime("%d/%m")


# ---------- les données ----------

def telecharger(sym, intervalle, duree):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s" % (
        urllib.parse.quote(sym), duree, intervalle)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (outil-analyse)"})
    dernier = None
    for essai in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                d = json.loads(r.read())["chart"]["result"][0]
            break
        except Exception as e:  # réseau capricieux : on réessaie deux fois
            dernier = e
            time.sleep(1.5 * (essai + 1))
    else:
        raise RuntimeError("données introuvables pour %s (%s)" % (sym, str(dernier)[:80]))
    q = d["indicators"]["quote"][0]
    B = [dict(t=t, o=o, h=h, l=l, c=c) for t, o, h, l, c in
         zip(d.get("timestamp") or [], q["open"], q["high"], q["low"], q["close"]) if None not in (o, h, l, c)]
    return B, d.get("meta", {})


def seances(B5, zone):
    """Regroupe les bougies 5 minutes par séance (horaires de la zone). Renvoie [(date, [bougies])]."""
    o, f = ZONES[zone]["ouverture"], ZONES[zone]["fermeture"]
    deb, fin = o[0] * 60 + o[1], f[0] * 60 + f[1]
    par_jour = {}
    for b in B5:
        loc = heure_locale(b["t"], zone)
        m = loc.hour * 60 + loc.minute
        if deb <= m < fin:
            b = dict(b, case=(m - deb) // 5)
            par_jour.setdefault(loc.strftime("%Y-%m-%d"), []).append(b)
    return sorted(par_jour.items()), (fin - deb) // 5


def atr_quotidien(BJ, n=14):
    """Le mouvement moyen d'une journée (ATR 14 jours). Renvoie {date: atr connu AVANT ce jour}."""
    res, tr = {}, []
    for a, b in zip(BJ, BJ[1:]):
        jour = time.strftime("%Y-%m-%d", time.gmtime(b["t"]))
        if len(tr) >= n:
            res[jour] = statistics.mean(tr[-n:])
        tr.append(max(b["h"] - b["l"], abs(b["h"] - a["c"]), abs(b["l"] - a["c"])))
    dernier = statistics.mean(tr[-n:]) if len(tr) >= n else None
    return res, dernier


def atr_avant(table, jour, defaut):
    cles = [k for k in table if k < jour]
    return table[max(cles)] if cles else defaut


def charger(sym):
    B5, meta = telecharger(sym, "5m", "60d")
    BJ, _ = telecharger(sym, "1d", "6mo")
    if len(B5) < 200 or len(BJ) < 30:
        raise RuntimeError("pas assez d'historique pour %s" % sym)
    return dict(sym=sym, B5=B5, BJ=BJ, meta=meta)


def charger_plusieurs(syms):
    def un(s):
        try:
            return charger(s)
        except Exception as e:
            return dict(sym=s, erreur=str(e)[:120])
    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(un, syms))


# ---------- la règle : cassure de la fourchette d'ouverture ----------

def cassure(seance, nb_fourchette, derniere_case):
    """Première clôture 5 minutes hors de la fourchette des premières minutes.
    Pas de nouvelle entrée dans la dernière heure. Renvoie (haut, bas, signal ou None)."""
    four = [b for b in seance if b["case"] < nb_fourchette]
    if len(four) < nb_fourchette:
        return None, None, None
    haut, bas = max(b["h"] for b in four), min(b["l"] for b in four)
    for i, b in enumerate(seance):
        if b["case"] < nb_fourchette:
            continue
        if b["case"] > derniere_case - 12:
            break
        if b["c"] > haut:
            return haut, bas, dict(sens="achat", i=i, prix=b["c"], t=b["t"])
        if b["c"] < bas:
            return haut, bas, dict(sens="vente", i=i, prix=b["c"], t=b["t"])
    return haut, bas, None


def suivre(bougies, sens, entree, stop, objectif):
    """Ce qui arrive après l'entrée : objectif, stop ou rien jusqu'à la fin de séance.
    Si les deux sont touchés dans la même bougie, on compte le stop (prudence)."""
    risque = abs(entree - stop)
    for b in bougies:
        if sens == "achat":
            if b["l"] <= stop:
                return "stop", -1.0, b["t"]
            if b["h"] >= objectif:
                return "objectif", abs(objectif - entree) / risque, b["t"]
        else:
            if b["h"] >= stop:
                return "stop", -1.0, b["t"]
            if b["l"] <= objectif:
                return "objectif", abs(objectif - entree) / risque, b["t"]
    fin = bougies[-1]["c"] if bougies else entree
    r = (fin - entree) / risque if sens == "achat" else (entree - fin) / risque
    return "aucun", r, None


def niveaux(sens, entree, atr, cfg):
    d = atr * cfg["stop_atr"]
    if sens == "achat":
        return entree - d, entree + d * cfg["objectif_ratio"]
    return entree + d, entree - d * cfg["objectif_ratio"]


def tendance_jours(BJ):
    """Tendance de fond : le prix est-il au-dessus de sa moyenne des 20 derniers jours ?"""
    cl = [b["c"] for b in BJ]
    m20 = statistics.mean(cl[-20:])
    return ("hausse" if cl[-1] > m20 else "baisse"), m20


# ---------- le plan complet sur un marché ----------

def plan(d, cfg):
    """Analyse la dernière séance d'un marché et construit le plan entrée / stop / objectif."""
    sym = d["sym"]
    mi = info(sym)
    zone = mi["zone"]
    S, nb_cases = seances(d["B5"], zone)
    if not S:
        raise RuntimeError("aucune séance trouvée pour %s" % sym)
    table_atr, atr_dernier = atr_quotidien(d["BJ"])
    nb_four = max(1, int(cfg["fourchette_minutes"]) // 5)
    derniere_case = nb_cases - 1
    jour, seance = S[-1]
    atr = atr_avant(table_atr, jour, atr_dernier)
    der = d["B5"][-1]
    prix = der["c"]
    fond, m20 = tendance_jours(d["BJ"])
    # séance ouverte : dernière bougie récente (le retard Yahoo peut aller jusqu'à 20 min)
    ouverte = (time.time() - seance[-1]["t"] < 35 * 60) and seance[-1]["case"] < derniere_case
    reste = (derniere_case - seance[-1]["case"]) if ouverte else 0
    haut, bas, sig = cassure(seance, nb_four, derniere_case)
    p = dict(sym=sym, nom=mi["nom"], zone=zone, devise=d["meta"].get("currency") or "USD", jour=jour,
             ouverte=ouverte, minutes_restantes=reste * 5, prix=prix, heure_donnees=der["t"], atr=atr,
             fond=fond, moyenne20=m20, fourchette_haut=haut, fourchette_bas=bas, nb_fourchette=nb_four,
             ouverture_seance=seance[0]["o"], haut_seance=max(b["h"] for b in seance),
             bas_seance=min(b["l"] for b in seance), seances=S, nb_cases=nb_cases, table_atr=table_atr,
             atr_dernier=atr_dernier, signal=sig, resultat=None, maintenant_possible=False)
    t0 = seance[0]["t"] - seance[0]["case"] * 300
    p["horaires"] = "%s - %s" % (heure_paris(t0), heure_paris(t0 + nb_cases * 300))

    if haut is None:
        p["etat"] = "construction" if ouverte else "incomplete"
        sens = "achat" if fond == "hausse" else "vente"
        p.update(sens=sens, entree=prix, depart_case=nb_four, mode="type")
    elif sig is None:
        sens = "achat" if fond == "hausse" else "vente"
        entree = haut if sens == "achat" else bas
        if ouverte and reste > 12:
            p.update(etat="attente", sens=sens, entree=entree, depart_case=seance[-1]["case"] + 1,
                     mode="conditionnel", maintenant_possible=True)
        else:
            p.update(etat="sans_signal", sens=sens, entree=prix, depart_case=nb_four, mode="type")
    else:
        sens, entree = sig["sens"], sig["prix"]
        stop, obj = niveaux(sens, entree, atr, cfg)
        apres = seance[sig["i"] + 1:]
        issue, r, t_issue = suivre(apres, sens, entree, stop, obj)
        p["resultat"] = dict(issue=issue, r=r, t=t_issue)
        if ouverte and issue == "aucun":
            # trade en cours : entrer MAINTENANT se ferait au prix actuel
            p.update(etat="en_cours", sens=sens, entree=entree, entree_maintenant=prix,
                     depart_case=seance[-1]["case"] + 1, mode="maintenant", maintenant_possible=reste > 6)
        else:
            p.update(etat="fini", sens=sens, entree=entree, depart_case=seance[sig["i"]]["case"] + 1,
                     mode="signal")
    p["stop"], p["objectif"] = niveaux(p["sens"], p["entree"], atr, cfg)
    p["ratio"] = abs(p["objectif"] - p["entree"]) / abs(p["entree"] - p["stop"])
    if p.get("entree_maintenant") is not None:
        e = p["entree_maintenant"]
        gain, perte = (p["objectif"] - e, e - p["stop"]) if p["sens"] == "achat" else (e - p["objectif"], p["stop"] - e)
        p["ratio_maintenant"] = gain / perte if perte > 0 and gain > 0 else 0.0
    return p


# ---------- la machine à remonter le temps ----------

def machine(p, cfg, graine=2026):
    """Rejoue N fois la suite de la séance en tirant au hasard, pour chaque tranche de 5 minutes,
    une vraie bougie passée de la MÊME heure (60 derniers jours). Puis le vrai historique de la règle."""
    import random
    rnd = random.Random(graine)
    S, nb_cases = p["seances"], p["nb_cases"]
    # réservoir de mouvements par tranche horaire : (haut, bas, clôture) relatifs à la clôture d'avant
    reservoir = {k: [] for k in range(nb_cases)}
    for _, se in S:
        for a, b in zip(se, se[1:]):
            if b["case"] == a["case"] + 1 and a["c"] > 0:
                reservoir[b["case"]].append((b["h"] / a["c"], b["l"] / a["c"], b["c"] / a["c"]))
    tous = [x for v in reservoir.values() for x in v]
    sens = p["sens"]
    e = p.get("entree_maintenant") if p["mode"] == "maintenant" else p["entree"]
    stop, obj = p["stop"], p["objectif"]
    risque = abs(e - stop)
    cases = list(range(p["depart_case"], nb_cases))
    n = int(cfg["simulations"])
    cpt = dict(objectif=0, stop=0, aucun=0)
    somme_r = 0.0
    if cases and risque > 0:
        for _ in range(n):
            px = e
            issue = None
            for k in cases:
                h, l, c = rnd.choice(reservoir[k] or tous)
                hi, lo = px * h, px * l
                if sens == "achat":
                    if lo <= stop:
                        issue, r = "stop", -1.0
                    elif hi >= obj:
                        issue, r = "objectif", (obj - e) / risque
                else:
                    if hi >= stop:
                        issue, r = "stop", -1.0
                    elif lo <= obj:
                        issue, r = "objectif", (e - obj) / risque
                if issue:
                    break
                px *= c
            if not issue:
                issue, r = "aucun", ((px - e) if sens == "achat" else (e - px)) / risque
            cpt[issue] += 1
            somme_r += r
    else:
        n = 0
    sim = dict(n=n, tranches=len(cases), **{k: (100.0 * v / n if n else 0.0) for k, v in cpt.items()},
               r_moyen=(somme_r / n if n else 0.0))

    # le vrai historique : la même règle sur chaque séance passée complète
    nb_four = p["nb_fourchette"]
    hist = dict(objectif=0, stop=0, aucun=0, signaux=0, seances=0, r=[])
    for jour, se in S:
        if jour == p["jour"] and p["ouverte"]:
            continue
        hist["seances"] += 1
        haut, bas, sig = cassure(se, nb_four, nb_cases - 1)
        if not sig:
            continue
        atr = atr_avant(p["table_atr"], jour, p["atr_dernier"])
        st, ob = niveaux(sig["sens"], sig["prix"], atr, cfg)
        issue, r, _ = suivre(se[sig["i"] + 1:], sig["sens"], sig["prix"], st, ob)
        hist["signaux"] += 1
        hist[issue] += 1
        hist["r"].append(r)
    k = hist["signaux"]
    hist.update({x + "_pct": (100.0 * hist[x] / k if k else 0.0) for x in ("objectif", "stop", "aucun")})
    hist["r_moyen"] = statistics.mean(hist["r"]) if k else 0.0

    if (k >= 15 and sim["r_moyen"] > 0.05 and hist["r_moyen"] > 0.05
            and sim["objectif"] * p["ratio"] > sim["stop"]):
        verdict = "PLUTÔT FAVORABLE : la simulation et l'historique penchent du bon côté."
        code = "favorable"
    elif sim["r_moyen"] < -0.05 and (k == 0 or hist["r_moyen"] < 0):
        verdict = "DÉFAVORABLE : le stop gagne plus souvent qu'il ne devrait."
        code = "defavorable"
    else:
        verdict = "PILE OU FACE : aucun avantage net, ni dans un sens ni dans l'autre."
        code = "neutre"
    if 0 < k < 15:
        verdict += " Attention : seulement %d signaux dans l'historique, c'est peu." % k
    return dict(sim=sim, hist=hist, verdict=verdict, code=code)


# ---------- la taille de position ----------

def taux_vers_devise(devise):
    """Combien vaut 1 euro dans la devise du marché."""
    if devise == "EUR":
        return 1.0
    try:
        B, _ = telecharger("EUR%s=X" % devise, "1d", "5d")
        return B[-1]["c"]
    except Exception:
        return None


def budget(p, cfg, taux=None):
    mi = info(p["sym"])
    taux = taux if taux is not None else taux_vers_devise(p["devise"])
    risque_eur = cfg["compte_eur"] * cfg["risque_par_trade_pct"] / 100.0
    e = p.get("entree_maintenant") if p["mode"] == "maintenant" else p["entree"]
    dist = abs(e - p["stop"])
    res = dict(risque_eur=risque_eur, distance_stop=dist, taux=taux, entree=e, unite=mi["unite"])
    if not taux or dist <= 0:
        res["erreur"] = "conversion impossible"
        return res
    qte = risque_eur * taux / dist
    res["quantite"] = qte
    res["valeur_eur"] = qte * e / taux
    res["effet_levier"] = res["valeur_eur"] / cfg["compte_eur"]
    res["gain_objectif_eur"] = qte * abs(p["objectif"] - e) / taux
    note = None
    if mi.get("entier"):
        if qte < 1:
            res["mini_impossible"] = True
            res["risque_mini_eur"] = dist / taux
            note = "Moins d'une action : il faudrait des actions fractionnées. 1 action risquerait %s €." % nb(dist / taux)
        else:
            res["quantite_arrondie"] = math.floor(qte)
    if mi.get("lot"):
        lots = qte / mi["lot"]
        res["lots"] = lots
        if lots < mi["lot_min"]:
            res["mini_impossible"] = True
            res["risque_mini_eur"] = mi["lot_min"] * mi["lot"] * dist / taux
            note = "Moins que le plus petit lot (%s) : le plus petit lot risquerait %s €." % (
                nb(mi["lot_min"]), nb(res["risque_mini_eur"]))
    res["note"] = note
    return res


# ---------- le journal du jour (pour la limite de pertes et de trades) ----------

def journal_du_jour():
    """Lit analyses/journal.csv : date;marche;resultat_eur. Renvoie (nombre de trades, perte du jour en €)."""
    p = os.path.join(ICI, "analyses", "journal.csv")
    auj = time.strftime("%Y-%m-%d")
    n, total = 0, 0.0
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            for ligne in f:
                morceaux = [x.strip() for x in ligne.replace(",", ";", 2).split(";")]
                if len(morceaux) >= 3 and morceaux[0] == auj:
                    n += 1
                    try:
                        total += float(morceaux[2].replace("€", "").replace(" ", ""))
                    except ValueError:
                        pass
    return n, total


def risque(p, sim, bud, cfg):
    """Le contrôle final : chaque règle est OK ou NON. Une seule NON = REFUSÉ."""
    n_trades, resultat_jour = journal_du_jour()
    perte_max = cfg["compte_eur"] * cfg["perte_max_jour_pct"] / 100.0
    controles = []

    def ajoute(ok, texte):
        controles.append((ok, texte))

    if p["mode"] == "conditionnel":
        ajoute(True, "Signal : prêt, il faut une clôture 5 minutes %s %s" % (
            "au-dessus de" if p["sens"] == "achat" else "en dessous de", fmt(p["entree"])))
    elif p["mode"] == "maintenant":
        ajoute(p["maintenant_possible"], "Signal : parti à %s, encore ouvert" % heure_cloture(p["signal"]["t"]))
    else:
        raisons = dict(construction="la fourchette d'ouverture n'est pas encore finie",
                       incomplete="séance trop courte pour la règle",
                       sans_signal="aucune cassure sur cette séance",
                       fini="le trade de la séance est déjà joué ou la séance est finie")
        ajoute(False, "Signal : aucun trade possible maintenant (%s)" % raisons.get(p["etat"], p["etat"]))
    ajoute(p["ouverte"] and p["minutes_restantes"] >= 30,
           "Séance : %s" % ("ouverte, encore %s" % duree(p["minutes_restantes"]) if p["ouverte"] else "fermée"))
    ratio = p.get("ratio_maintenant", p["ratio"]) if p["mode"] == "maintenant" else p["ratio"]
    ajoute(ratio >= cfg["ratio_min"], "Gain / risque : %s (minimum %s)" % (nb(ratio, 1), nb(cfg["ratio_min"], 1)))
    risque_reel = bud.get("risque_mini_eur", bud["risque_eur"]) if bud.get("mini_impossible") else bud["risque_eur"]
    ajoute(risque_reel <= bud["risque_eur"] + 1e-9,
           "Risque du trade : %s € (maximum %s €)" % (nb(risque_reel), nb(bud["risque_eur"])))
    perte_jour = max(0.0, -resultat_jour)
    ajoute(perte_jour + risque_reel <= perte_max,
           "Perte du jour : %s € + ce trade %s € (maximum %s €)" % (nb(perte_jour), nb(risque_reel), nb(perte_max)))
    ajoute(n_trades < cfg["trades_max_jour"], "Trades du jour : %d (maximum %d)" % (n_trades, cfg["trades_max_jour"]))
    ajoute(sim["code"] != "defavorable", "Machine à remonter le temps : %s" % sim["code"].replace("defavorable", "défavorable"))
    valide = all(ok for ok, _ in controles)
    return dict(valide=valide, controles=controles, trades_jour=n_trades, resultat_jour=resultat_jour)


# ---------- l'affichage ----------

def duree(minutes):
    h, m = divmod(int(minutes), 60)
    return ("%d h %02d" % (h, m)) if h else ("%d min" % m)


def fmt(x, ref=None):
    """Prix à la française. ref : le prix du marché, pour garder le même nombre de décimales."""
    if x is None:
        return "-"
    a = abs(ref if ref else x)
    dec = 1 if a >= 1000 else 2 if a >= 10 else 3 if a >= 2 else 5
    return nb(x, dec)


def pct(x):
    return ("%.0f %%" % x)


def heure_fin_entrees(p):
    """Dernière heure d'entrée : une heure avant la fin de la séance (heure de Paris)."""
    z = ZONES[p["zone"]]["fermeture"]
    t = p["seances"][-1][1][-1]["t"]
    fin_locale = heure_locale(t, p["zone"]).replace(hour=z[0], minute=z[1]) - timedelta(hours=1)
    return heure_paris(t + (fin_locale - heure_locale(t, p["zone"])).total_seconds())


def titre(p):
    return "%s (%s)" % (p["nom"], p["sym"])


def executer(fonction):
    """Lance l'outil ; en cas de souci (réseau, marché inconnu), un message simple au lieu d'une erreur."""
    sortie_utf8()
    try:
        fonction()
    except Exception as e:
        print("Impossible de finir l'analyse : %s" % str(e)[:200])
        print("Vérifie ta connexion internet, ou essaie un autre nom de marché (exemple : or, nasdaq, cac, bitcoin).")
        sys.exit(1)


def lire_arguments(un_seul=False):
    """Les symboles ou noms tapés après la commande. un_seul : tout forme un seul nom (« le nasdaq »)."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if un_seul:
        return [symbole(" ".join(args))] if args else []
    return [symbole(a) for a in args]
