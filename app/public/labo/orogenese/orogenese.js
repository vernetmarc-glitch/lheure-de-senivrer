// L'orogenèse géodynamique (S7b) : carte des Alpes faite des coupes calculées, et coupe à la demande.
import { creeCompteur } from "../../commun/compteur.js";

const $ = id => document.getElementById(id);
const q = new URLSearchParams(location.search);
const ALLURE = 1.5;            // millions d'années par seconde de lecture

const RECIT = [
  [-84, "Entre l'Europe et l'Adria, un océan étroit : la Téthys alpine. Au milieu, un haut-fond, le Briançonnais."],
  [-70, "L'Adria remonte vers le nord. Le plancher de l'océan plonge sous elle et disparaît, lentement, dans le manteau."],
  [-52, "La fosse avale l'océan jusqu'au bout. Le Briançonnais arrive au bord du gouffre."],
  [-42, "Les fragments se heurtent. Des écailles de roche s'empilent, glissent les unes sur les autres."],
  [-33, "L'océan s'est refermé. L'Europe s'enfonce à son tour : un continent descend à cent kilomètres, puis remonte."],
  [-29, "La plaque qui plongeait se rompt. Délestée, la chaîne remonte d'un coup et sort de la mer."],
  [-24, "Une chaîne neuve se dresse ; la pluie l'attaque aussitôt. Ces montagnes-là n'existent plus."],
  [-21, "Au sud, la Corse et la Sardaigne s'écartent : la Méditerranée s'ouvre devant Nice. Au nord, une mer étroite longe la chaîne."],
  [-12, "Le front avance vers l'Europe. Les reliefs se déplacent, s'usent, renaissent un peu plus loin."],
  [-4, "La chaîne s'use presque aussi vite qu'elle monte. Bientôt, le froid ; bientôt, les glaciers."],
  [-2.6, "Le froid est venu. Les glaciers descendent des sommets et creusent, cycle après cycle, les vallées que l'on connaît."],
  [-0.3, "Aujourd'hui : Grenoble au pied de Belledonne. Les roches de l'océan disparu affleurent là-haut, dans les cimes."],
];
const VILLES = [["Grenoble", 5.72, 45.19], ["Turin", 7.68, 45.07], ["Milan", 9.19, 45.46], ["Zurich", 8.54, 47.37], ["Nice", 7.27, 43.70], ["Lyon", 4.84, 45.76]];
const NOM_COURT = { "océan liguro-piémontais": "Téthys", "sédiments de la chaîne": "", "ophiolites": "restes de l’océan" };

async function gz(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + " : " + r.status);
  const s = r.body.pipeThrough(new DecompressionStream("gzip"));
  return new Uint8Array(await new Response(s).arrayBuffer());
}
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));

const etat = { t: -84, lecture: false, coupe: true };     // la coupe (la machine à laver) est montrée d'emblée
let meta, T, H, F, NX, NY, PAS, X0, Y0, coupe, couleursFrag, couleursLit;
const compteur = creeCompteur(document.body, { coin: "haut-droite", marge: 10 });

async function charger() {
  meta = await (await fetch("donnees/meta.json")).json();
  T = meta.temps_ma; const c = meta.carte;
  NX = c.nx; NY = c.ny; PAS = c.pas_km; X0 = c.x0_km; Y0 = c.y0_km;
  const b = await gz("donnees/" + c.fichier), n = NX * NY;
  H = new Int16Array(b.buffer, 0, n * T.length);
  F = new Uint8Array(b.buffer, 2 * n * T.length, n * T.length);
  const ic = Math.max(0, meta.coupes.findIndex(cp => cp.nom.startsWith("Grenoble")));
  const cp = meta.coupes[ic], bc = await gz("donnees/" + cp.fichier), k = T.length * cp.nz * cp.nx;
  coupe = { ...cp, mat: bc.subarray(0, k), topo: new Int16Array(bc.slice(k).buffer, 0, T.length * cp.nx) };
  couleursFrag = []; for (const f of meta.fragments) couleursFrag[f.id] = hex(f.couleur);
  couleursLit = []; for (const l of meta.lithologies) couleursLit[l.id] = hex(l.couleur);
  $("legende").innerHTML = meta.lithologies.map(l => `<span style="--c:${l.couleur}">${l.nom}</span>`).join("");
  // hypothèses du modèle, signalées comme telles (liste complète du paquet publié)
  const md = meta.modele, esc = s => s.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
  $("hypotheses").innerHTML = `<h2>Hypothèses du modèle</h2><p>${esc(md.code)}. Convergence imposée : ${esc(md.convergence)}. Grille de ${md.pas_km} km.</p>`
    + `<ul>${md.hypotheses.map(h => `<li>${esc(h)}</li>`).join("")}</ul>`;
  $("bhyp").addEventListener("click", () => { const e = $("hypotheses"); e.classList.toggle("vu"); $("bhyp").classList.toggle("actif", e.classList.contains("vu")); });
}

