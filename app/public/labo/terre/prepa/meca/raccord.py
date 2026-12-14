"""Raccord des rotations Cao et al. 2024 -> PALEOMAP (chantier S3b), partagé par mecanique.py
(workflow) et par l'essai local (python3 raccord.py <donnees> [T1 BORD] : réécrit rot-C.bin
d'après raccord-cao.npz, export compact du workflow, et les points de la page).

Les deux modèles publiés placent un même morceau de croûte à des endroits différents vers
540–750 Ma : la différence d'un morceau, D = B·A⁻¹ (B : Cao, A : PALEOMAP), fait 80 à 110° en
médiane. L'essentiel est une rotation commune, presque autour de l'axe des pôles (axe à -57°
à -68° de latitude) : les deux modèles ne prennent pas le même méridien de référence, et la
longitude paléomagnétique est libre. Le raccord (08/12) :
  1. le modèle de Cao est tourné d'un angle fixe φ0 autour de l'axe des pôles sur toute sa
     durée (changement de méridien de référence : latitudes et mouvements relatifs publiés
     intacts) ; φ0 rapproche au mieux les morceaux des deux modèles de 540 à 750 Ma ;
  2. l'écart propre restant de chaque morceau est fondu de 540 à T1 Ma à vitesse presque
     constante (rampes douces de BORD Ma), au lieu d'une courbe en S sur 160 Ma dont le pic
     doublait la vitesse ; au-delà de 750 Ma (fin de PALEOMAP), la rotation PALEOMAP est tenue
     à sa valeur de 750 Ma (hypothèse du raccord) ; le chemin de chaque écart reste continu
     dans le temps (un écart qui passe 180° ne bascule plus de l'autre côté du globe) ;
  3. une plaque de Cao n'a de sens que tant que sa croûte existe : avant la naissance de sa
     croûte (en remontant le temps), sa rotation tombe parfois d'un bloc de 80 à 170° (610,
     810, 1010 Ma : raccords de fichiers du modèle). Les morceaux de cette plaque gardent donc
     la rotation de Cao de leur naissance ; et le relief de 540 Ma qui s'efface
     (PaleoDEM, jusqu'à 640 Ma) porté par une plaque de Cao pas encore née suit PALEOMAP.
"""
import sys, pathlib
import numpy as np

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
from cuire import qmul, qconj, qrot

T0, T1, BORD = 540.0, 750.0, 30.0
VIE = 40.0          # Ma : la page fait naître la croûte en ± 20 Ma (lissage de « vie »)


def qz(phi_deg):
    a = np.radians(phi_deg) / 2
    return np.array([0.0, 0.0, np.sin(a), np.cos(a)])


def profil(t, t0=T0, t1=T1, bord=BORD):
    """0 à t0, 1 à t1 : vitesse en trapèze (montée et descente de `bord` Ma), pic 1/(t1-t0-bord)."""
    t = np.asarray(t, np.float64)
    L = t1 - t0; b = min(bord, L / 2)
    def prim(x):          # primitive de la vitesse non normalisée
        x = np.clip(x, 0, L)
        a = np.minimum(x, b); r = np.clip(x - (L - b), 0, b)
        return a * a / (2 * b) + np.clip(np.minimum(x, L - b) - b, 0, None) + r - r * r / (2 * b)
    return prim(t - t0) / prim(L)


