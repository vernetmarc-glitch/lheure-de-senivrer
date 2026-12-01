#!/usr/bin/env python3
"""Instrumente force.F90 de Phantom : QUI est le voisin profond des particules lointaines ?

    python3 instrumente_voisin.py ph/src/main/force.F90 RANG RMIN

Diagnostic du 01/12 : toutes les particules du disque, jusqu'à 150 UA et au-delà, ont un voisin
au rang de pas le plus profond de toute la simulation (ibin_neighi = nbinmax), alors que leurs
voisins géométriques (dans la sortie synchronisée) ne le sont pas. Pour chaque paire où une
particule i à R > RMIN UA reçoit d'un voisin j un rang ibin_old(j) >= RANG, écrit dans fort.78 :
i, j, positions, h_i, h_j, q²_i, q²_j, ibin_old(j), ibin(j), type de j, signe de h_j (mort ?).
Au plus 400 000 lignes.
"""
import sys

f, rang, rmin = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
s = open(f).read()
ancre = "             ibin_neighi = max(ibin_neighi,ibin_old(j))\n"
assert s.count(ancre) == 1
ajout = ancre + f"""             if (ibin_old(j) >= {rang} .and. xi*xi + yi*yi > {rmin}**2) then
!$omp critical (diagvoisin)
                ndiagvoisin = ndiagvoisin + 1
                if (ndiagvoisin <= 400000) &
                   write(78,'(2(i8,1x),i3,1x,i3,1x,i2,1x,11(es11.4,1x))') &
                     i,j,int(ibin_old(j)),int(ibin(j)),iamtypej, &
                     xi,yi,zi,xyzh(1,j),xyzh(2,j),xyzh(3,j), &
                     1./hi1,xyzh(4,j),q2i,q2j,rij2
!$omp end critical (diagvoisin)
             endif
"""
s = s.replace(ancre, ajout)
u = " use part,        only:ibin_old,iamboundary\n"
assert s.count(u) == 1, "use ibin_old"
s = s.replace(u, " use part,        only:ibin_old,iamboundary,ibin\n")
# compteur global (module) : déclaré en tête du module force
i0 = s.index("\nmodule forces\n")
k = s.index("\n implicit none\n", i0) + len("\n implicit none\n")
s = s[:k] + " integer, save :: ndiagvoisin = 0\n" + s[k:]
open(f, "w").write(s)
print("force.F90 instrumenté : voisins profonds (rang >=", rang, ") des particules à R >", rmin, "UA")