// ------------------------------------------------------------------ carte
const petit = document.createElement("canvas");
let img;
function indices(t) {
  const tt = Math.min(T[T.length - 1], Math.max(T[0], t));
  let k = 0; while (k < T.length - 2 && T[k + 1] <= tt) k++;
  const w = Math.min(1, Math.max(0, (tt - T[k]) / (T[k + 1] - T[k])));
  return [k, w];
}
function hauteurs(t) {
  const [k, w] = indices(t), n = NX * NY, o0 = k * n, o1 = (k + 1) * n, h = new Float32Array(n);
  for (let i = 0; i < n; i++) h[i] = H[o0 + i] * (1 - w) + H[o1 + i] * w;
  return [h, w < 0.5 ? k : k + 1];
}
let omb, fr_, fg_, fb_;
// relief fin (sim/relief_fin.py) : vallées et crêtes de 2 à 20 km, grille de 2 km calée sur les nœuds de la carte,
// chargé après la première image ; il fait la teinte et l'ombrage (rivages, sondes : la carte), vallées alpines comprises
const fin = { D: null, nx: 0, ny: 0, pas: 0, pasM: 0, z: null, omb: null };
async function chargerFin() {
  const rf = meta.relief_fin; if (!rf) return;
  const b = await gz("donnees/" + rf.fichier);
  const Typ = rf.type === "int16" ? Int16Array : Int8Array;
  Object.assign(fin, { D: new Typ(b.buffer, b.byteOffset, rf.nx * rf.ny * T.length), nx: rf.nx, ny: rf.ny, pas: rf.pas_km, pasM: rf.pas_m,
    z: new Float32Array(rf.nx * rf.ny), omb: new Float32Array(rf.nx * rf.ny) });
}
// altitude fine (carte bilinéaire aux nœuds de 2 km + relief fin interpolé dans le temps) et son ombrage
function ombrageFin(h, t) {
  const [k, w] = indices(t), n = fin.nx * fin.ny, o0 = k * n, o1 = (k + 1) * n, f = Math.round(PAS / fin.pas), z = fin.z, D = fin.D;
  for (let I = 0; I < fin.ny; I++) {
    const i = Math.min(NY - 2, (I / f) | 0), b = I / f - i;
    for (let J = 0; J < fin.nx; J++) {
      const j = Math.min(NX - 2, (J / f) | 0), a = J / f - j, p = i * NX + j;
      const hc = (h[p] * (1 - a) + h[p + 1] * a) * (1 - b) + (h[p + NX] * (1 - a) + h[p + NX + 1] * a) * b;
      const q = I * fin.nx + J;
      z[q] = hc + (D[o0 + q] * (1 - w) + D[o1 + q] * w) * fin.pasM;
    }
  }
  const ex = EXAG_FIN / (fin.pas * 1000), lx = -0.5, ly = 0.5, lz = 0.707, nx = fin.nx, ny = fin.ny;
  for (let I = 0; I < ny; I++) for (let J = 0; J < nx; J++) {
    const zx = (z[I * nx + Math.min(nx - 1, J + 1)] - z[I * nx + Math.max(0, J - 1)]) * 0.5 * ex;
    const zy = (z[Math.min(ny - 1, I + 1) * nx + J] - z[Math.max(0, I - 1) * nx + J]) * 0.5 * ex;
    fin.omb[I * nx + J] = Math.max(0, (-zx * lx - zy * ly + lz) / Math.hypot(zx, zy, 1));
  }
}
const EXAG_FIN = 4;
// poids de la B-spline cubique uniforme pour une position fractionnaire a ∈ [0, 1) (nœuds j−1, j, j+1, j+2)
const bspline = a => { const a2 = a * a, a3 = a2 * a, b = 1 - a;
  return [b * b * b / 6, (3 * a3 - 6 * a2 + 4) / 6, (-3 * a3 + 3 * a2 + 3 * a + 1) / 6, a3 / 6]; };
