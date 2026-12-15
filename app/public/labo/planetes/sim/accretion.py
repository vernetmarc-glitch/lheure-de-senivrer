#!/usr/bin/env python3
"""Accrétion des planètes telluriques avec REBOUND (chantier S2, N4–N5).

    python3 accretion.py --graine 1 --grossi 10 --duree 3e6 --mur 19000 --sortie run_1

Phase des impacts géants, après la dissipation du gaz : des embryons planétaires (de la
taille de la Lune à celle de Mars) sur des orbites presque circulaires, de 0,5 à 3 UA,
avec Jupiter et Saturne sur leurs orbites actuelles. Calcul à N corps réel (REBOUND,
intégrateur hybride MERCURIUS : WHFast loin des rencontres, IAS15 pendant les rencontres
proches), collisions détectées et fusionnées (masse et quantité de mouvement conservées).

Modèles (--modele) :
  « mmsn »   : disque de la nébuleuse de masse minimale, 0,5–3 UA, appauvri au-delà de 1,2 UA ;
  « anneau » : anneau étroit de 2 M⊕ entre 0,7 et 1,0 UA (Hansen 2009 ; Walsh et al. 2011),
               plus la ceinture primitive 2–3 UA.
  Ensemble « mars » (15/12/2026), visé contre les deux échecs de l'ensemble 69–100 (Mars
  absent dans 26 calculs sur 32 faute de matière au-delà de 1 UA ; ceinture 2–3 UA mal
  nettoyée, 50–100 % restants en 60 Ma ; Terre souvent trop lourde) :
  « anneau-queue »      : anneau de 1,8 M⊕ (36 × 0,05 M⊕) entre 0,7 et 1,0 UA, plus une
                          région de Mars appauvrie, 6 embryons de 0,025 M⊕ entre 1,15 et
                          1,75 UA (Izidoro et al. 2014 ; queue du disque tronqué, Walsh et al.
                          2011), plus la ceinture primitive ;
  « anneau-eejs »       : anneau de 1,8 M⊕ et ceinture, Jupiter et Saturne excentriques
                          (e = 0,1 chacun, « EEJS », Raymond et al. 2009 : Mars petit,
                          ceinture vidée) ;
  « anneau-queue-eejs » : les deux.

Hypothèses, signalées sur la page :
  - densité de surface des solides Σ = 7,1 g/cm² (r/1 UA)^-1,5 (nébuleuse de masse minimale,
    Hayashi 1981 ; masse totale des embryons ≈ 1,9 M⊕, proche des quatre planètes
    telluriques réunies, 1,98 M⊕), appauvrie d'un facteur 4
    au-delà de 1,2 UA (disque tronqué, comme après le « grand virement de bord » de
    Jupiter, Walsh et al. 2011 ; Hansen 2009) ;
  - embryons espacés de 7 rayons de Hill mutuels (Kokubo & Ida 1998), excentricités et
    inclinaisons initiales tirées jusqu'à 0,03 et 0,015 rad ;
  - rayons des corps grossis d'un facteur f (densité 4 g/cm³ × f³ en moins) pour que les
    collisions surviennent plus vite : le calendrier est ensuite recalé sur les âges
    publiés (`calendrier` dans l'assembleur), jamais lu tel quel.

Sorties (`<sortie>/`) : `etat.npz` (instants, éléments orbitaux, masses de chaque corps par
identifiant), `evenements.json` (fusions, éjections, chutes sur le Soleil), réécrits à
chaque point de sauvegarde ; `archive.bin` (SimulationArchive REBOUND) pour reprendre.
"""
import argparse
import json
import math
import os
import time

import numpy as np
import rebound

M_TERRE = 3.0035e-6     # M☉
UA_CM = 1.495978707e13
MSOL_G = 1.98847e33


def rayon(m, f):
    """Rayon (UA) d'un corps de masse m (M☉), densité 4 g/cm³, grossi d'un facteur f."""
    return f * (3 * m * MSOL_G / (4 * math.pi * 4.0)) ** (1 / 3) / UA_CM