def lisse(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def naissances(rang, deb, croute, npair):
    """Par paire (rang 1..npair) : âge médian et âge le plus ancien de naissance de sa croûte
    (Ma ; 2040 : présente dès le début du modèle ; 0 : aucune croûte de Cao)."""
    med = np.zeros(npair); vieux = np.zeros(npair)
    m = croute & (rang > 0)
    r, d = rang[m] - 1, deb[m].astype(np.float64)
    o = np.lexsort((d, r)); r, d = r[o], d[o]
    deb_r = np.searchsorted(r, np.arange(npair)); fin_r = np.searchsorted(r, np.arange(npair), "right")
    for k in np.where(fin_r > deb_r)[0]:
        seg = d[deb_r[k]:fin_r[k]]; med[k] = seg[len(seg) // 2]; vieux[k] = seg[-1]
    return med, vieux


def phi0(QP, B_t, ppx, n, temps=range(540, 751, 10), cen=None):
    """Rotation autour de l'axe des pôles qui rapproche le mieux les centres des morceaux de
    Cao de ceux de PALEOMAP (somme pondérée des cosinus, balayage au degré)."""
    ok = ppx > 0
    best = (-1e18, 0.0)
    pa = [qrot(QP[ppx[ok], t], cen[ok]) for t in temps]
    pb = [qrot(B_t(t)[ok], cen[ok]) for t in temps]
    for phi in np.arange(-180.0, 180.0, 1.0):
        Z = np.broadcast_to(qz(phi), (int(ok.sum()), 4))
        s = sum((n[ok] * (qrot(Z, b) * a).sum(-1)).sum() for a, b in zip(pa, pb))
        if s > best[0]: best = (s, phi)
    return best[1]


def construire(QP, B_t, ppx, TM, phi, med, t1=T1, bord=BORD):
    """QH[paire, k] pour les instants TM (Ma, croissants depuis 540) ; B_t(t) : rotations Cao
    des paires à t, déjà gelées à la naissance de leur croûte. med : âge de naissance de la
    croûte la plus ancienne de la paire (0 : pas de croûte de Cao)."""
    npair = len(ppx); Z = np.broadcast_to(qz(phi), (npair, 4))
    QH = np.zeros((npair, len(TM), 4)); Dp = None
    for k, t in enumerate(TM):
        B = qmul(Z, B_t(int(t)))
        s = float(profil(t, T0, t1, bord))
        if s < 1:
            A = QP[ppx, int(min(t, QP.shape[1] - 1))]
            D = qmul(B, qconj(A))
            if Dp is None: D = np.where(D[:, 3:4] < 0, -D, D)
            else: D = np.where((D * Dp).sum(-1, keepdims=True) < 0, -D, D)      # chemin continu
            Dp = D
            # croûte de Cao pas encore née : son relief de 540 Ma (s'il en porte) suit PALEOMAP
            # (sans croûte de Cao, relief de 540 Ma seul, effacé à 640 Ma : PALEOMAP aussi)
            se = s * np.where(med > 0, lisse((med - t) / VIE + .5), 0.0)
            ang = 2 * np.arccos(np.clip(D[:, 3], -1, 1))                       # 0..2π, sans repli
            ax = D[:, :3] / np.maximum(np.linalg.norm(D[:, :3], axis=1, keepdims=True), 1e-12)
            Ds = np.concatenate([ax * np.sin(se * ang / 2)[:, None], np.cos(se * ang / 2)[:, None]], 1)
            QH[:, k] = np.where((ppx == 0)[:, None], B, qmul(Ds, A))
        else:
            QH[:, k] = B
    return QH


def vitesses(QH, TM, n, cen):
    """Vitesse des centres des morceaux (°/Ma) entre colonnes : médiane, 90e centile, maximum."""
    out = []
    for k in range(len(TM) - 1):
        a = qrot(QH[:, k], cen); b = qrot(QH[:, k + 1], cen)
        v = np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1))) / (TM[k + 1] - TM[k])
        o = np.argsort(v); c = np.cumsum(n[o]) / n.sum()
        out.append((TM[k], v[o][np.searchsorted(c, .5)], v[o][np.searchsorted(c, .9)], v[n > 0].max()))
    return out


if __name__ == "__main__":
    import json
    from PIL import Image
    from cuire import ecrire_rot
    D_ = pathlib.Path(sys.argv[1])
    t1 = float(sys.argv[2]) if len(sys.argv) > 2 else T1
    bord = float(sys.argv[3]) if len(sys.argv) > 3 else BORD
    z = np.load(ICI / "raccord-cao.npz")
    rot = np.load(ICI.parent / "intermediaires" / "rotations.npz")
    QP = rot["paleomap_q"].astype(np.float64)
    qc = z["qc"].astype(np.float64) / 32767; qc /= np.linalg.norm(qc, axis=-1, keepdims=True)
    ppx, n, cen = z["ppx"], z["n"], z["centre"].astype(np.float64)
    man = json.loads((D_ / "manifeste.json").read_text()); S = man["segments"]["C"]
    TM = np.arange(S["t0"], S["t1"] + 1, S["pasRot"])
    ancien = np.fromfile(D_ / "rot-C.bin", "<i2").astype(np.float64).reshape(S["rangees"], S["cols"], 4) / 32767
    p1 = np.asarray(Image.open(D_ / S["points"][0])).astype(np.int64)
    p2 = np.asarray(Image.open(D_ / S["points"][1])).astype(np.int64)
    rang = (p2[..., 0] + 256 * p2[..., 1]).ravel(); deb = p2[..., 2].ravel() * S["pasDebut"]
    med, vieux = naissances(rang, deb, (p1[..., 2].ravel() & 2) > 0, len(ppx))
    t0x = int(z["t0"]); tmx = t0x + qc.shape[1] - 1
    # gel à la naissance (+ 20 Ma) ; au-delà de l'export (1100 Ma), l'ancien fichier (Cao pur)
    gel = np.where(vieux > 0, vieux, 1e4)
    col = lambda t: int(np.clip((t - S["t0"]) // S["pasRot"], 0, S["cols"] - 1))
    def B_t(t):
        tg = np.minimum(t, gel)
        out = np.empty((len(ppx), 4))
        dedans = tg <= tmx
        out[dedans] = qc[np.where(dedans)[0], (np.maximum(tg[dedans], t0x) - t0x).astype(int)]
        hors = np.where(~dedans)[0]
        out[hors] = ancien[1:][hors, [col(x) for x in tg[hors]]]
        return out
    phi = phi0(QP, B_t, ppx, n, cen=cen)
    print(f"φ0 = {phi:.0f}° autour de l'axe des pôles")
    QH = np.array(ancien)
    QH[1:] = construire(QP, B_t, ppx, TM, phi, vieux, t1, bord)
    vv = vitesses(QH[1:], TM, n, cen)
    for t, m, p, x in vv[:200:5]:
        print(f"{t} Ma : vitesse des centres médiane {m:.2f}, 90e c. {p:.2f}, max {x:.1f} °/Ma")
    ecrire_rot(D_ / "rot-C.bin", QH)
    S["raccord"] = [540, int(t1)]; S["_raccord_Ma"] = t1 - 540; S["_phi0"] = phi
    (D_ / "manifeste.json").write_text(json.dumps(man, ensure_ascii=False, indent=0))
