#!/usr/bin/env python3
"""Pas de Courant d'un grain mesuré à l'échelle du noyau qui porte son interaction avec le gaz.

    python3 courant_paire.py ph/src/main/force.F90

Diagnostic du 30/11 (labo/soleil/disque/diagnostic/) : dans l'anneau de poussière à 21 UA, les
galets se rassemblent en une couche très mince (h_grain ≈ 0,06–0,1 UA). Phantom (force.F90) calcule
le pas de Courant d'un grain avec SON h (dt = C h_i / v_sig), mais v_sig y reçoit la vitesse
relative des particules de gaz dont le noyau, large de 2 h_gaz ≈ 4–10 UA, contient le grain : le
cisaillement képlérien à travers ce noyau (≈ 1 km/s, × β = 2) contre une longueur de 0,1 UA donne
un pas cent fois trop court, qui se propage à tout le disque par le limiteur de voisins.

Or l'interaction gaz–grain (traînée) est calculée avec le noyau le plus large de la paire
(force.F90 : « use the drag kernel », q2i < q2j). Le critère de Courant d'une paire doit porter sur
la longueur sur laquelle elle interagit : pour un grain i et un gaz j de h_j > h_i, la vitesse de
signal de la paire est ramenée à v_sig × h_i / h_j, ce qui revient à dt = C h_j / v_sig. Les paires
grain–grain gardent h_i ; le gaz garde son critère inchangé ; le pas de traînée (0,9 t_s) n'est
pas touché. Choix numérique signalé, pas une physique nouvelle.
"""
import sys

f = sys.argv[1]
s = open(f).read()

# 1) branche « paires qui ne sont pas gaz–gaz » (vue depuis i)
a1 = """          !-- v_sig for pairs of particles that are not gas-gas
          vsigi = max(-projv,0.0)
          if (vsigi > vsigmax) vsigmax = vsigi
"""
n1 = """          !-- v_sig for pairs of particles that are not gas-gas
          vsigi = max(-projv,0.0)
          !-- chantier soleil : grain i, gaz j plus large -> Courant a l'echelle h_j du noyau de traînee
          if (iamdusti .and. iamgasj .and. hi*hj1 < 1.) vsigi = vsigi*hi*hj1
          if (vsigi > vsigmax) vsigmax = vsigi
"""
assert s.count(a1) == 1, "ancre 1"
s = s.replace(a1, n1)

# 2) termes de j quand j est du gaz (usej) : v_sig_j = v_wave,j − β v·r̂
a2 = """                vsigj = max(vwavej - beta*projv,0.)
                vsigavj = max(alphaj*vwavej - beta*projv,0.)
             endif
             if (vsigj > vsigmax) vsigmax = vsigj
"""
n2 = """                vsigj = max(vwavej - beta*projv,0.)
                vsigavj = max(alphaj*vwavej - beta*projv,0.)
             endif
             if (iamdusti .and. hi*hj1 < 1.) then
                if (vsigj*hi*hj1 > vsigmax) vsigmax = vsigj*hi*hj1
             else
                if (vsigj > vsigmax) vsigmax = vsigj
             endif
"""
assert s.count(a2) == 1, "ancre 2"
s = s.replace(a2, n2)
open(f, "w").write(s)
print("force.F90 : Courant des grains à l'échelle du noyau de la paire gaz–grain")