def anneau_embryons(sim, rng, f, sigma1, a0, a1, appauvri_apres, facteur):
    """Embryons à l'isolement, espacés de 7 rayons de Hill mutuels, de a0 à a1 (UA)."""
    a, n = a0, 0
    while a < a1:
        sig = sigma1 * a ** -1.5 * (1.0 if a < appauvri_apres else facteur)
        m = 0.05 * M_TERRE
        for _ in range(40):   # masse de l'anneau de largeur 7 R_H mutuels
            da = 7 * a * (2 * m / 3) ** (1 / 3)
            m = 2 * math.pi * a * da * UA_CM ** 2 * sig / MSOL_G
        sim.add(m=m, a=a, e=rng.uniform(0, 0.03), inc=rng.uniform(0, 0.015),
                Omega=rng.uniform(0, 2 * math.pi), omega=rng.uniform(0, 2 * math.pi),
                M=rng.uniform(0, 2 * math.pi), r=rayon(m, f), name=str(10 + n_noms[0]))
        n_noms[0] += 1
        a += da
        n += 1
    return n


n_noms = [0]


def conditions_initiales(sim, rng, f, sigma1, modele="mmsn"):
    eejs = modele.endswith("eejs")   # Raymond et al. 2009 : Jupiter 5,25 UA, Saturne 9,54 UA, e = 0,1
    sim.add(m=1.0, r=0.00465, name="0")
    if eejs:
        sim.add(m=9.5479e-4, a=5.25, e=0.1, inc=0.0228, Omega=1.753, omega=4.78, M=0.3, r=4.67e-4, name="1")
        sim.add(m=2.8588e-4, a=9.54, e=0.1, inc=0.0434, Omega=1.984, omega=5.92, M=5.5, r=3.89e-4, name="2")
    else:
        sim.add(m=9.5479e-4, a=5.2026, e=0.0484, inc=0.0228, Omega=1.753, omega=4.78, M=0.3, r=4.67e-4, name="1")
        sim.add(m=2.8588e-4, a=9.5549, e=0.0555, inc=0.0434, Omega=1.984, omega=5.92, M=5.5, r=3.89e-4, name="2")
    n_noms[0] = 0
    if modele.startswith("anneau-"):
        for k in range(36):   # anneau de 1,8 M⊕ (V + T réelles : 1,82 M⊕)
            m = 0.05 * M_TERRE
            sim.add(m=m, a=rng.uniform(0.7, 1.0), e=rng.uniform(0, 0.01), inc=rng.uniform(0, 0.005),
                    Omega=rng.uniform(0, 2 * math.pi), omega=rng.uniform(0, 2 * math.pi),
                    M=rng.uniform(0, 2 * math.pi), r=rayon(m, f), name=str(10 + n_noms[0]))
            n_noms[0] += 1
        if "queue" in modele:   # région de Mars appauvrie : 0,15 M⊕ en 6 embryons, 1,15–1,75 UA
            for k in range(6):
                m = 0.025 * M_TERRE
                sim.add(m=m, a=1.15 + 0.1 * k + rng.uniform(0, 0.1), e=rng.uniform(0, 0.02), inc=rng.uniform(0, 0.01),
                        Omega=rng.uniform(0, 2 * math.pi), omega=rng.uniform(0, 2 * math.pi),
                        M=rng.uniform(0, 2 * math.pi), r=rayon(m, f), name=str(10 + n_noms[0]))
                n_noms[0] += 1
        anneau_embryons(sim, rng, f, sigma1, 2.0, 3.0, 0.0, 0.25)
        return n_noms[0]
    if modele == "anneau":
        # Hansen 2009 : 2 M⊕ en corps égaux entre 0,7 et 1,0 UA (disque tronqué par le grand
        # virement de bord de Jupiter, Walsh et al. 2011) ; 40 embryons de 0,05 M⊕ (Hansen : 400
        # de 0,005) ; au-delà, la ceinture d'astéroïdes primitive, 2–3 UA, nébuleuse de masse
        # minimale appauvrie ×4 comme dans le modèle « mmsn ».
        for _ in range(40):
            m = 0.05 * M_TERRE
            sim.add(m=m, a=rng.uniform(0.7, 1.0), e=rng.uniform(0, 0.01), inc=rng.uniform(0, 0.005),
                    Omega=rng.uniform(0, 2 * math.pi), omega=rng.uniform(0, 2 * math.pi),
                    M=rng.uniform(0, 2 * math.pi), r=rayon(m, f), name=str(10 + n_noms[0]))
            n_noms[0] += 1
        anneau_embryons(sim, rng, f, sigma1, 2.0, 3.0, 0.0, 0.25)
        return n_noms[0]
    anneau_embryons(sim, rng, f, sigma1, 0.5, 3.0, 1.2, 0.25)
    return n_noms[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graine", type=int, default=1)
    ap.add_argument("--grossi", type=float, default=10.0)
    ap.add_argument("--sigma", type=float, default=7.1)       # g/cm² à 1 UA (Hayashi 1981)
    ap.add_argument("--modele", default="mmsn", choices=["mmsn", "anneau", "anneau-queue", "anneau-eejs", "anneau-queue-eejs"])
    ap.add_argument("--duree", type=float, default=3e6)       # années simulées au plus
    ap.add_argument("--mur", type=float, default=3600)        # secondes de calcul au plus
    ap.add_argument("--pas_sortie", type=float, default=500)  # années entre deux sorties
    ap.add_argument("--sortie", default="run")
    ap.add_argument("--reprise", action="store_true")
    o = ap.parse_args()
    os.makedirs(o.sortie, exist_ok=True)
    arch = os.path.join(o.sortie, "archive.bin")
    f = o.grossi
    evts = []
    T, ELEM = [], []
    prec_E0 = None

    if o.reprise and os.path.exists(arch):
        sa = rebound.Simulationarchive(arch)
        sim = sa[-1]
        with open(os.path.join(o.sortie, "evenements.json")) as fh:
            prec = json.load(fh)
        evts = prec["evenements"]
        prec_E0 = prec.get("E0")
        z = np.load(os.path.join(o.sortie, "etat.npz"))
        T, ELEM = list(z["t"]), list(z["elem"])
        n_emb = prec["n_embryons"]
        m0 = prec["m_embryons_initiale"]
        # l'archive fait foi : on oublie ce qui a été noté après son dernier instantané
        garde = [k for k, t in enumerate(T) if t <= sim.t + 1e-6]
        T, ELEM = [T[k] for k in garde], [ELEM[k] for k in garde]
        evts = [e for e in evts if e["t"] <= sim.t + 1e-6]
    else:
        if os.path.exists(arch):
            os.remove(arch)
        sim = rebound.Simulation()
        sim.units = ("yr", "AU", "Msun")
        rng = np.random.default_rng(o.graine)
        n_emb = conditions_initiales(sim, rng, f, o.sigma, o.modele)
        m0 = sum(p.m for p in sim.particles[3:]) / M_TERRE
        sim.move_to_com()
    sim.integrator = "mercurius"
    sim.dt = 0.015                     # ≈ 1/24 de la période à 0,5 UA
    sim.collision = "direct"
    sim.track_energy_offset = 1
    NID = 10 + n_emb                   # identifiants 0 (Soleil), 1, 2 (géantes), 10… (embryons)

    def fusion(sim_ptr, col):
        s = sim_ptr.contents
        ps = s.particles
        i, j = col.p1, col.p2
        pi, pj = ps[i], ps[j]
        # le plus massif reste ; le Soleil absorbe tout ce qui le touche
        if pj.m > pi.m:
            i, j, pi, pj = j, i, pj, pi
        dv = math.sqrt((pi.vx - pj.vx) ** 2 + (pi.vy - pj.vy) ** 2 + (pi.vz - pj.vz) ** 2)
        dr = math.sqrt((pi.x - pj.x) ** 2 + (pi.y - pj.y) ** 2 + (pi.z - pj.z) ** 2)
        vesc = math.sqrt(2 * s.G * (pi.m + pj.m) / max(dr, 1e-12))
        evts.append({"t": s.t, "type": "fusion" if int(pi.name) != 0 else "soleil",
                     "reste": int(int(pi.name)), "absorbe": int(int(pj.name)),
                     "m_reste": pi.m / M_TERRE, "m_absorbe": pj.m / M_TERRE,
                     "v_sur_vesc": dv / vesc, "a_reste": None})
        m = pi.m + pj.m
        # énergie dissipée par la fusion (choc parfaitement inélastique) : portée au compte
        # d'énergie de REBOUND, pour que l'erreur d'énergie mesure le seul intégrateur
        G = s.G
        ke = 0.5 * pi.m * pj.m / m * dv ** 2
        cm = [(getattr(pi, c) * pi.m + getattr(pj, c) * pj.m) / m for c in "xyz"]
        dpot = G * pi.m * pj.m / max(dr, 1e-12)
        for k in range(s.N):
            if k in (i, j):
                continue
            pk = ps[k]
            dpot += (-G * pk.m * m / math.dist(cm, (pk.x, pk.y, pk.z))
                     + G * pk.m * pi.m / math.dist((pi.x, pi.y, pi.z), (pk.x, pk.y, pk.z))
                     + G * pk.m * pj.m / math.dist((pj.x, pj.y, pj.z), (pk.x, pk.y, pk.z)))
        s.energy_offset -= dpot - ke
        for c in ("x", "y", "z", "vx", "vy", "vz"):
            setattr(pi, c, (getattr(pi, c) * pi.m + getattr(pj, c) * pj.m) / m)
        pi.m = m
        if int(pi.name) != 0:
            pi.r = rayon(m, f)
        return 2 if j == col.p2 else 1

    sim.collision_resolve = fusion

    def note():
        # éléments héliocentriques de chaque corps, rangés par identifiant
        e = np.zeros((NID, 8), dtype=np.float32)   # m (M⊕), a, e, inc, Ω, ω, M, r (UA)
        soleil = sim.particles[0]
        for p in sim.particles[1:]:
            h = int(p.name)
            if h >= NID:
                continue
            try:
                orb = p.orbit(primary=soleil)
                e[h] = [p.m / M_TERRE, orb.a, orb.e, orb.inc, orb.Omega, orb.omega, orb.M, p.r]
            except Exception:  # noqa: BLE001
                pass
        T.append(sim.t)
        ELEM.append(e)

    def sauve():
        sim.save_to_file(arch)          # instantané de reprise, au même instant que les sorties
        np.savez_compressed(os.path.join(o.sortie, "etat.npz"), t=np.array(T), elem=np.array(ELEM))
        with open(os.path.join(o.sortie, "evenements.json"), "w") as fh:
            json.dump({"graine": o.graine, "grossi": f, "sigma": getattr(o, "sigma", 10.0), "modele": o.modele, "n_embryons": n_emb,
                       "m_embryons_initiale": m0, "t": sim.t, "N": sim.N,
                       "erreur_energie": abs(sim.energy() / E0 - 1) if E0 else None, "E0": E0,
                       "evenements": evts}, fh)

    E0 = prec_E0 if o.reprise and prec_E0 else sim.energy()
    if not T:
        note()
    debut = time.time()
    dernier = debut
    tcible = sim.t
    while sim.t < o.duree and time.time() - debut < o.mur:
        tcible += o.pas_sortie
        sim.integrate(tcible, exact_finish_time=0)
        # éjections : au-delà de 100 UA ou orbite non liée hors de 20 UA
        soleil = sim.particles[0]
        partis = []
        for p in sim.particles[3:]:
            d = math.sqrt((p.x - soleil.x) ** 2 + (p.y - soleil.y) ** 2 + (p.z - soleil.z) ** 2)
            if d > 100 or (d > 20 and p.orbit(primary=soleil).e >= 1):
                partis.append(int(int(p.name)))
        for h in partis:
            pp = sim.particles[str(h)]
            evts.append({"t": sim.t, "type": "ejection", "reste": -1, "absorbe": h,
                         "m_reste": 0, "m_absorbe": pp.m / M_TERRE, "v_sur_vesc": None, "a_reste": None})
            sim.remove(pp.index)
        note()
        if time.time() - dernier > 120:
            sauve()
            dernier = time.time()
            n_emb_vivants = sim.N - 3
            print(f"t = {sim.t:,.0f} ans, {n_emb_vivants} corps, {len(evts)} événements, "
                  f"{time.time() - debut:.0f} s", flush=True)
            if n_emb_vivants <= 3:
                break
    sauve()
    print("fin", sim.t, sim.N - 3, "corps")


if __name__ == "__main__":
    main()