function dessinerCarte() {
  const [h, kf] = hauteurs(etat.t), off = kf * NX * NY, n = NX * NY;
  if (!omb) { omb = new Float32Array(n); fr_ = new Float32Array(n); fg_ = new Float32Array(n); fb_ = new Float32Array(n); }
  const ex = 3 / (PAS * 1000);                        // ombrage : soleil au nord-ouest, relief exagéré ×3
  const lx = -0.5, ly = 0.5, lz = 0.707;
  for (let i = 0; i < NY; i++) for (let j = 0; j < NX; j++) {
    const p = i * NX + j;
    const zx = (h[i * NX + Math.min(NX - 1, j + 1)] - h[i * NX + Math.max(0, j - 1)]) * 0.5 * ex;
    const zy = (h[Math.min(NY - 1, i + 1) * NX + j] - h[Math.max(0, i - 1) * NX + j]) * 0.5 * ex;
    omb[p] = Math.max(0, (-zx * lx - zy * ly + lz) / Math.hypot(zx, zy, 1));
    const fc = couleursFrag[F[off + p]] || [120, 120, 120];
    fr_[p] = fc[0]; fg_[p] = fc[1]; fb_[p] = fc[2];
  }
  // dessin à la résolution de l'écran : altitude, ombrage et teinte des fragments interpolés (bilinéaire) entre
  // les nœuds de 4 km — le rivage est le zéro de l'altitude interpolée, sans marches de maille (R10)
  // pendant la lecture, un pixel de carte par point CSS (fluidité sur téléphone) ; à l'arrêt, pleine définition
  const cv = $("carte"), W = cv.clientWidth, dpr = etat.lecture ? 1 : Math.min(2, devicePixelRatio || 1);
  const cw = Math.round(W * dpr), ch = Math.round(W * NY / NX * dpr);
  if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; img = null; }
  cv.style.height = (W * NY / NX) + "px";
  const g = cv.getContext("2d");
  if (!img) img = g.createImageData(cw, ch);
  const d = img.data, v = cadreVu(etat.t), Hk = v.l * NY / NX, kmpx = v.l / cw;
  const xg = v.cx - v.l / 2, yh = v.cy + Hk / 2;
  const J0 = new Int32Array(cw), A = new Float32Array(cw);
  for (let c = 0; c < cw; c++) {
    const fj = Math.min(NX - 1.0001, Math.max(0, (xg + (c + 0.5) * kmpx - X0) / PAS));
    J0[c] = fj | 0; A[c] = fj - J0[c];
  }
  // à l'arrêt, teintes, ombrage et profondeur lissés par B-spline cubique (4 × 4 nœuds) : la maille de 4 km ne se
  // voit plus (limites des fragments sans escalier, R11) ; le rivage reste le zéro de l'altitude bilinéaire (R10).
  // Pendant la lecture, bilinéaire seul (fluidité).
  const lisse = !etat.lecture, champs = [h, omb, fr_, fg_, fb_];
  let JB, WB, ligne;
  if (lisse) {
    JB = new Int32Array(4 * cw); WB = new Float32Array(4 * cw); ligne = champs.map(() => new Float32Array(NX));
    for (let c = 0; c < cw; c++) {
      const fj = Math.min(NX - 1, Math.max(0, (xg + (c + 0.5) * kmpx - X0) / PAS)), j = Math.floor(fj), w = bspline(fj - j);
      for (let k = 0; k < 4; k++) { JB[4 * c + k] = Math.min(NX - 1, Math.max(0, j - 1 + k)); WB[4 * c + k] = w[k]; }
    }
  }
  // ombrage du relief fin (2 km) : B-spline cubique à l'arrêt (la maille ne se voit pas), bilinéaire en lecture
  const avecFin = !!fin.D, nxf = fin.nx, nyf = fin.ny;
  let JF, WF, ligneF, ligneZ;
  if (avecFin) {
    ombrageFin(h, etat.t);
    JF = new Int32Array(4 * cw); WF = new Float32Array(4 * cw); ligneF = new Float32Array(nxf); ligneZ = new Float32Array(nxf);
    for (let c = 0; c < cw; c++) {
      const fj = Math.min(nxf - 1.0001, Math.max(0, (xg + (c + 0.5) * kmpx - X0) / fin.pas)), j = Math.floor(fj);
      if (lisse) { const w = bspline(fj - j); for (let k = 0; k < 4; k++) { JF[4 * c + k] = Math.min(nxf - 1, Math.max(0, j - 1 + k)); WF[4 * c + k] = w[k]; } }
      else { JF[4 * c] = j; WF[4 * c] = fj - j; }
    }
  }
  for (let r = 0; r < ch; r++) {
    const fi = Math.min(NY - 1.0001, Math.max(0, (yh - (r + 0.5) * kmpx - Y0) / PAS)), i0 = fi | 0, b = fi - i0;
    const l0 = i0 * NX, l1 = l0 + NX;
    if (avecFin) {                                     // rangée du relief fin, une fois par rangée de pixels
      const fy = Math.min(nyf - 1.0001, Math.max(0, (yh - (r + 0.5) * kmpx - Y0) / fin.pas)), iy = Math.floor(fy), O = fin.omb, Zf = fin.z;
      if (lisse) {
        const wy = bspline(fy - iy), L0 = Math.max(0, iy - 1) * nxf, L1 = iy * nxf, L2 = Math.min(nyf - 1, iy + 1) * nxf, L3 = Math.min(nyf - 1, iy + 2) * nxf;
        for (let j = 0; j < nxf; j++) {
          ligneF[j] = O[L0 + j] * wy[0] + O[L1 + j] * wy[1] + O[L2 + j] * wy[2] + O[L3 + j] * wy[3];
          ligneZ[j] = Zf[L0 + j] * wy[0] + Zf[L1 + j] * wy[1] + Zf[L2 + j] * wy[2] + Zf[L3 + j] * wy[3];
        }
      } else {
        const by = fy - iy, L1 = iy * nxf, L2 = L1 + nxf;
        for (let j = 0; j < nxf; j++) { ligneF[j] = O[L1 + j] * (1 - by) + O[L2 + j] * by; ligneZ[j] = Zf[L1 + j] * (1 - by) + Zf[L2 + j] * by; }
      }
    }
    if (lisse) {                                       // rangée lissée en y, une fois par rangée de pixels
      const fy = Math.min(NY - 1, Math.max(0, (yh - (r + 0.5) * kmpx - Y0) / PAS)), iy = Math.floor(fy), wy = bspline(fy - iy);
      const L0 = Math.max(0, iy - 1) * NX, L1 = iy * NX, L2 = Math.min(NY - 1, iy + 1) * NX, L3 = Math.min(NY - 1, iy + 2) * NX;
      for (let q = 0; q < champs.length; q++) {
        const F_ = champs[q], o = ligne[q];
        for (let j = 0; j < NX; j++) o[j] = F_[L0 + j] * wy[0] + F_[L1 + j] * wy[1] + F_[L2 + j] * wy[2] + F_[L3 + j] * wy[3];
      }
    }
    for (let c = 0; c < cw; c++) {
      const j = J0[c], a = A[c], p00 = l0 + j, p01 = p00 + 1, p10 = l1 + j, p11 = p10 + 1;
      const w00 = (1 - a) * (1 - b), w01 = a * (1 - b), w10 = (1 - a) * b, w11 = a * b;
      const z = h[p00] * w00 + h[p01] * w01 + h[p10] * w10 + h[p11] * w11;
      let zs, om, fr, fg, fb;
      if (lisse) {
        const c4 = 4 * c, j0 = JB[c4], j1 = JB[c4 + 1], j2 = JB[c4 + 2], j3 = JB[c4 + 3];
        const x0 = WB[c4], x1 = WB[c4 + 1], x2 = WB[c4 + 2], x3 = WB[c4 + 3];
        const s4 = o => o[j0] * x0 + o[j1] * x1 + o[j2] * x2 + o[j3] * x3;
        zs = s4(ligne[0]); om = s4(ligne[1]); fr = s4(ligne[2]); fg = s4(ligne[3]); fb = s4(ligne[4]);
      } else {
        zs = z; om = omb[p00] * w00 + omb[p01] * w01 + omb[p10] * w10 + omb[p11] * w11;
        fr = fr_[p00] * w00 + fr_[p01] * w01 + fr_[p10] * w10 + fr_[p11] * w11;
        fg = fg_[p00] * w00 + fg_[p01] * w01 + fg_[p10] * w10 + fg_[p11] * w11;
        fb = fb_[p00] * w00 + fb_[p01] * w01 + fb_[p10] * w10 + fb_[p11] * w11;
      }
      let zt = zs;                                     // altitude de la teinte : celle du relief fin (vallées sombres, crêtes claires)
      if (avecFin) {
        const c4 = 4 * c;
        if (lisse) {
          const j0 = JF[c4], j1 = JF[c4 + 1], j2 = JF[c4 + 2], j3 = JF[c4 + 3], w0 = WF[c4], w1 = WF[c4 + 1], w2 = WF[c4 + 2], w3 = WF[c4 + 3];
          om = ligneF[j0] * w0 + ligneF[j1] * w1 + ligneF[j2] * w2 + ligneF[j3] * w3;
          zt = ligneZ[j0] * w0 + ligneZ[j1] * w1 + ligneZ[j2] * w2 + ligneZ[j3] * w3;
        } else {
          const j0 = JF[c4], a = WF[c4];
          om = ligneF[j0] * (1 - a) + ligneF[j0 + 1] * a; zt = ligneZ[j0] * (1 - a) + ligneZ[j0 + 1] * a;
        }
      }
      let R, G, B;
      if (z < 0) {
        // mer : teinte de profondeur seule (la couleur des fragments, sous l'eau, dessinait les bandes du raccord),
        // plateaux clairs, fosses sombres, relief du fond à peine ombré
        const u = Math.min(1, Math.sqrt(Math.max(0, -zs) / 6000)), s = 0.9 + 0.2 * om;
        R = (70 - 58 * u) * s; G = (128 - 96 * u) * s; B = (158 - 98 * u) * s;
      } else {
        const u = Math.min(1, Math.max(0, zt) / 4500), s = avecFin ? 0.45 + 0.85 * om : 0.75 + 0.55 * om;
        R = (fr * (1 - 0.45 * u) + 235 * 0.45 * u) * s; G = (fg * (1 - 0.45 * u) + 232 * 0.45 * u) * s; B = (fb * (1 - 0.45 * u) + 226 * 0.45 * u) * s;
      }
      const q = (r * cw + c) * 4;
      d[q] = R; d[q + 1] = G; d[q + 2] = B; d[q + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  // fin de S7 : le relief réel (Copernicus) drapé de la mosaïque Sentinel-2 prend la place du relief calculé
  const part = partReel(etat.t);
  if (part > 0 && reel.image) {
    const [a1, b1] = versEcran(-REEL_KM / 2, REEL_KM / 2), [a2, b2] = versEcran(REEL_KM / 2, -REEL_KM / 2);
    g.globalAlpha = part; g.drawImage(reel.image, a1 * dpr, b1 * dpr, (a2 - a1) * dpr, (b2 - b1) * dpr); g.globalAlpha = 1;
  }
  placerNoms(kf);
}
// Cadre : la carte entière (800 km) jusqu'à −10 Ma, puis resserrement géométrique jusqu'au carré de S7
// (204,8 km centré sur Grenoble) à −2 Ma ; sur les 2 derniers Ma, fondu vers le relief réel (D-41).
const REEL_KM = 204.8, Z0 = -10, Z1 = -2;
function cadre(t) {
  const l0 = NX * PAS, cx0 = X0 + (NX - 1) * PAS / 2, cy0 = Y0 + (NY - 1) * PAS / 2;
  const u = Math.min(1, Math.max(0, (t - Z0) / (Z1 - Z0))), e = u * u * (3 - 2 * u);
  return { l: l0 * Math.pow(REEL_KM / l0, e), cx: cx0 * (1 - e), cy: cy0 * (1 - e) };
}
// Ce que le visiteur a fait de la carte (pincer, glisser) : zoom relatif au cadre du temps et décalage du centre (km)
const vu = { f: 1, ox: 0, oy: 0 };
function cadreVu(t) {
  const b = cadre(t), l = b.l / vu.f, h = l * NY / NX;
  const xa = X0 - PAS / 2, xb = X0 + (NX - 0.5) * PAS, ya = Y0 - PAS / 2, yb = Y0 + (NY - 0.5) * PAS;
  const cx = Math.min(xb - l / 2, Math.max(xa + l / 2, b.cx + vu.ox)), cy = Math.min(yb - h / 2, Math.max(ya + h / 2, b.cy + vu.oy));
  return { l, cx, cy };
}
function fixerCentre(cx, cy) { const b = cadre(etat.t); vu.ox = cx - b.cx; vu.oy = cy - b.cy; const v = cadreVu(etat.t); vu.ox = v.cx - b.cx; vu.oy = v.cy - b.cy; }
const partReel = t => Math.min(1, Math.max(0, (t - Z1) / (0 - Z1)));
const versEcran = (x, y) => { const W = $("carte").clientWidth, v = cadreVu(etat.t), s = W / v.l; return [(x - (v.cx - v.l / 2)) * s, ((v.cy + v.l * NY / NX / 2) - y) * s]; };
const reel = { image: null, charge: false };
async function chargerReel() {
  // relief réel et mosaïque publiés par S7 (labo/alpes) : même carré, nord en haut
  const m = await (await fetch("../alpes/donnees/meta.json")).json(), n = m.n;
  const b = await gz("../alpes/donnees/" + m.reel), h = new Float32Array(n * n), dv = new DataView(b.buffer);
  for (let i = 0; i < n * n; i++) h[i] = dv.getUint16(2 * i, true) * m.h_pas_m + m.h_zero_m;
  const img = new Image(); img.src = "../alpes/donnees/mosaique_2048.jpg"; await img.decode();
  const c = document.createElement("canvas"); c.width = c.height = n;
  const g = c.getContext("2d"); g.drawImage(img, 0, 0, n, n);
  const d = g.getImageData(0, 0, n, n), ex = 1 / m.pas_m;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const p = i * n + j;
    const zx = (h[i * n + Math.min(n - 1, j + 1)] - h[i * n + Math.max(0, j - 1)]) * 0.5 * ex;
    const zy = (h[Math.max(0, i - 1) * n + j] - h[Math.min(n - 1, i + 1) * n + j]) * 0.5 * ex;   // ligne 0 au nord
    const om = Math.max(0, (zx * 0.5 - zy * 0.5 + 0.707) / Math.hypot(zx, zy, 1)), s = 0.55 + 0.75 * om;
    for (let q = 0; q < 3; q++) d.data[4 * p + q] = Math.min(255, d.data[4 * p + q] * s);
  }
  g.putImageData(d, 0, 0);
  reel.image = c; reel.charge = true;
}
const kmLocal = (lon, lat) => { const o = meta.carte.origine_lonlat; return [(lon - o[0]) * 111.32 * Math.cos(o[1] * Math.PI / 180), (lat - o[1]) * 110.57]; };
let noms = null;
function placerNoms(kf) {
  const cadre = $("cadre");
  if (!noms) {
    noms = {};
    for (const f of meta.fragments) { const e = document.createElement("div"); e.className = "lieu frag"; e.textContent = NOM_COURT[f.nom] ?? f.nom; cadre.appendChild(e); noms[f.id] = e; }
    noms.villes = VILLES.map(([n, lo, la]) => { const e = document.createElement("div"); e.className = "lieu ville"; e.textContent = n; cadre.appendChild(e); return [e, ...kmLocal(lo, la)]; });
  }
  const W = $("carte").clientWidth, Hc = $("carte").clientHeight, dans = (a, b, m = 4) => a >= m && a <= W - m && b >= m && b <= Hc - m;
  for (const [e, x, y] of noms.villes) {           // la pastille (à gauche de l'étiquette) sur la ville, à toute échelle
    const [a, b] = versEcran(x, y); e.style.left = a + "px"; e.style.top = b + "px"; e.style.opacity = dans(a, b) ? "" : 0;
  }
  const sx = [], sy = [], nn = [], off = kf * NX * NY;
  for (let i = 0; i < NY; i++) for (let j = 0; j < NX; j++) { const f = F[off + i * NX + j]; sx[f] = (sx[f] || 0) + j; sy[f] = (sy[f] || 0) + i; nn[f] = (nn[f] || 0) + 1; }
  // étiquettes posées de la plus grande à la plus petite aire : une étiquette ne recouvre ni une ville ni une
  // étiquette déjà posée (R2, R13) ; sinon décalée verticalement, ou cachée
  const poses = [];
  // toutes les villes, même cachées hors du cadre (R2 les compte toutes)
  const villes = [...document.querySelectorAll(".lieu.ville")].map(v => v.getBoundingClientRect());
  const surVille = r => villes.some(v => r.left < v.right && v.left < r.right && r.top < v.bottom && v.top < r.bottom);
  // ni coupée par le bord du cadre, ni sous le compteur (cadran et lecture) ou l'échelle de la carte (R19)
  const rc = $("carte").getBoundingClientRect();
  const horsCadre = r => r.left < rc.left || r.top < rc.top || r.right > rc.right || r.bottom > rc.bottom;
  const obstacles = [...document.querySelectorAll(".compteur-temps, #echelle-carte")].map(o => o.getBoundingClientRect());
  // une étiquette qu'on cache s'efface en fondu, à sa place d'avant ; si, le cadre ayant bougé, cette place est
  // sur le nom d'une ville, elle disparaît d'un coup (R2 : jamais un nom de fragment sur une ville, même en fondu)
  const cacher = e => {
    if (+getComputedStyle(e).opacity > 0 && surVille(e.getBoundingClientRect())) { e.style.transition = "none"; e.style.opacity = 0; void e.offsetWidth; e.style.transition = ""; }
    else e.style.opacity = 0;
  };
  for (const f of [...meta.fragments].sort((p, q) => (nn[q.id] || 0) - (nn[p.id] || 0))) {
    const e = noms[f.id], aire = (nn[f.id] || 0) * PAS * PAS;
    if (aire < 4000 || !e.textContent || partReel(etat.t) > 0.3) { cacher(e); continue; }
    // étiquette posée sur le pixel du fragment le plus proche de son centre de gravité
    const cj = sx[f.id] / nn[f.id], ci = sy[f.id] / nn[f.id];
    let best = 1e18, bi = 0, bj = 0;
    for (let i = 0; i < NY; i += 2) for (let j = 0; j < NX; j += 2) if (F[off + i * NX + j] === f.id) { const d = (i - ci) ** 2 + (j - cj) ** 2; if (d < best) { best = d; bi = i; bj = j; } }
    const [a, b] = versEcran(X0 + bj * PAS, Y0 + bi * PAS);
    if (!dans(a, b, 20)) { cacher(e); continue; }
    // jamais sur le nom d'une ville : on décale l'étiquette verticalement si besoin
    const avant = [e.style.left, e.style.top, e.style.opacity];
    e.style.left = a + "px"; e.style.top = b + "px";
    const touche = () => { const r = e.getBoundingClientRect();
      return surVille(r) || horsCadre(r) || obstacles.some(v => r.left < v.right && v.left < r.right && r.top < v.bottom && v.top < r.bottom)
        || poses.some(v => r.left < v.right + 3 && v.left < r.right + 3 && r.top < v.bottom + 3 && v.top < r.bottom + 3); };
    for (const d of [-14, 14, -28, 28, -42, 42]) { if (!touche()) break; e.style.top = (b + d) + "px"; }
    if (touche()) { e.style.left = avant[0]; e.style.top = avant[1]; cacher(e); }
    else { e.style.opacity = 1; poses.push(e.getBoundingClientRect()); }
  }
  echelleCarte();
  const tr = $("trace");
  if (etat.coupe) {
    const [[xa, ya], [xb, yb]] = [coupe.trace[0], coupe.trace[1]], [a1, b1] = versEcran(xa, ya), [a2, b2] = versEcran(xb, yb);
    tr.innerHTML = `<line x1="${a1}" y1="${b1}" x2="${a2}" y2="${b2}" stroke="#fff" stroke-width="1.2" stroke-dasharray="4 3" opacity="0.85"/>`;
  } else tr.innerHTML = "";
}

// ------------------------------------------------------------------ coupe
const FEN = [-300, 300], ZH = 6, ZB = -150, EXAG = 2;
let centres = null;
function centresCoupe() {
  // pour chaque instant : sommet de la surface lissée sur 100 km entre l'Europe suivie (+100 km) et l'Adria
  // suivie, puis moyenne glissante sur ±2 Ma pour que la fenêtre glisse sans à-coups
  const cp = coupe, nx = cp.nx, p = cp.pas_km, su = meta.suivi[cp.nom], w = Math.round(50 / p), brut = [];
  for (let k = 0; k < T.length; k++) {
    let best = -1e9, xb = cp.x_front_km;
    for (let j = w; j < nx - w; j++) {
      const x = (j + 0.5) * p;
      if (x < su.Europe[k] + 100 || x > su.Adria[k]) continue;
      let m = 0; for (let q = -w; q <= w; q++) m += cp.topo[k * nx + j + q];
      if (m > best) { best = m; xb = x; }
    }
    // pas de chaîne (sommet lissé < 500 m) : on regarde la zone de collision, entre le Briançonnais et l'Adria
    const moy = best / (2 * w + 1);
    brut.push(moy >= 500 ? xb : 0.5 * ((su["Briançonnais"] || su.Europe)[k] + su.Adria[k]));
  }
  // moyenne glissante, mais jamais à plus de 150 km du sommet de l'instant (la chaîne reste à 150 km des bords)
  centres = brut.map((x, k) => { let s = 0, n = 0; for (let q = Math.max(0, k - 2); q <= Math.min(T.length - 1, k + 2); q++) { s += brut[q]; n++; } return Math.min(x + 150, Math.max(x - 150, s / n)); });
}
let coupeInfo = { visible: false, couleurs_couches: [], echelle: "" };
function dessinerCoupe() {
  if (!etat.coupe) return;
  const [k, w] = indices(etat.t), kf = w < 0.5 ? k : k + 1, cp = coupe, nx = cp.nx, nz = cp.nz, p = cp.pas_km;
  if (!centres) centresCoupe();
  const xc = centres[k] * (1 - w) + centres[Math.min(T.length - 1, k + 1)] * w;
  const j0 = Math.max(0, Math.floor((xc + FEN[0]) / p)), j1 = Math.min(nx, j0 + Math.round((FEN[1] - FEN[0]) / p));
  const i0 = Math.max(0, Math.floor((cp.z_haut_km - ZH) / p)), i1 = Math.min(nz, Math.ceil((cp.z_haut_km - ZB) / p));
  const cv = $("coupe"), W = cv.clientWidth, dpr = Math.min(2, devicePixelRatio || 1);
  const kmpx = W / ((j1 - j0) * p), Hc = Math.round((i1 - i0) * p * kmpx * EXAG);
  cv.width = Math.round(W * dpr); cv.height = Math.round(Hc * dpr); cv.style.height = Hc + "px";
  const g = cv.getContext("2d"), pc = document.createElement("canvas");
  pc.width = j1 - j0; pc.height = i1 - i0;
  const im = pc.getContext("2d").createImageData(pc.width, pc.height), d = im.data, off = kf * nz * nx;
  const vus = new Set();
  // la coupe s'arrête à la surface calculée (R18) : une case d'air (ou sans marqueur) qui descend sous la surface
  // prend la roche de la première case pleine au-dessous ; ce qui dépasse au-dessus est recouvert par le fond
  for (let j = j0; j < j1; j++) {
    const zs = cp.topo[kf * nx + j] / 1000;
    let dessous = null;
    for (let i = i1 - 1; i >= i0; i--) {
      const c = cp.mat[off + i * nx + j], l = c === 255 ? 0 : c % 8, q = ((i - i0) * pc.width + (j - j0)) * 4;
      const zbas = cp.z_haut_km - (i + 1) * p;
      let col;
      if (l) { col = couleursLit[l]; dessous = col; vus.add(l); }
      else col = zbas < zs && dessous ? dessous : [4, 5, 10];
      d[q] = col[0]; d[q + 1] = col[1]; d[q + 2] = col[2]; d[q + 3] = 255;
    }
  }
  pc.getContext("2d").putImageData(im, 0, 0);
  g.imageSmoothingEnabled = false;
  g.drawImage(pc, 0, 0, cv.width, cv.height);
  const surf = [];
  for (let j = j0; j < j1; j++) {
    const z = cp.topo[kf * nx + j] / 1000;
    surf.push([(j - j0 + 0.5) * p * kmpx * dpr, (cp.z_haut_km - z - i0 * p) * kmpx * EXAG * dpr]);
  }
  surf.unshift([0, surf[0][1]]); surf.push([cv.width, surf[surf.length - 1][1]]);
  g.fillStyle = "rgb(4,5,10)"; g.beginPath(); g.moveTo(0, 0);
  for (const [X, Y] of surf) g.lineTo(X, Y);
  g.lineTo(cv.width, 0); g.closePath(); g.fill();
  // surface calculée
  g.strokeStyle = "#ffffffcc"; g.lineWidth = 1 * dpr; g.beginPath();
  surf.forEach(([X, Y], n) => n ? g.lineTo(X, Y) : g.moveTo(X, Y));
  g.stroke();
  const ech = `${Math.round(FEN[1] - FEN[0])} km de large · ${Math.round(ZH - ZB)} km de haut · exagération verticale ×${EXAG} · coupe ${cp.nom}`;
  $("echelle").textContent = ech;
  coupeInfo = { visible: true, couleurs_couches: meta.lithologies.map(l => l.couleur), echelle: ech, presentes: [...vus], fenetre_km: [j0 * p, j1 * p] };
}

// ------------------------------------------------------------------ temps
function dateTexte(t) {
  if (t > -0.05) return "aujourd'hui";
  return (-t).toLocaleString("fr-FR", { maximumFractionDigits: 1, minimumFractionDigits: 1 }) + " Ma";
}
function dessiner() {
  dessinerCarte(); dessinerCoupe();
  $("date").textContent = dateTexte(etat.t);
  let r = RECIT[0][1]; for (const [t0, s] of RECIT) if (etat.t >= t0) r = s;
  if ($("recit").textContent !== r) $("recit").textContent = r;
  $("barre").value = etat.t;
}
function aller(t) { etat.t = Math.min(0, Math.max(-84, +t)); dessiner(); }
let precedent = null;
function boucle(ts) {
  if (!etat.lecture) { precedent = null; return; }
  if (precedent !== null) {
    etat.t += ALLURE * (ts - precedent) / 1000;
    if (etat.t >= 0) { etat.t = 0; pause(); }
  }
  precedent = ts;
  dessiner();
  if (etat.lecture) requestAnimationFrame(boucle);
}
function lire() {
  if (etat.t >= 0) etat.t = -84;
  etat.lecture = true; $("blire").textContent = "❚❚"; compteur.vitesse(ALLURE * 1e6, 1);
  precedent = null; requestAnimationFrame(boucle);
}
function pause() { etat.lecture = false; $("blire").textContent = "▶"; compteur.vitesse(0, 0); dessiner(); }

$("blire").onclick = () => etat.lecture ? pause() : lire();
$("barre").oninput = e => { pause(); aller(e.target.value); };
$("bcoupe").onclick = () => {
  etat.coupe = !etat.coupe;
  $("panneau").classList.toggle("vu", etat.coupe); $("bcoupe").classList.toggle("actif", etat.coupe);
  if (!etat.coupe) coupeInfo = { ...coupeInfo, visible: false };
  dessiner();
};
addEventListener("resize", () => { document.querySelectorAll(".lieu").forEach(e => e.remove()); noms = null; dessiner(); });

// ------------------------------------------------------------------ échelle et gestes sur la carte
function echelleCarte() {
  const W = $("carte").clientWidth, l = cadreVu(etat.t).l, cible = 0.22 * l, p = 10 ** Math.floor(Math.log10(cible));
  const km = [1, 2, 5, 10].map(m => m * p).filter(k => k <= cible).pop();
  const e = $("echelle-carte");
  e.querySelector(".barre").style.width = (km * W / l) + "px";
  e.querySelector(".txt").textContent = km.toLocaleString("fr-FR") + " km";
}
const doigts = new Map();
let geste = null, tape = null;
function pointKm(px, py) {
  const r = $("carte").getBoundingClientRect(), v = cadreVu(etat.t), s = v.l / r.width;
  return [v.cx + (px - r.left - r.width / 2) * s, v.cy - (py - r.top - r.height / 2) * s];
}
function placer(K, px, py) {        // centre tel que le point K (km) soit sous le pixel (px, py)
  const r = $("carte").getBoundingClientRect(), s = cadreVu(etat.t).l / r.width;
  fixerCentre(K[0] - (px - r.left - r.width / 2) * s, K[1] + (py - r.top - r.height / 2) * s);
}
function debutGeste() {
  const p = [...doigts.values()];
  if (p.length >= 2) {
    const m = [(p[0].x + p[1].x) / 2, (p[0].y + p[1].y) / 2];
    geste = { deux: true, d0: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), f0: vu.f, K: pointKm(...m) };
  } else if (p.length === 1) geste = { deux: false, K: pointKm(p[0].x, p[0].y) };
  else geste = null;
}
const carteEl = $("cadre");
carteEl.addEventListener("pointerdown", e => {
  carteEl.setPointerCapture?.(e.pointerId);
  doigts.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now() });
  debutGeste();
});
carteEl.addEventListener("pointermove", e => {
  const d = doigts.get(e.pointerId); if (!d || !geste) return;
  d.x = e.clientX; d.y = e.clientY;
  const p = [...doigts.values()];
  if (geste.deux && p.length >= 2) {
    vu.f = Math.min(16, Math.max(1, geste.f0 * Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y) / Math.max(geste.d0, 1)));
    placer(geste.K, (p[0].x + p[1].x) / 2, (p[0].y + p[1].y) / 2);
  } else if (!geste.deux) placer(geste.K, d.x, d.y);
  dessiner();
});
function finDoigt(e) {
  const d = doigts.get(e.pointerId); if (!d) return;
  doigts.delete(e.pointerId);
  // double tap : retour au cadre du temps
  const court = performance.now() - d.t0 < 300 && Math.hypot(d.x - d.x0, d.y - d.y0) < 10 && !geste?.deux;
  if (court && doigts.size === 0) {
    if (tape && performance.now() - tape.t < 350 && Math.hypot(d.x - tape.x, d.y - tape.y) < 30) { vu.f = 1; vu.ox = vu.oy = 0; tape = null; dessiner(); }
    else tape = { t: performance.now(), x: d.x, y: d.y };
  }
  debutGeste();
}
carteEl.addEventListener("pointerup", finDoigt);
carteEl.addEventListener("pointercancel", finDoigt);
carteEl.addEventListener("wheel", e => {
  e.preventDefault();
  const K = pointKm(e.clientX, e.clientY);
  vu.f = Math.min(16, Math.max(1, vu.f * Math.exp(-e.deltaY * 0.002)));
  placer(K, e.clientX, e.clientY); dessiner();
}, { passive: false });
carteEl.addEventListener("dblclick", () => { vu.f = 1; vu.ox = vu.oy = 0; dessiner(); });

function sonde(x, y) {
  const i = Math.round((y - Y0) / PAS), j = Math.round((x - X0) / PAS);
  const [h, kf] = hauteurs(etat.t);
  return { altitude_m: h[i * NX + j], fragment: F[kf * NX * NY + i * NX + j] };
}
function vue() { const v = cadreVu(etat.t); return { largeur_km: v.l, hauteur_km: v.l * NY / NX, centre_km: [v.cx, v.cy] }; }
function raccord() { return { charge: reel.charge, part: partReel(etat.t), fin: !!fin.D }; }

window.OROGENESE = { pret: false, aller, lire, pause, temps: () => etat.t, sonde, vue, raccord, compteur, coupeInfo: () => coupeInfo, dessiner };
charger().then(() => {
  aller(-84);
  window.OROGENESE.pret = true;
  chargerFin().then(dessiner).catch(e => console.error("relief fin :", e));             // après la première image
  chargerReel().then(dessiner).catch(e => console.error("relief réel de S7 :", e));
  if (!q.has("essai")) setTimeout(lire, 1200);
}).catch(e => { console.error(e); $("recit").textContent = "Les données n'ont pas pu être chargées."; });
