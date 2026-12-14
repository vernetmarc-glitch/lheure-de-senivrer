#!/usr/bin/env python3
"""Instrumente force.F90 de Phantom : pour chaque particule placée dans un rang de pas profond
(ibin >= RANG), écrit dans fort.77 la contrainte qui a fixé son pas (dtchar), son pas propre
avant le limiteur de voisins (Saitoh & Makino), le rang des voisins, dt_C, dt_f, dt_drag,
ts_min, v_sig, h, |f|² et sa position. Usage : python3 instrumente.py ph/src/main/force.F90 12
"""
import sys
f, rang = sys.argv[1], int(sys.argv[2])
s = open(f).read()
ancre = "    ibin(i) = max(ibin(i),ibin_neighi-1_1)\n"
assert s.count(ancre) == 1
ajout = ancre + f"""    if (ibin(i) >= {rang}) then
!$omp critical (diagpas)
       write(77,'(i8,1x,l1,1x,a12,2(1x,i3),12(1x,es11.4))') i,iamdusti,dtchar,int(ibin(i)),int(ibin_neighi), &
            dti,dtc,dtf,dtdrag,ts_min,vsigmax,hi,f2i,fonrmaxi,xi,yi,zi
!$omp end critical (diagpas)
    endif
"""
s = s.replace(ancre, ajout)
open(f, "w").write(s)
print("force.F90 instrumenté (rang >=", rang, ")")
