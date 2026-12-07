#!/usr/bin/env python3
"""Diagnostic visuel du disque C : Σ_poussière vue de face (log) et profils azimutaux, dernière sortie."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, __import__("os").path.dirname(__file__))
from assembler import Grille, profil, R0_UA, AN_PAR_UNITE

g = Grille(sys.argv[1]); ns = g.sorties(); n = ns[-1]
sd = g.champ("dust1dens", n) + g.champ("dust2dens", n); sg = g.champ("gasdens", n)
sd0 = g.champ("dust1dens", ns[0]) + g.champ("dust2dens", ns[0]); sg0 = g.champ("gasdens", ns[0])
rm = np.sqrt(0.5 * (g.ye[1:] ** 2 + g.ye[:-1] ** 2)) * R0_UA
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5), facecolor="k")
R, P = np.meshgrid(g.ye * R0_UA, g.xe)
v = np.log10(np.maximum(sd.T / sd0.max(), 1e-6))
ax[0].pcolormesh(R * np.cos(P), R * np.sin(P), v, vmin=-4, vmax=0.5, cmap="inferno", shading="flat")
ax[0].set_aspect(1); ax[0].set_xlim(-130, 130); ax[0].set_ylim(-130, 130); ax[0].axis("off")
ax[0].set_title(f"Σ poussière (log), t = {n * g.dt_sortie * AN_PAR_UNITE:,.0f} ans".replace(",", " "), color="w")
ax[1].semilogy(rm, profil(g, sd) / profil(g, sd0).max(), color="orange", label="poussière")
ax[1].semilogy(rm, profil(g, sg) / profil(g, sg0).max(), color="c", label="gaz")
for rp in (13.2, 32.3, 68.8):
    ax[1].axvline(rp, color="w", lw=0.5, ls=":")
ax[1].set_xlim(8, 150); ax[1].set_ylim(1e-4, 30); ax[1].set_facecolor("k"); ax[1].tick_params(colors="w")
ax[1].set_xlabel("R (UA)", color="w"); ax[1].legend()
fig.savefig(sys.argv[2], dpi=80, facecolor="k")
