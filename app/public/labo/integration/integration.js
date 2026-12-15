// L'Heure de s'enivrer — intégration v1 (chantier S9).
// Un axe à arrêts (Univers → Voie lactée → Soleil → Terre → Alpes) ; entre deux arrêts, un
// seul mouvement : zoom exponentiel adouci couplé au panoramique (van Wijk et Nuij 2003),
// et à la rotation. La carte publiée dessine l'univers et la Voie lactée ; en dessous, cette
// couche WebGL prend le relais à la même échelle physique (mètres par pixel), puis chaque
// arrêt passe la main à sa scène riche (pages labo publiées), chargée à la demande.
"use strict";
const AL = 9.4607e15, UA = 1.495978707e11, PC = 3.0857e16, GAL = 9.4607e24, RT = 6371e3;
const RHO = 1.42;                                   // paramètre de van Wijk et Nuij (vitesse de zoom / panoramique)
const V0 = 0.80;                                    // vitesse de croisière (unités de chemin par seconde)
const SAUT = Math.log(1.0195);                      // aucun saut d'échelle au-delà de 2 % d'une image à l'autre
const GRE = { lat: 45.188, lon: 5.724 };            // centre de la scène des Alpes (Grenoble)
const S0 = { lat: 24, lon: -18 };                   // la Terre vue de l'espace : Afrique, Europe, Atlantique
const R_SOLEIL_KPC = 8.2;                           // la carte place le Soleil à 8,2 kpc du centre (≈ 26 700 al)
const INCL0 = 62;                                   // inclinaison du disque dans la carte
const $ = id => document.getElementById(id);
const lisse = (a, b, x) => { const q = Math.min(1, Math.max(0, (x - a) / (b - a))); return q * q * (3 - 2 * q); };
const nf = new Intl.NumberFormat("fr-FR", { maximumSignificantDigits: 3 });
const ni = new Intl.NumberFormat("fr-FR");

// ---------- vecteurs ----------
const v3 = (x, y, z) => [x, y, z];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = a => Math.hypot(a[0], a[1], a[2]);
const unit = a => mul(a, 1 / norm(a));
const rad = Math.PI / 180;
const surSphere = (lat, lon) => [Math.cos(lat * rad) * Math.cos(lon * rad), Math.cos(lat * rad) * Math.sin(lon * rad), Math.sin(lat * rad)];
const repereLocal = p => { const U = unit(p); let E = unit(cross([0, 0, 1], U)); if (!isFinite(E[0])) E = [0, 1, 0]; const N = cross(U, E); return { E, N, U }; };
// matrice 3×3 comme trois colonnes ; m·v et transposée
const mv = (M, v) => add(add(mul(M[0], v[0]), mul(M[1], v[1])), mul(M[2], v[2]));
const mtv = (M, v) => [dot(M[0], v), dot(M[1], v), dot(M[2], v)];
// rotation (base orthonormée r, u, b) → quaternion et retour, pour interpoler des orientations
function baseQuat(r, u, b) {
  const m00 = r[0], m01 = u[0], m02 = b[0], m10 = r[1], m11 = u[1], m12 = b[1], m20 = r[2], m21 = u[2], m22 = b[2], tr = m00 + m11 + m22;
  let q;
  if (tr > 0) { const s = Math.sqrt(tr + 1) * 2; q = [(m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s, 0.25 * s]; }
  else if (m00 > m11 && m00 > m22) { const s = Math.sqrt(1 + m00 - m11 - m22) * 2; q = [0.25 * s, (m01 + m10) / s, (m02 + m20) / s, (m21 - m12) / s]; }
  else if (m11 > m22) { const s = Math.sqrt(1 + m11 - m00 - m22) * 2; q = [(m01 + m10) / s, 0.25 * s, (m12 + m21) / s, (m02 - m20) / s]; }
  else { const s = Math.sqrt(1 + m22 - m00 - m11) * 2; q = [(m02 + m20) / s, (m12 + m21) / s, 0.25 * s, (m10 - m01) / s]; }
  return q;
}
function quatBase(q) {
  const [x, y, z, w] = q;
  return { r: [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)], u: [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
    b: [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)] };
}
function slerp(a, b, t) {
  let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; if (d < 0) { b = b.map(x => -x); d = -d; }
  if (d > 0.9995) { const q = a.map((x, i) => x + (b[i] - x) * t), n = Math.hypot(...q); return q.map(x => x / n); }
  const th = Math.acos(d), s = Math.sin(th);
  return a.map((x, i) => (Math.sin((1 - t) * th) * x + Math.sin(t * th) * b[i]) / s);
}

// ---------- repères célestes ----------
// équatorial J2000 → galactique (lignes) ; écliptique → équatorial (obliquité 23,4393°)
const TG = [[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]];
const EPS = 23.4392911 * rad;
const eclGal = p => { const q = [p[0], p[1] * Math.cos(EPS) - p[2] * Math.sin(EPS), p[1] * Math.sin(EPS) + p[2] * Math.cos(EPS)]; return TG.map(l => dot(l, q)); };
// planètes : éléments moyens J2000 et leurs dérivées en longitude (JPL, Standish, « Approximate positions of the planets »)
const PLANETES = [
  ["Mercure", 0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593, 149472.67411175, 2439.7e3, [0.75, 0.72, 0.68]],
  ["Vénus", 0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255, 58517.81538729, 6051.8e3, [1, 0.9, 0.7]],
  ["Terre", 1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0, 35999.37244981, 6371e3, [0.55, 0.75, 1]],
  ["Mars", 1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891, 19140.30268499, 3389.5e3, [1, 0.55, 0.35]],
  ["Jupiter", 5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909, 3034.74612775, 69911e3, [1, 0.85, 0.65]],
  ["Saturne", 9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448, 1222.49362201, 58232e3, [1, 0.9, 0.7]],
  ["Uranus", 19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503, 428.48202785, 25362e3, [0.7, 0.9, 1]],
  ["Neptune", 30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574, 218.45945325, 24622e3, [0.5, 0.65, 1]]];
function orbite(P, M) {                               // position (UA, écliptique) pour l'anomalie moyenne M (rad)
  const [, a, e, I, , w_, O] = P, om = (w_ - O) * rad;
  let E = M; for (let k = 0; k < 8; k++) E = E - (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  const x = a * (Math.cos(E) - e), y = a * Math.sqrt(1 - e * e) * Math.sin(E);
  const co = Math.cos(om), so = Math.sin(om), cO = Math.cos(O * rad), sO = Math.sin(O * rad), cI = Math.cos(I * rad), sI = Math.sin(I * rad);
  return [(co * cO - so * sO * cI) * x + (-so * cO - co * sO * cI) * y, (co * sO + so * cO * cI) * x + (-so * sO + co * cO * cI) * y, (so * sI) * x + (co * sI) * y];
}
const T_SIECLES = (Date.UTC(2026, 11, 14) - Date.UTC(2000, 0, 1, 12)) / (36525 * 864e5);
const posPlanete = P => eclGal(orbite(P, ((P[4] + P[7] * T_SIECLES) - P[5]) * rad));
const TERRE_UA = posPlanete(PLANETES[2]);                         // aujourd'hui (14/12/2026), en UA, repère galactique
const eT = unit(TERRE_UA);
// la Lune : longitude moyenne (Meeus, ordre 1) au 14/12/2026, sur l'écliptique, à 384 400 km
const LUNE_M = (() => { const j = T_SIECLES * 36525, L = (218.316 + 13.176396 * j) * rad; return mul(eclGal([Math.cos(L), Math.sin(L), 0]), 3.844e8); })();
const nEcl = unit(eclGal([0, 0, 1]));
// vue oblique du système solaire, du côté jour de la Terre : la Terre en haut de l'écran
const BETA = 55 * rad;
const Q_ECL = (() => { const eIn = unit(sub(eT, mul(nEcl, dot(eT, nEcl)))); const u = unit(add(mul(nEcl, Math.sin(BETA)), mul(eIn, Math.cos(BETA))));
  const b = unit(sub(mul(nEcl, Math.cos(BETA)), mul(eIn, Math.sin(BETA)))); return { r: cross(u, b), u, b }; })();
// orientation de la Terre choisie pour que la vue de l'arrêt Terre regarde S0, nord en haut
const L0 = repereLocal(surSphere(S0.lat, S0.lon));
const RE = (() => { // RE · (E, N, U)(S0) = (r, u, b) ; colonnes de RE = images des axes de la Terre
  const cols = [0, 1, 2].map(i => add(add(mul(Q_ECL.r, L0.E[i]), mul(Q_ECL.u, L0.N[i])), mul(Q_ECL.b, L0.U[i]))); return cols; })();
const SOLEIL_DANS_TERRE = mtv(RE, mul(eT, -1));                  // direction du Soleil dans le repère de la Terre
const CIBLE_TERRE_M = add(mul(TERRE_UA, UA), mul(Q_ECL.b, RT)); // point visé à l'arrêt Terre : la surface en S0, côté caméra
const baseGal = i => { const c = Math.cos(i * rad), s = Math.sin(i * rad); const u = [c, 0, s], b = [-s, 0, c]; return { r: cross(u, b), u, b }; };
const Q_EDGE = baseQuat(...Object.values(baseGal(89.5)));

// ---------- arrêts ----------
const ARRETS = [
  { cle: "univers", nom: "Univers", W: 55, sous: "toile cosmique, univers observable" },
  { cle: "galaxie", nom: "Voie lactée", W: 1e-4 },
  { cle: "soleil", nom: "Soleil", largeur: 12 * UA, scenes: [["soleil", "Naissance du Soleil"], ["planetes", "Planètes et Lune"]] },
  { cle: "terre", nom: "Terre", largeur: 3.2e7, scenes: [["terre", "La Terre"]] },
  { cle: "alpes", nom: "Alpes", largeur: 9.0e4, scenes: [["alpes", "Naissance des Alpes"], ["glaciers", "Glaciers"]] }];
const FRISES = { soleil: [[13.8e9, 0], [5e9, 4e9], [4.575e9, 4.565e9]], planetes: [[13.8e9, 0], [5e9, 4e9], [4.57e9, 4.45e9]], terre: [[13.8e9, 0], [4.6e9, 0]],
  alpes: [[13.8e9, 0], [4.6e9, 0], [45e6, 0]], glaciers: [[13.8e9, 0], [3e6, 0], [1.2e5, 0]], transit: [[13.8e9, 0]] };
const LEGENDES = { galaxie: "Hypothèse : la Voie lactée est figurée par sa jumelle simulée (TNG50), celle de la carte ; étoiles voisines du catalogue HYG (Hipparcos, Gliese) ; à moins de 5 000 a.-l. du Soleil, le disque est figuré par des étoiles tirées d'un modèle publié (Bland-Hawthorn et Gerhard 2016).",
  soleil: "Orbites et positions des planètes au 14 décembre 2026 (éléments JPL).", terre: "Surface : NASA Blue Marble ; Alpes : mosaïque de la scène des Alpes." };
let iw = innerWidth, ih = innerHeight;
const mCarte = () => Math.min(iw - 44, ih * 0.8) / 2;              // pixels CSS par unité de W dans la carte
const largeurDeW = W => W * GAL * iw / mCarte();
const WdeLargeur = L => L * mCarte() / (iw * GAL);
const largeurArret = k => ARRETS[k].largeur || largeurDeW(ARRETS[k].W);

// ---------- chemins (van Wijk et Nuij 2003) ----------
function vwn(w0, w1, u1) {
  if (u1 < 1e-9 * Math.max(w0, w1)) {
    const k = Math.sign(Math.log(w1 / w0)) || 1, S = Math.abs(Math.log(w1 / w0)) / RHO;
    return { S, u: () => 0, w: s => w0 * Math.exp(k * RHO * s) };
  }
  const R2 = RHO * RHO, R4 = R2 * R2;
  const b0 = (w1 * w1 - w0 * w0 + R4 * u1 * u1) / (2 * w0 * R2 * u1), b1 = (w1 * w1 - w0 * w0 - R4 * u1 * u1) / (2 * w1 * R2 * u1);
  const r0 = Math.log(-b0 + Math.sqrt(b0 * b0 + 1)), r1 = Math.log(-b1 + Math.sqrt(b1 * b1 + 1));
  const S = (r1 - r0) / RHO;
  return { S, u: s => w0 / R2 * (Math.cosh(r0) * Math.tanh(RHO * s + r0) - Math.sinh(r0)), w: s => w0 * Math.cosh(r0) / Math.cosh(RHO * s + r0) };
}
// vers les Alpes : zoom exponentiel pur, et la rotation du globe répartie sur la plongée
// (achevée aux 7/10 du zoom, les Alpes restent dans le champ tout du long)
function plonge(w0, w1, u1) { const z = vwn(w0, w1, 0); return { S: z.S, w: z.w, u: s => u1 * lisse(0, 0.7, s / z.S) }; }
let HOPS = [], SIG = [];
const ANG_ALPES = Math.acos(dot(surSphere(S0.lat, S0.lon), surSphere(GRE.lat, GRE.lon)));
const AXE_ALPES = unit(cross(surSphere(S0.lat, S0.lon), surSphere(GRE.lat, GRE.lon)));
function construireChemins() {
  const L = ARRETS.map((_, k) => largeurArret(k));
  HOPS = [vwn(L[0], L[1], 0), vwn(L[1], L[2], 0), vwn(L[2], L[3], norm(CIBLE_TERRE_M)), plonge(L[3], L[4], ANG_ALPES * RT)];
  SIG = [0]; for (const h of HOPS) SIG.push(SIG.at(-1) + h.S);
}
// la caméra pour une position σ le long de l'axe
const DEC_SOL = () => Math.log10(largeurArret(1) / largeurArret(2));
function camera(sig) {
  let h = 0; while (h < HOPS.length - 1 && sig > SIG[h + 1]) h++;
  if (sig < 0) h = 0;
  const H = HOPS[h], s = Math.min(Math.max(sig - SIG[h], h === 0 ? -50 : 0), H.S), w = h === 0 && sig < 0 ? largeurArret(0) * Math.exp(-RHO * sig) : H.w(s);
  const c = { sig, hop: h, lam: h + s / H.S, w, echelle: w / iw, focus: [0, 0, 0], fov: 35 };
  if (h <= 1) {                                    // le Soleil au centre ; le disque bascule, on glisse dedans
    const d = Math.max(0, Math.log10(largeurArret(1) / w));
    c.incl = h === 0 ? INCL0 : INCL0 + (89.5 - INCL0) * lisse(0.18, 1.8, d);
    let B = baseGal(c.incl);
    const q = lisse(DEC_SOL() - 3.4, DEC_SOL() - 1.2, d);        // vers le plan des planètes (≈ 0,3 al → 50 UA)
    if (q > 0) B = quatBase(slerp(Q_EDGE, baseQuat(Q_ECL.r, Q_ECL.u, Q_ECL.b), q));
    Object.assign(c, B);
    c.fov = h === 0 ? 2 : 2 + 43 * lisse(0.12, 2.0, d) - 10 * lisse(DEC_SOL() - 2, DEC_SOL(), d);   // au relais, presque la projection de la carte
  } else if (h === 2) {                            // du Soleil à la Terre : centrage sur l'orbite puis sur la Terre
    Object.assign(c, Q_ECL);
    c.focus = mul(unit(CIBLE_TERRE_M), H.u(s));
  } else {                                         // la Terre tourne pour amener les Alpes au centre pendant la plongée
    const a = H.u(s) / RT, p0 = surSphere(S0.lat, S0.lon);
    const p = add(add(mul(p0, Math.cos(a)), mul(cross(AXE_ALPES, p0), Math.sin(a))), mul(AXE_ALPES, dot(AXE_ALPES, p0) * (1 - Math.cos(a))));
    const loc = repereLocal(p);
    c.r = mv(RE, loc.E); c.u = mv(RE, loc.N); c.b = mv(RE, loc.U);
    c.focus = add(mul(TERRE_UA, UA), mul(c.b, RT));
    c.sol = { lat: Math.asin(Math.max(-1, Math.min(1, p[2]))) / rad, lon: Math.atan2(p[1], p[0]) / rad };
    c.ang = Math.acos(Math.max(-1, Math.min(1, dot(p, surSphere(GRE.lat, GRE.lon)))));
  }
  // au relais, le centre de vue est celui de la carte ((largeur − 44 px)/2, 0,44 × hauteur) ; il rejoint le centre de l'écran en glissant
  const kc = h <= 1 ? 1 - lisse(0.05, 0.6, Math.max(0, Math.log10(largeurArret(1) / w))) : 0;
  c.ox = -22 * kc; c.oy = (0.44 - 0.5) * ih * kc;
  c.tanx = Math.tan(c.fov * rad / 2); c.tany = c.tanx * ih / iw;
  c.D = w / (2 * c.tanx);                          // distance caméra → point visé (m)
  c.pos = add(c.focus, mul(c.b, c.D));             // position de la caméra (m, héliocentrique galactique)
  return c;
}
const sigmaDeW = W => -Math.log(largeurDeW(W) / largeurArret(0)) / RHO;   // sur la partie « carte » (zoom pur, centré sur nous)

// ---------- état ----------
let parMoi = false;                                 // vrai quand l'axe mène (transition, ou arrêt sous la carte)
let sigma = 0, but = null, vit = 0, vitesse = 1, journal = null, arretCle = "univers", pret = false, cam = null;
let aCarte = 1, sceneActive = {}, onglet = {}, demandees = new Set();
const ALPHA_A = W => lisse(1e-4 * 0.985, 6.8e-5, W);                    // part de la couche des scènes (relais de la carte)

// ---------- WebGL ----------
const cv = document.createElement("canvas"); cv.id = "integ"; document.body.appendChild(cv);
const tx = document.createElement("canvas"); tx.id = "integTxt"; document.body.appendChild(tx);
const c2 = tx.getContext("2d");
const gl = cv.getContext("webgl2", { antialias: false, premultipliedAlpha: true, alpha: true });
let DPR = Math.min(2, devicePixelRatio || 1);
function prog(vs, fs) {
  const p = gl.createProgram();
  for (const [t, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const s = gl.createShader(t); gl.shaderSource(s, "#version 300 es\nprecision highp float;\n" + src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const U = {}; return { p, U: n => U[n] ?? (U[n] = gl.getUniformLocation(p, n)) };
}
const PROJ = `uniform vec3 cam, rr, uu, bb; uniform vec2 tn, dec;
vec4 projette(vec3 q, out float z, out float dist) { vec3 v = q - cam; z = -dot(v, bb); dist = length(v);
  return vec4(dot(v, rr) / tn.x + dec.x * z, dot(v, uu) / tn.y + dec.y * z, 0.0, z); }`;
const PPTS = prog(`${PROJ}
in vec3 ap; in vec4 ac; uniform float mode, px, mlim, dfoc, unite, taille, al, mcomp; out vec3 col; out float a;
void main() {
  float z, d; gl_Position = projette(ap, z, d);
  if (mode < 0.5) { a = ac.w * al; gl_PointSize = taille * px; }
  else { float mr = ac.w + 5.0 * log(max(d * unite, 1e-9) / dfoc) / log(10.0); float f = pow(10.0, -0.4 * (mr - mlim));
    a = pow(min(f, 1.0), 1.7) * al * clamp((mcomp - ac.w) / 0.8 + 0.5, 0.0, 1.0); gl_PointSize = clamp(1.3 + 2.2 * log(1.0 + f) / log(10.0), 1.0, 9.0) * px; }
  if (z <= 0.0) a = 0.0;
  col = ac.rgb;
}`, `in vec3 col; in float a; out vec4 o;
void main() { vec2 q = gl_PointCoord * 2.0 - 1.0; float r2 = dot(q, q); if (r2 > 1.0) discard; float g = exp(-3.2 * r2); o = vec4(col * a * g, 0.0); }`);
const PLIG = prog(`${PROJ}
in vec3 ap; void main() { float z, d; gl_Position = projette(ap, z, d); }`, `uniform vec4 coul; out vec4 o; void main() { o = coul; }`);
const PGLO = prog(`out vec2 q; void main() { vec2 p = vec2(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0); q = p; gl_Position = vec4(p, 0.0, 1.0); }`,
`in vec2 q; uniform vec3 cam, rr, uu, bb, sol, g, gE, gN; uniform vec2 tn; uniform float al, alpes, aTex; uniform sampler2D terre, mos; out vec4 o;
void main() {
  vec3 dir = normalize(-bb + q.x * tn.x * rr + q.y * tn.y * uu);
  float B = dot(cam, dir), C = dot(cam, cam) - 1.0, h = B * B - C;
  if (h < 0.0) { float dmin = sqrt(max(C - B * B + 1.0, 0.0)) - 1.0; float halo = exp(-dmin / 0.018) * step(0.0, -B);
    vec3 pc = normalize(cam + dir * (-B)); float jour = smoothstep(-0.25, 0.3, dot(pc, sol));
    o = vec4(vec3(0.35, 0.6, 1.0) * halo * 0.55 * jour * al, 0.0); return; }
  float t = -B - sqrt(h); vec3 p = cam + t * dir;
  float lat = asin(clamp(p.z, -1.0, 1.0)), lon = atan(p.y, p.x);
  vec3 c = mix(vec3(0.05, 0.12, 0.3), texture(terre, vec2(lon / 6.2831853 + 0.5, 0.5 - lat / 3.1415927)).rgb, aTex);
  if (alpes > 0.0) {
    float cg = dot(p, g), ang = acos(clamp(cg, -1.0, 1.0)), k = ang / max(sin(ang), 1e-6);
    vec2 X = 6371.0 * k * vec2(dot(p, gE), dot(p, gN)) / 204.8;
    float wA = smoothstep(0.5, 0.34, length(X)) * smoothstep(0.5, 0.44, max(abs(X.x), abs(X.y))) * step(0.0, cg);
    c = mix(c, texture(mos, vec2(X.x + 0.5, 0.5 - X.y)).rgb, wA * alpes);
  }
  float mu = dot(p, -dir), l = dot(p, sol);
  float jour = 0.22 + 0.95 * smoothstep(-0.12, 0.35, l);
  vec3 atm = vec3(0.35, 0.6, 1.0) * pow(1.0 - mu, 3.0) * 0.6 * smoothstep(-0.2, 0.3, l);
  o = vec4((c * jour * (0.75 + 0.25 * mu) + atm) * al, al);
}`);

function tampon(data) { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return b; }
function nuage(pos, col) { return { n: pos.length / 3, p: tampon(pos), c: tampon(col) }; }

// la Voie lactée : la même que sur la carte — la jumelle simulée par TNG50 (galaxie 537941, 50 000 étoiles
// suivies et 12 000 grains de gaz froid), aux mêmes positions pour l'instant affiché, avec le même poids et le
// même ton (« étoiles » par kpc², bornes fixes 1 – 10^3,5). Ici en 3D, vue en perspective : chaque grain garde
// sa brillance de surface physique (sa largeur propre en kpc), même quand on passe à travers.
async function octetsGz(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + " : " + r.status);
  const brut = new Uint8Array(await r.arrayBuffer());
  if (brut[0] === 0x1f && brut[1] === 0x8b) return new Uint8Array(await new Response(new Blob([brut]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  return brut;
}
function entete(bin) { const lh = new DataView(bin.buffer, bin.byteOffset).getUint32(0, true); let o = 4 + lh; o += o % 2; return [JSON.parse(new TextDecoder().decode(bin.subarray(4, 4 + lh))), o]; }
const TNG = { etat: 0, tt: null, n: 0, buf: null };
async function chargeTNG() {
  if (TNG.etat) return; TNG.etat = 1;
  try {
    const [b1, b2] = await Promise.all(["voie-lactee", "voie-lactee-gaz"].map(n => octetsGz(`../../carte/donnees/${n}.bin.gz`)));
    const [h1, o1] = entete(b1), [h2, o2] = entete(b2), N = h1.n, E = h1.t.length;
    let o = o1; const tr = nb => { const v = b1.slice(o, o + nb); o += nb; return v; };
    TNG.s = { N, E, ts: h1.t, rpas: h1.rpas, p: new Uint16Array(tr(N * E * 6).buffer), h: tr(N * E), k: new Int8Array(tr(N * (E - 1)).buffer),
      tn: new Uint16Array(tr(N * 2).buffer), w: new Uint16Array(tr(N * 2).buffer) };
    TNG.g = { N: h2.n, ts: h2.t, rpas: h2.rpas, w: h2.w, dv: new DataView(b2.buffer, b2.byteOffset + o2) };
    TNG.etat = 2;
  } catch (e) { TNG.etat = 3; console.warn("Voie lactée TNG50 : " + e.message); }
}
const TAU = 6.28319;
function passesGazTNG(tt) {                          // comme la carte : l'échantillon de l'intervalle courant, et en fondu le voisin
  const ts = TNG.g.ts, E = ts.length; let e = ts.findIndex(v => v > tt) - 1; if (e < 0) e = tt < ts[0] ? -1 : E - 2; if (e < 0) return [];
  e = Math.min(e, E - 2);
  const fr = k => (tt - ts[k]) / (ts[k + 1] - ts[k]), f = fr(e), lis = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
  let ac = 1; const L = [];
  if (f > 0.7 && e + 1 <= E - 2) { const q = lis((f - 0.7) / 0.3); ac -= 0.5 * q; L.push({ e: e + 1, f: fr(e + 1), al: 0.5 * q }); }
  if (f < 0.3 && e > 0) { const q = lis(f / 0.3); ac -= 0.5 * (1 - q); L.push({ e: e - 1, f: fr(e - 1), al: 0.5 * (1 - q) }); }
  L.push({ e, f, al: ac }); return L;
}
// positions à l'instant tt (Ga), formules du nuanceur de la carte ; sortie : x, y, z (kpc, héliocentrique
// galactique : x vers le centre), poids (étoiles), largeur h (kpc). Repère de la carte → ici : x = Py + 8,2 ; y = −Px.
function positionsTNG(tt) {
  const S = TNG.s, N = S.N, E = S.E, ts = S.ts, rp = S.rpas;
  let i, j, f;
  if (tt >= ts[E - 1]) { i = E - 2; j = E - 1; f = 1 + (tt - ts[E - 1]) / (ts[E - 1] - ts[E - 2]); }
  else { j = Math.max(1, ts.findIndex(v => v >= tt)); i = j - 1; f = Math.max(0, (tt - ts[i]) / (ts[j] - ts[i])); }
  const em = Math.max(0, i - 1), ep = Math.min(E - 1, j + 1), fc = Math.min(f, 1), passes = passesGazTNG(tt);
  const out = new Float32Array((N + passes.length * TNG.g.N) * 5); let m = 0;
  const cart = (e, n) => { const b = (e * N + n) * 3, r = S.p[b], ph = S.p[b + 1] / 65536 * TAU; return [r * Math.cos(ph) * rp, r * Math.sin(ph) * rp, (S.p[b + 2] - 32768) * rp]; };
  const put = (P, w, hp) => { out[m++] = P[1] + R_SOLEIL_KPC; out[m++] = -P[0]; out[m++] = P[2]; out[m++] = w; out[m++] = hp; };
  const lin = (a, b, u) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
  for (let n = 0; n < N; n++) {
    const bi = (i * N + n) * 3, bj = (j * N + n) * 3, r0 = S.p[bi], r1 = S.p[bj], a = r0 < 65534.5, b = r1 < 65534.5;
    const al = a && b ? 1 : b ? fc : a ? 1 - fc : 0, age = tt - S.tn[n] / 4000;
    if (al < 0.002 || age < -0.02) continue;
    const kk = S.k[i * N + n], p0 = S.p[bi + 1] / 65536 * TAU, p1 = S.p[bj + 1] / 65536 * TAU;
    let d = p1 - p0; d -= TAU * Math.floor(d / TAU + 0.5); d += TAU * kk;
    const P0 = cart(i, n), P1 = cart(j, n); let P;
    if (a && b && kk < -127.5) {                     // hors disque : Catmull-Rom par les époques voisines
      const L = norm(sub(P1, P0));
      let Pm = S.p[(em * N + n) * 3] < 65534.5 ? cart(em, n) : sub(mul(P0, 2), P1), Pp = S.p[(ep * N + n) * 3] < 65534.5 ? cart(ep, n) : sub(mul(P1, 2), P0);
      if (norm(sub(P0, Pm)) > 3 * L + 5) Pm = sub(mul(P0, 2), P1);
      if (norm(sub(Pp, P1)) > 3 * L + 5) Pp = sub(mul(P1, 2), P0);
      const u = fc, u2 = u * u, u3 = u2 * u;
      P = [0, 1, 2].map(c => 0.5 * (2 * P0[c] + (P1[c] - Pm[c]) * u + (2 * Pm[c] - 5 * P0[c] + 4 * P1[c] - Pp[c]) * u2 + (3 * P0[c] - Pm[c] - 3 * P1[c] + Pp[c]) * u3));
    } else if (a && b) { const rr = (r0 + (r1 - r0) * fc) * rp, ph = p0 + d * f; P = [rr * Math.cos(ph), rr * Math.sin(ph), P0[2] + (P1[2] - P0[2]) * fc]; }
    else P = b ? P1 : P0;
    const h0 = S.h[i * N + n], h1 = S.h[j * N + n];
    put(P, al * S.w[n] / 1000 * (1 + 14 * Math.exp(-Math.max(age, 0) / 0.25)), Math.pow(2, (h0 + (h1 - h0) * fc) / 16 - 6));
  }
  const G = TNG.g, NG = G.N, dv = G.dv;
  for (const pa of passes) {
    const o = pa.e * 15 * NG, fg = Math.min(1, Math.max(0, pa.f)), al = pa.al * G.w[pa.e] * 1.15;
    for (let n = 0; n < NG; n++) {
      const r0 = dv.getUint16(o + 2 * n, true), r1 = dv.getUint16(o + 2 * NG + 2 * n, true); if (r0 > 65534.5 || r1 > 65534.5) continue;
      const p0 = dv.getUint16(o + 4 * NG + 2 * n, true) / 65536 * TAU, p1 = dv.getUint16(o + 6 * NG + 2 * n, true) / 65536 * TAU;
      const h0 = dv.getUint8(o + 8 * NG + n), h1 = dv.getUint8(o + 9 * NG + n), kk = dv.getInt8(o + 10 * NG + n);
      const z0 = dv.getInt16(o + 11 * NG + 2 * n, true), z1 = dv.getInt16(o + 13 * NG + 2 * n, true);
      let d = p1 - p0; d -= TAU * Math.floor(d / TAU + 0.5); d += TAU * kk;
      let P;
      if (kk < -127.5) P = mul(lin([r0 * Math.cos(p0), r0 * Math.sin(p0), z0], [r1 * Math.cos(p1), r1 * Math.sin(p1), z1], fg), G.rpas);
      else { const rr = (r0 + (r1 - r0) * fg) * G.rpas, ph = p0 + d * pa.f; P = [rr * Math.cos(ph), rr * Math.sin(ph), (z0 + (z1 - z0) * fg) * G.rpas]; }
      put(P, al, Math.pow(2, (h0 + (h1 - h0) * fg) / 16 - 6));
    }
  }
  return out.subarray(0, m);
}
const PGAL = prog(`${PROJ}
in vec3 ap; in float aw; in float ah; uniform float ppkK, smin, smax, wk, al, champ; uniform vec3 vois; out float vw;
void main() {
  float z, d; gl_Position = projette(ap, z, d);
  if (z <= 1e-5) { gl_Position = vec4(2.0, 2.0, 0.0, 1.0); gl_PointSize = 0.0; vw = 0.0; return; }
  float ppk = ppkK / z, sv = 0.5 * ah * ppk, s = clamp(sv, smin, smax);
  gl_PointSize = 6.0 * s;
  float se = max(sv, smin);                        // grain plus large que le point dessiné : sa brillance de surface, pas plus
  vw = al * aw * wk * ppk * ppk / (6.2832 * se * se);
  // TNG50 hors du voisinage ; étoiles du disque fin dedans. Un grain de TNG50 plus large que le cinquième du champ n'a
  // plus de forme à l'écran (sa résolution, ≈ 1 kpc, est dépassée) : sa lumière n'est plus dessinée en voile
  vw *= vois.z > 0.0 ? vois.z : smoothstep(vois.x, vois.y, length(ap)) * (1.0 - smoothstep(0.06, 0.2, sv / champ));
}`, `in float vw; out vec4 o;
void main() { vec2 q = gl_PointCoord * 2.0 - 1.0; float r2 = 9.0 * dot(q, q); if (r2 > 9.0) discard; o = vec4(vw * exp(-0.5 * r2), 0.0, 0.0, 1.0); }`);
// le ton de la carte (log des étoiles par kpc², bornes fixes 1 – 10^3,5, même palette), avec une épaule au-dessus
// de l'orange : le bulbe vu par la tranche reste une lumière dorée, jamais un aplat blanc saturé
const PTON = prog(`out vec2 uv; void main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); uv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`,
`in vec2 uv; uniform sampler2D acc; uniform float wk, al, ex, seuil; out vec4 o;
vec3 palette(float t) {
  vec3 c0 = vec3(0.0), c1 = vec3(0.06, 0.04, 0.26), c2 = vec3(0.40, 0.10, 0.52), c3 = vec3(0.90, 0.32, 0.30), c4 = vec3(1.0, 0.70, 0.32), c5 = vec3(1.0, 0.93, 0.70), c6 = vec3(1.0);
  if (t < 0.22) return mix(c0, c1, t / 0.22);
  if (t < 0.45) return mix(c1, c2, (t - 0.22) / 0.23);
  if (t < 0.65) return mix(c2, c3, (t - 0.45) / 0.20);
  if (t < 0.82) return mix(c3, c4, (t - 0.65) / 0.17);
  if (t < 0.93) return mix(c4, c5, (t - 0.82) / 0.11);
  return mix(c5, c6, (t - 0.93) / 0.07);
}
void main() {
  float lum = texture(acc, uv).r / wk * ex;
  float t = max(log(lum + 1e-9) / 2.302585 / 3.5, 0.0);
  if (t > 0.82) t = 0.82 + 0.13 * (1.0 - exp(-(t - 0.82) / 0.13));
  o = vec4(palette(t) * al * smoothstep(seuil - 0.05, seuil + 0.25, t), 0.0);
}`);
const FLOT = !!gl.getExtension("EXT_color_buffer_float");
let QG = 1;                                          // pleine définition au relais (comme la carte), moitié une fois dans le disque (champ doux)
const CG = { w: 0, h: 0, tex: null, fbo: null, vbo: null, n: 0 };
const PT_MAX = gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1] || 64;
function cibleGal() {
  const w = Math.max(1, Math.round(cv.width * QG)), h = Math.max(1, Math.round(cv.height * QG));
  if (CG.w === w && CG.h === h && CG.tex) return;
  if (CG.tex) { gl.deleteTexture(CG.tex); gl.deleteFramebuffer(CG.fbo); }
  CG.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, CG.tex);
  gl.texImage2D(gl.TEXTURE_2D, 0, FLOT ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, FLOT ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  CG.fbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, CG.fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, CG.tex, 0);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); CG.w = w; CG.h = h;
}
// galaxie et étoiles voisines se composent dans un même tampon en flottants, puis une seule épaule fixe (linéaire
// jusqu'à 0,9, puis douce jusqu'à 0,955) : des milliers d'étoiles alignées devant le bulbe ne font plus un aplat blanc
const PCLIP = prog(`out vec2 uv; void main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); uv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`,
`in vec2 uv; uniform sampler2D acc; out vec4 o;
void main() { vec3 a = texture(acc, uv).rgb; float L = max(max(a.r, a.g), a.b);
  o = vec4(L > 0.9 ? a * (0.9 + 0.055 * (1.0 - exp(-(L - 0.9) / 0.055))) / L : a, 0.0); }`);
const CS = { w: 0, h: 0, tex: null, fbo: null };
function cibleCS() {
  const w = cv.width, h = cv.height; if (CS.w === w && CS.h === h && CS.tex) return;
  if (CS.tex) { gl.deleteTexture(CS.tex); gl.deleteFramebuffer(CS.fbo); }
  CS.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, CS.tex);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  CS.fbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, CS.fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, CS.tex, 0);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); CS.w = w; CS.h = h;
}
function compose(c, aG, tt, aE, oE) {
  const viser = () => { if (FLOT) { gl.bindFramebuffer(gl.FRAMEBUFFER, CS.fbo); gl.viewport(0, 0, CS.w, CS.h); } else { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, cv.width, cv.height); } };
  if (FLOT) { cibleCS(); gl.bindFramebuffer(gl.FRAMEBUFFER, CS.fbo); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); }
  if (aG > 0) dessineGalaxie(c, aG, tt, viser);
  viser(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  if (aE > 0 && ETOILES) dessinePoints(ETOILES, c, [0, 0, 0], PC, 1, aE, oE);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, cv.width, cv.height);
  if (FLOT) { gl.useProgram(PCLIP.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, CS.tex); gl.uniform1i(PCLIP.U("acc"), 0); gl.drawArrays(gl.TRIANGLES, 0, 3); }
}
// ---------- le voisinage du Soleil : TNG50 passe la main à un disque plus fin, en points ----------
// TNG50 n'a pas de détail sous ≈ 1 kpc : vus de l'intérieur, ses grains font un brouillard. Dans une boule fixe autour
// du Soleil (r < 2,4 kpc, raccord jusqu'à 4 kpc), leur lumière est portée par des étoiles tirées d'un disque
// double exponentiel publié (Bland-Hawthorn et Gerhard 2016 : mince h_z = 300 pc, épais h_z = 900 pc, 12 % de la
// densité de surface ; longueur d'échelle 2,6 kpc) : même lumière totale (poids TNG50 retirés de la boule), mêmes unités.
// La partition est fixe dans l'espace : rien n'apparaît ni ne s'efface en transparence pendant le zoom. Hypothèse signalée.
const VOIS = { r0: 2.4, r1: 4.0, smin: 0.01, n: 60000, buf: null, poids: 0 };
// tirage en ln(s) (s : distance au Soleil dans le plan) : autant d'étoiles par octave de distance, chacune pesée par
// densité / probabilité de tirage — la lumière totale est celle du modèle, et chaque échelle du zoom a ses étoiles
function tireVoisinage() {
  let g = 20261215; const u = () => { g = (Math.imul(g ^ (g >>> 15), 0x2c1b3c6d) + 0x6d2b79f5) | 0; let t = Math.imul(g ^ (g >>> 13), 1 | g); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const { r0, r1, smin, n } = VOIS, out = new Float32Array(n * 5), L = Math.log(r1 / smin); let tot = 0;
  for (let m = 0; m < n * 5;) {
    const sd = smin * Math.exp(L * u()), ph = 2 * Math.PI * u(), x = sd * Math.cos(ph), y = sd * Math.sin(ph);
    const h = u() < 0.12 ? 0.9 : 0.3, z = -h * Math.log(1 - u()) * (u() < 0.5 ? -1 : 1), r = Math.hypot(x, y, z);
    if (r > r1) continue;
    const wgt = Math.exp(-(Math.hypot(R_SOLEIL_KPC - x, y) - R_SOLEIL_KPC) / 2.6) * (1 - lisse(r0, r1, r)) * sd * sd;
    out[m++] = x; out[m++] = y; out[m++] = z; out[m++] = wgt; out[m++] = 0.0004; tot += wgt;
  }
  for (let m = 3; m < n * 5; m += 5) out[m] /= tot;              // poids relatifs, somme 1
  VOIS.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, VOIS.buf); gl.bufferData(gl.ARRAY_BUFFER, out, gl.STATIC_DRAW);
}
function poidsVoisinage(pos) {                      // la lumière TNG50 retirée de la boule, rendue par les étoiles du disque fin
  let m = 0; for (let i = 0; i < pos.length; i += 5) m += pos[i + 3] * (1 - lisse(VOIS.r0, VOIS.r1, Math.hypot(pos[i], pos[i + 1], pos[i + 2])));
  VOIS.poids = m;
}
let EXPO = 1, SEUIL = 0, A_G = 1, A_E = 1;
function dessineGalaxie(c, alpha, tt, viser) {
  if (TNG.etat !== 2 || alpha <= 0.002) return;
  if (TNG.tt === null || Math.abs(TNG.tt - tt) > 2e-4) {              // positions recalculées si le temps de la carte change
    const pos = positionsTNG(tt); TNG.tt = tt; TNG.n = pos.length / 5; poidsVoisinage(pos);
    if (!CG.vbo) CG.vbo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, CG.vbo); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.STATIC_DRAW);
  }
  const d = Math.log10(largeurArret(1) / c.w);
  QG = d < 0.35 || d > 1.2 ? 1 : 0.5; cibleGal();
  if (!VOIS.buf) tireVoisinage();
  const wk = FLOT ? 0.05 : 0.002, P = PGAL;
  gl.bindFramebuffer(gl.FRAMEBUFFER, CG.fbo); gl.viewport(0, 0, CG.w, CG.h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  regleCam(P, c, [0, 0, 0], 1000 * PC);
  gl.uniform1f(P.U("ppkK"), CG.w / 2 / c.tanx); gl.uniform1f(P.U("wk"), wk); gl.uniform1f(P.U("al"), 1);
  gl.uniform1f(P.U("smin"), Math.max(0.5, 0.6 * DPR * QG)); gl.uniform1f(P.U("smax"), Math.min(PT_MAX / 6, 40 * DPR * QG * (1 + 2 * lisse(0.3, 1.8, d))));
  const L = ["ap", "aw", "ah"].map(n => gl.getAttribLocation(P.p, n));
  gl.bindBuffer(gl.ARRAY_BUFFER, CG.vbo);
  gl.enableVertexAttribArray(L[0]); gl.vertexAttribPointer(L[0], 3, gl.FLOAT, false, 20, 0);
  gl.enableVertexAttribArray(L[1]); gl.vertexAttribPointer(L[1], 1, gl.FLOAT, false, 20, 12);
  gl.enableVertexAttribArray(L[2]); gl.vertexAttribPointer(L[2], 1, gl.FLOAT, false, 20, 16);
  gl.uniform3f(P.U("vois"), VOIS.r0, VOIS.r1, 0); gl.uniform1f(P.U("champ"), CG.w);
  gl.drawArrays(gl.POINTS, 0, TNG.n);
  gl.bindBuffer(gl.ARRAY_BUFFER, VOIS.buf);
  for (const [l, k, o] of [[L[0], 3, 0], [L[1], 1, 12], [L[2], 1, 16]]) gl.vertexAttribPointer(l, k, gl.FLOAT, false, 20, o);
  gl.uniform3f(P.U("vois"), VOIS.r0, VOIS.r1, Math.max(VOIS.poids, 1e-12));
  gl.drawArrays(gl.POINTS, 0, VOIS.n);
  for (const l of L) gl.disableVertexAttribArray(l);
  viser(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  gl.useProgram(PTON.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, CG.tex);
  gl.uniform1i(PTON.U("acc"), 0); gl.uniform1f(PTON.U("wk"), wk); gl.uniform1f(PTON.U("al"), alpha); gl.uniform1f(PTON.U("ex"), EXPO); gl.uniform1f(PTON.U("seuil"), SEUIL);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}
const FR = { "Proxima Centauri": "Proxima du Centaure", "Rigil Kentaurus": "Alpha du Centaure", "Toliman": "Alpha du Centaure B", "Barnard's Star": "étoile de Barnard",
  "Betelgeuse": "Bételgeuse", "Vega": "Véga", "Polaris": "étoile Polaire", "Kapteyn's Star": "étoile de Kapteyn", "Van Maanen's Star": "étoile de Van Maanen",
  "Spica": "l'Épi", "Aldebaran": "Aldébaran", "Regulus": "Régulus", "Achernar": "Achernar", "Luyten's Star": "étoile de Luyten", "Teegarden's Star": "étoile de Teegarden" };
let ETOILES = null, NOMS = [], ORBITES = [], POINTS_PL = null, TEX_T = null, TEX_A = null, texT = 0, texA = 0;
function orbitesPlanetes() {
  ORBITES = PLANETES.map(P => { const n = 256, a = new Float32Array(n * 3 + 3);
    for (let k = 0; k <= n; k++) a.set(eclGal(orbite(P, 2 * Math.PI * k / n)), 3 * k); return { P, b: tampon(a), n: n + 1 }; });
}
async function chargeEtoiles() {
  if (ETOILES !== null) return; ETOILES = false;
  try {
    const [rb, rj] = await Promise.all([fetch("donnees/etoiles.bin"), fetch("donnees/etoiles.json")]);
    if (!rb.ok || !rj.ok) return;
    const f = new Float32Array(await rb.arrayBuffer()), meta = await rj.json(), n = f.length / 5;
    const pos = new Float32Array(n * 3), col = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) {
      pos[3 * i] = f[5 * i]; pos[3 * i + 1] = f[5 * i + 1]; pos[3 * i + 2] = f[5 * i + 2];
      const bv = Math.min(2, Math.max(-0.4, f[5 * i + 4])), tt = (bv + 0.4) / 2.4;   // couleur selon B−V
      col.set([0.62 + 0.38 * Math.min(1, tt * 1.6), 0.72 + 0.2 * (1 - Math.abs(tt - 0.35)), 1.0 - 0.6 * tt, f[5 * i + 3]], 4 * i);
    }
    ETOILES = nuage(pos, col); NOMS = meta.noms.map(([i, nom, dal]) => ({ nom, dal, M: f[5 * i + 3], p: [f[5 * i], f[5 * i + 1], f[5 * i + 2]] }));
  } catch (e) { ETOILES = false; }
}
function texture(url, mip) {
  return new Promise(res => { const im = new Image(); im.onload = () => {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, mip ? gl.CLAMP_TO_EDGE : gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    if (mip) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
    else gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    res(t); }; im.onerror = () => res(null); im.src = url; });
}
function approche(k) {                         // on approche de l'arrêt k : ce qu'il faut pour le chemin, rien de plus
  if (k >= 1) chargeTNG();
  if (k >= 2) chargeEtoiles();
  if (k >= 3 && !TEX_T) { TEX_T = 1; texture("../terre/donnees/surface-juin.jpg", false).then(t => { TEX_T = t; texT = performance.now(); }); }
  if (k >= 4 && !TEX_A) { TEX_A = 1; texture("../alpes/donnees/mosaique_2048.jpg", true).then(t => { TEX_A = t; texA = performance.now(); }); }
}

function taille() {
  iw = innerWidth; ih = innerHeight; DPR = Math.min(2, devicePixelRatio || 1);
  for (const c of [cv, tx]) { c.width = Math.round(iw * DPR); c.height = Math.round(ih * DPR); }
  const lam = cam ? cam.lam : 0; construireChemins();
  if (cam && Number.isFinite(lam)) { const h = Math.max(0, Math.min(HOPS.length - 1, Math.floor(lam))); sigma = SIG[h] + (lam - h) * HOPS[h].S; if (but !== null) but.s = SIG[but.k]; }
  frises(true);
}

function attribut(buf, loc, n) { gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, 0, 0); }
function regleCam(P, c, origine, unite) {     // caméra exprimée dans le repère d'une couche (origine en m, unité en m)
  gl.useProgram(P.p);
  const q = mul(sub(c.pos, origine), 1 / unite);
  gl.uniform3fv(P.U("cam"), q); gl.uniform3fv(P.U("rr"), c.r); gl.uniform3fv(P.U("uu"), c.u); gl.uniform3fv(P.U("bb"), c.b);
  gl.uniform2f(P.U("tn"), c.tanx, c.tany); gl.uniform2f(P.U("dec"), 2 * c.ox / iw, -2 * c.oy / ih);
}
function dessinePoints(N, c, origine, unite, mode, al, o = {}) {
  if (!N || al <= 0.002) return;
  regleCam(PPTS, c, origine, unite);
  gl.uniform1f(PPTS.U("mode"), mode); gl.uniform1f(PPTS.U("px"), DPR); gl.uniform1f(PPTS.U("al"), al);
  gl.uniform1f(PPTS.U("taille"), o.taille || 1.6); gl.uniform1f(PPTS.U("mlim"), o.mlim ?? 5.5);
  gl.uniform1f(PPTS.U("dfoc"), o.dfoc || 1); gl.uniform1f(PPTS.U("unite"), o.unitePc || 1); gl.uniform1f(PPTS.U("mcomp"), o.mcomp ?? 99);
  const ap = gl.getAttribLocation(PPTS.p, "ap"), ac = gl.getAttribLocation(PPTS.p, "ac");
  attribut(N.p, ap, 3); attribut(N.c, ac, 4);
  gl.drawArrays(gl.POINTS, 0, N.n);
  gl.disableVertexAttribArray(ap); gl.disableVertexAttribArray(ac);
}
function projette(c, p) {                       // point (m, héliocentrique galactique) → pixels CSS
  const v = sub(p, c.pos), z = -dot(v, c.b); if (z <= 0) return null;
  return [iw / 2 + c.ox + dot(v, c.r) / (z * c.tanx) * iw / 2, ih / 2 + c.oy - dot(v, c.u) / (z * c.tany) * ih / 2, z];
}

function rendu(c, alpha) {
  const W = cv.width, H = cv.height; gl.viewport(0, 0, W, H);
  gl.clearColor(0.016, 0.02, 0.04, 1); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  c2.setTransform(DPR, 0, 0, DPR, 0, 0); c2.clearRect(0, 0, iw, ih);
  c2.font = "12px Jost, system-ui, sans-serif"; c2.textAlign = "left"; c2.shadowColor = "#000"; c2.shadowBlur = 6;
  const etq = (p, txt, a, coul = "#d9dbe6") => { const s = projette(c, p); if (!s || a < 0.03 || s[0] < -50 || s[0] > iw + 50 || s[1] < -20 || s[1] > ih + 20) return;
    c2.globalAlpha = a; c2.fillStyle = coul; c2.beginPath(); c2.arc(s[0], s[1], 1.6, 0, 7); c2.fill(); c2.fillText(txt, s[0] + 6, s[1] - 5); };
  const d = Math.log10(largeurArret(1) / c.w);
  const pcm = c.D / PC;
  // la Voie lactée de la carte (TNG50) : s'efface quand les étoiles voisines prennent le relais
  // ni la Voie lactée ni les étoiles ne s'effacent en transparence : sous 3 000 a.-l. de large, l'œil s'adapte (même loi
  // que l'éclat des étoiles HYG, relatif à la distance du point visé) : le fond lointain s'éteint par l'exposition
  const ln = Math.log(c.w / (3000 * AL)); EXPO = Math.exp(ln - Math.sqrt(ln * ln + 0.09));   // ≈ (largeur / 3 000 a.-l.)², raccord doux
  // seuil de l'œil : quand le regard entre dans le disque, la lumière diffuse sous ≈ 10^2 étoiles par kpc² (le voile
  // de TNG50, épaissi par sa résolution) n'est plus perçue à côté des étoiles proches ; la bande, plus dense, reste
  SEUIL = 0.6 * lisse(Math.log(14000), Math.log(6000), Math.log(c.w / AL));
  const aG = EXPO > 3e-4 ? 1 : 0; A_G = aG;
  const aE = ETOILES ? 1 : 0; A_E = aE;
  if (aG > 0 || aE > 0) compose(c, aG, window.HDS ? HDS.t : 13.8, aE, { mlim: 4.6, dfoc: Math.max(pcm, 1e-9), unitePc: 1, mcomp: 7.5 - 5 * Math.log10(Math.max(2.5 * pcm, 10) / 10) });
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  if (aG > 0.05) etq([R_SOLEIL_KPC * 1000 * PC, 0, 0], "centre de la Voie lactée", aG * (1 - lisse(0.8, 1.6, d)) * 0.9);
  // étoiles voisines (HYG), éclat relatif à la distance du point visé : la carte du voisinage
  if (ETOILES) {
    const aN = aE * (1 - lisse(DEC_SOL() - 3.2, DEC_SOL() - 2.4, d));
    if (aN > 0.03) {
      const cand = [];
      for (const s of NOMS) { const dist = norm(sub(mul(s.p, PC), c.pos)) / PC;
        if (dist < 14 * pcm && dist > 0.02 * pcm) cand.push([s.M + 5 * Math.log10(dist / pcm), s, dist]); }
      cand.sort((a, b) => a[0] - b[0]);
      const pS = projette(c, [0, 0, 0]); let n = 0;
      for (const [, s, dist] of cand) { const q = projette(c, mul(s.p, PC)); if (!q || (pS && Math.hypot(q[0] - pS[0], q[1] - pS[1]) < 34)) continue;
        etq(mul(s.p, PC), (FR[s.nom] || s.nom) + " · " + nf.format(s.dal) + " a.-l.", aN * (1 - lisse(6, 14, dist / pcm))); if (++n >= 9) break; }
    }
  }
  // le Soleil
  const vS = sub([0, 0, 0], c.pos), dS = norm(vS) / PC;
  const fS = Math.pow(10, -0.4 * (4.83 + 5 * Math.log10(Math.max(dS, 1e-12) / Math.max(pcm, 1e-12)) - 5.2));
  const sS = projette(c, [0, 0, 0]);
  if (sS && d > 1.0) {
    const rPhys = 6.957e8 / c.echelle, r = Math.max(rPhys, Math.min(40, 2 + 6 * Math.log10(1 + fS)));
    const g = c2.createRadialGradient(sS[0], sS[1], 0, sS[0], sS[1], r * 2.2);
    const aS = lisse(1.0, 2.2, d);
    g.addColorStop(0, `rgba(255,250,235,${aS})`); g.addColorStop(Math.min(0.9, Math.max(0.05, rPhys / (r * 2.2))), `rgba(255,236,190,${0.85 * aS})`);
    g.addColorStop(1, "rgba(255,200,120,0)"); c2.globalAlpha = 1; c2.shadowBlur = 0; c2.fillStyle = g; c2.beginPath(); c2.arc(sS[0], sS[1], r * 2.2, 0, 7); c2.fill(); c2.shadowBlur = 6;
    etq([0, 0, 0], c.hop >= 2 ? "Soleil" : "Soleil · nous", aS * (1 - lisse(DEC_SOL() + 1.5, DEC_SOL() + 2.5, d)) * (c.hop === 3 ? 0 : 1), "#ffe2b0");
  }
  // planètes : orbites et positions du jour
  const aP = lisse(DEC_SOL() - 3.0, DEC_SOL() - 1.2, d);
  if (aP > 0) {
    if (!ORBITES.length) orbitesPlanetes();
    regleCam(PLIG, c, [0, 0, 0], UA); const ap = gl.getAttribLocation(PLIG.p, "ap");
    for (const o of ORBITES) {
      const a = o.P[1] * UA, vis = aP * lisse(0.004, 0.02, a / c.w) * (1 - lisse(3, 12, a / c.w)) * (o.P[0] === "Terre" ? 1 - lisse(DEC_SOL() + 0.8, DEC_SOL() + 2.2, d) : 1);
      if (vis < 0.01) continue;
      gl.uniform4f(PLIG.U("coul"), 0.55 * vis * 0.55, 0.62 * vis * 0.55, 0.85 * vis * 0.55, 0);
      attribut(o.b, ap, 3); gl.drawArrays(gl.LINE_STRIP, 0, o.n);
    }
    gl.disableVertexAttribArray(ap);
    for (const P of PLANETES) {
      const p = mul(posPlanete(P), UA), s = projette(c, p); if (!s) continue;
      const rpx = P[8] / c.echelle * (c.D / s[2]);
      if (P[0] === "Terre" && rpx > 3) continue;              // le globe prend le relais
      const vis = aP * lisse(0.004, 0.02, P[1] * UA / c.w) * (1 - lisse(3, 12, P[1] * UA / c.w));
      if (vis < 0.02 && P[0] !== "Terre") continue;
      c2.globalAlpha = Math.max(vis, P[0] === "Terre" ? aP : 0); c2.shadowBlur = 0;
      c2.fillStyle = `rgb(${P[9].map(x => Math.round(x * 255)).join(",")})`; c2.beginPath(); c2.arc(s[0], s[1], Math.max(1.8, rpx), 0, 7); c2.fill(); c2.shadowBlur = 6;
      const rOrb = P[1] * UA / c.echelle * (c.D / s[2]);
      etq(p, P[0], Math.max(vis, P[0] === "Terre" ? aP : 0) * 0.95 * (P[0] === "Terre" ? 1 : lisse(16, 30, rOrb)));
    }
  }
  // la Lune
  if (c.hop >= 2) {
    const pT = mul(TERRE_UA, UA), pL = add(pT, LUNE_M), aL = lisse(9e9, 3e9, c.w) * (1 - lisse(3e6, 1e6, c.w)), sL = projette(c, pL);
    if (sL && aL > 0.02) {
      const sT = projette(c, pT);
      if (sT) { c2.globalAlpha = aL * 0.35; c2.strokeStyle = "#8fa0c8"; c2.lineWidth = 1; c2.shadowBlur = 0; c2.beginPath();
        for (let k = 0; k <= 96; k++) { const a = 2 * Math.PI * k / 96, e1 = unit(LUNE_M), e2 = unit(cross(nEcl, e1));
          const q = projette(c, add(pT, add(mul(e1, 3.844e8 * Math.cos(a)), mul(e2, 3.844e8 * Math.sin(a))))); if (q) k ? c2.lineTo(q[0], q[1]) : c2.moveTo(q[0], q[1]); }
        c2.stroke(); c2.shadowBlur = 6; }
      c2.globalAlpha = aL; c2.fillStyle = "#d8d6cf"; c2.beginPath(); c2.arc(sL[0], sL[1], Math.max(1.8, 1.737e6 / c.echelle * (c.D / sL[2])), 0, 7); c2.fill();
      etq(pL, "Lune", aL * 0.9);
    }
  }
  // le globe
  if (c.hop >= 2) {
    const sT = projette(c, mul(TERRE_UA, UA)), rpx = sT ? RT / c.echelle * (c.D / sT[2]) : 0;
    const aT = lisse(1.5, 4, rpx);
    if (aT > 0) {
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      const P = PGLO; gl.useProgram(P.p);
      const camT = mtv(RE, mul(sub(c.pos, mul(TERRE_UA, UA)), 1 / RT));
      gl.uniform3fv(P.U("cam"), camT); gl.uniform3fv(P.U("rr"), mtv(RE, c.r)); gl.uniform3fv(P.U("uu"), mtv(RE, c.u)); gl.uniform3fv(P.U("bb"), mtv(RE, c.b));
      gl.uniform2f(P.U("tn"), c.tanx, c.tany); gl.uniform1f(P.U("al"), aT); gl.uniform3fv(P.U("sol"), SOLEIL_DANS_TERRE);
      const g = surSphere(GRE.lat, GRE.lon), lg = repereLocal(g);
      gl.uniform3fv(P.U("g"), g); gl.uniform3fv(P.U("gE"), lg.E); gl.uniform3fv(P.U("gN"), lg.N);
      const now = performance.now();
      gl.uniform1f(P.U("aTex"), TEX_T && TEX_T !== 1 ? Math.min(1, (now - texT) / 600) : 0);
      gl.uniform1f(P.U("alpes"), TEX_A && TEX_A !== 1 ? Math.min(1, (now - texA) / 600) * lisse(7e5, 2.5e5, c.w) : 0);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, TEX_T && TEX_T !== 1 ? TEX_T : null); gl.uniform1i(P.U("terre"), 0);
      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, TEX_A && TEX_A !== 1 ? TEX_A : null); gl.uniform1i(P.U("mos"), 1);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.activeTexture(gl.TEXTURE0);
      if (c.hop === 3) etq(add(mul(TERRE_UA, UA), mul(mv(RE, surSphere(GRE.lat, GRE.lon)), RT)), "Grenoble", lisse(2e6, 6e5, c.w) * 0.9, "#ffe2b0");
    }
  }
  gl.disable(gl.BLEND);
  c2.globalAlpha = 1;
  cv.style.opacity = tx.style.opacity = alpha;
}

// ---------- barre d'échelle (unités rondes) ----------
function rond(v) { const p = 10 ** Math.floor(Math.log10(v) + 1e-12), k = v / p; return (k >= 5 ? 5 : k >= 2 ? 2 : 1) * p; }
function grand(x) { if (x >= 1e9) return nf.format(x / 1e9) + " milliard" + (x >= 2e9 ? "s" : ""); if (x >= 1e6) return nf.format(x / 1e6) + " million" + (x >= 2e6 ? "s" : ""); return ni.format(x); }
function barre(echelle) {
  const cible = echelle * 90; let v, u;
  if (cible >= 0.1 * AL) { const r = rond(cible / AL); v = r * AL; u = grand(r) + " a.-l."; }
  else if (cible >= 0.5 * UA) { const r = rond(cible / UA); v = r * UA; u = grand(r) + " UA"; }
  else if (cible >= 1e3) { const r = rond(cible / 1e3); v = r * 1e3; u = grand(r) + " km"; }
  else { const r = rond(cible); v = r; u = grand(r) + " m"; }
  const b = $("barreInt"); b.dataset.m = v; b.firstChild.textContent = u; b.lastChild.style.width = (v / echelle).toFixed(2) + "px";
}

// ---------- frises (mère linéaire et gigognes) ----------
let friseCle = "", friseT = null;
function court(a) { if (a <= 0) return "auj."; if (a >= 1e9) return "−" + nf.format(a / 1e9) + " Ga"; if (a >= 1e6) return "−" + nf.format(a / 1e6) + " Ma"; if (a >= 1e3) return "−" + nf.format(a / 1e3) + " ka"; return "−" + ni.format(a) + " ans"; }
function tics(a, b) { const s = rond((a - b) / 4), o = []; for (let x = Math.ceil(b / s) * s; x <= a + 1e-6; x += s) o.push(x); return o; }
function frises(force) {
  const cle = sceneVisee();
  const F = FRISES[cle] || FRISES.transit, svg = $("frisesInt"), Wd = svg.clientWidth || iw, P = 48, w = Wd - 2 * P, n = F.length, Hf = n > 1 ? Math.min(34, 72 / (n - 1)) : 0;
  const k = cle + "|" + Wd + "|" + (friseT === null ? "" : Math.round(friseT));
  if (!force && k === friseCle) return; friseCle = k;
  svg.setAttribute("viewBox", `0 0 ${Wd} 96`);
  const X = (fr, a) => P + (fr[0] - a) / (fr[0] - fr[1]) * w, Y = i => 84 - i * Hf;
  let s = "";
  F.forEach((fr, i) => {
    const y = Y(i);
    s += `<g class="frise" data-debut="${fr[0]}" data-fin="${fr[1]}" data-x0="${P}" data-x1="${P + w}">`;
    if (i < n - 1) {
      const up = F[i + 1]; let x0 = X(fr, up[0]), x1 = X(fr, up[1]); if (x1 - x0 < 3) { const m = (x0 + x1) / 2; x0 = m - 1.5; x1 = m + 1.5; }
      const yu = Y(i + 1);
      s += `<polygon points="${x0},${y - 4} ${x1},${y - 4} ${P + w},${yu + 4} ${P},${yu + 4}" fill="rgba(255,122,61,.10)"/>`;
      s += `<rect class="zone" x="${x0}" y="${y - 4}" width="${x1 - x0}" height="8" fill="none" stroke="#ff7a3d"/>`;
      s += `<text class="f" x="${P + w / 2}" y="${(y + yu) / 2 + 4}" text-anchor="middle">× ${grand(Number(((fr[0] - fr[1]) / (up[0] - up[1])).toPrecision(3)))}</text>`;
    }
    s += `<line x1="${P}" x2="${P + w}" y1="${y}" y2="${y}" stroke="#e8e6df" stroke-width="1.5"/>`;
    for (const a of tics(fr[0], fr[1])) { const x = X(fr, a); s += `<line class="tic" data-age="${a}" x1="${x}" x2="${x}" y1="${y - 3}" y2="${y + 3}" stroke="#9aa0b4"/>`; }
    s += `<text x="${P - 5}" y="${y + 3.5}" text-anchor="end">${fr[0] >= 13.7e9 ? "Big Bang" : court(fr[0])}</text><text x="${P + w + 5}" y="${y + 3.5}">${court(fr[1])}</text>`;
    if (friseT !== null && friseT <= fr[0] && friseT >= fr[1]) { const x = X(fr, friseT); s += `<line x1="${x}" x2="${x}" y1="${y - 7}" y2="${y + 7}" stroke="#ff7a3d" stroke-width="3"/>`; }
    s += "</g>";
  });
  svg.innerHTML = s;
}
// l'âge que montre la scène (lu sur la page de la scène : « il y a 4,57 milliards d'années », « 106 525 ans »…)
function ageScene(f) {
  try {
    const d = f.contentDocument, w = f.contentWindow;
    if (w.ALPES && w.ALPES.temps) return -w.ALPES.temps() * 1e6;
    for (const id of ["age", "quand", "date"]) {
      const e = d.getElementById(id); if (!e) continue;
      const t = e.textContent.replace(/[  ]/g, " ");
      if (/aujourd/i.test(t) && !/il y a/i.test(t)) return 0;
      const m = t.match(/(\d[\d ]*(?:,\d+)?)\s*(milliards?|millions?|ans?)/i); if (!m) continue;
      const x = parseFloat(m[1].replace(/ /g, "").replace(",", "."));
      return x * (/milliard/i.test(m[2]) ? 1e9 : /million/i.test(m[2]) ? 1e6 : 1);
    }
  } catch (e) { /* scène pas encore prête */ }
  return null;
}

// ---------- scènes riches (pages labo), chargées à la demande ----------
const sceneVisee = () => { const k = cibleOuArret(); const A = ARRETS[k]; return A && A.scenes ? (onglet[A.cle] || A.scenes[0][0]) : "transit"; };
function cibleOuArret() { return but !== null ? but.k : Math.round(cam ? cam.lam : 0); }
function ouvreScene(cle) {
  demandees.add(cle);
  let f = sceneActive[cle];
  if (!f) {
    f = document.createElement("iframe"); f.title = cle; f.setAttribute("loading", "eager"); f.dataset.cle = cle;
    f.src = `../${cle}/`; $("scenes").appendChild(f); sceneActive[cle] = f;
    f.addEventListener("load", () => {
      try { const st = f.contentDocument.createElement("style"); st.textContent = ".compteur-temps{display:none!important}"; f.contentDocument.head.appendChild(st);
        const w = f.contentWindow; w.addEventListener("error", e => console.error("scène " + cle + " : " + e.message)); sortiePincee(f, cle); } catch (e) { /* même origine attendue */ }
      f.dataset.charge = performance.now();
    });
  }
  return f;
}
function fermeScenes(garde) {
  for (const [k, f] of Object.entries(sceneActive)) if (k !== garde) { f.classList.remove("visible"); setTimeout(() => { if (!f.classList.contains("visible")) { f.remove(); if (sceneActive[k] === f) delete sceneActive[k]; } }, 950); }
}
function onglets() {
  const A = ARRETS[cibleOuArret()], el = $("onglets");
  if (!A || !A.scenes || A.scenes.length < 2 || but !== null) { el.innerHTML = ""; return; }
  const cur = onglet[A.cle] || A.scenes[0][0];
  const html = A.scenes.map(([k, n]) => `<button data-scene="${k}" aria-pressed="${k === cur}">${n}</button>`).join("");
  if (el.innerHTML !== html) el.innerHTML = html;
}
document.addEventListener("click", e => {
  const b = e.target.closest("#onglets button[data-scene]"); if (!b) return;
  const A = ARRETS[cibleOuArret()]; onglet[A.cle] = b.dataset.scene; fermeScenes(b.dataset.scene); ouvreScene(b.dataset.scene); onglets(); frises(true);
});

// ---------- sortir d'une scène en pinçant (Marc, 15/12) ----------
// La scène garde ses gestes. Quand son propre zoom arrière est à sa borne, les doigts qui continuent de se rapprocher
// (encore ×0,6 de leur écart) ou la molette qui continue (≈ 500 crans) ramènent à l'arrêt du dessus, par la
// transition scriptée inverse. Scène dont on ne lit pas le zoom : un pincement franc (écart × 0,4) suffit.
const BORNES = {
  alpes: w => w.ALPES && w.ALPES.camera ? w.ALPES.camera().distance >= 330 * 0.995 : null,
  glaciers: w => { try { return w.eval("cam.dist") >= 190 * 0.995; } catch (e) { return null; } },
  terre: w => { try { return w.eval("ZOOM") <= 1.0001; } catch (e) { return null; } }
};
function auBordScene(cle, w) { const f = BORNES[cle]; if (!f) return null; try { return f(w); } catch (e) { return null; } }
function sortDeScene(cle) {
  const f = sceneActive[cle]; if (!f || !f.classList.contains("visible") || but !== null) return false;
  const k = ARRETS.findIndex(a => a.cle === arretCle); if (k < 1) return false;
  aller(ARRETS[k - 1].cle); return true;
}
function sortiePincee(f, cle) {
  const w = f.contentWindow, doigts = new Map(), g = { d0: 0, dBord: 0, fini: false, roue: 0, tRoue: 0 };
  const ecart = () => { const [a, b] = [...doigts.values()]; return Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1])); };
  w.addEventListener("pointerdown", e => { doigts.set(e.pointerId, [e.clientX, e.clientY]);
    if (doigts.size === 2) { g.d0 = ecart(); g.dBord = 0; g.fini = false; } }, true);
  w.addEventListener("pointermove", e => {
    if (!doigts.has(e.pointerId)) return; doigts.set(e.pointerId, [e.clientX, e.clientY]);
    if (doigts.size !== 2 || g.fini) return;
    const d = ecart(), bord = auBordScene(cle, w);
    if (bord === null) { if (d < 0.4 * g.d0) g.fini = sortDeScene(cle); return; }
    if (!bord) { g.dBord = 0; return; }
    if (!g.dBord || d > g.dBord) g.dBord = d;                       // la borne est atteinte : on mesure à partir d'ici
    if (d < 0.6 * g.dBord) g.fini = sortDeScene(cle);
  }, true);
  const leve = e => { doigts.delete(e.pointerId); if (doigts.size < 2) g.dBord = 0; };
  w.addEventListener("pointerup", leve, true); w.addEventListener("pointercancel", leve, true);
  w.addEventListener("wheel", e => {
    const now = performance.now(); if (now - g.tRoue > 500 || e.deltaY <= 0) g.roue = 0; g.tRoue = now;
    if (e.deltaY <= 0) return;
    const bord = auBordScene(cle, w); if (bord === false) { g.roue = 0; return; }
    g.roue += e.deltaY; if (g.roue > (bord === null ? 1500 : 500)) { g.roue = 0; sortDeScene(cle); }
  }, { capture: true, passive: true });
}

// ---------- l'axe ----------
function chaine() {
  const el = $("chaine"), k = cam ? cam.lam : 0, cible = but !== null ? but.k : -1;
  const auDessusTerre = k >= 2.5 || cible === 4 || arretCle === "terre" || arretCle === "alpes";
  const vis = ARRETS.filter((_, i) => i < 4 || auDessusTerre);
  const sig = vis.map(a => a.cle).join() + "|" + arretCle + "|" + cible;
  if (el.dataset.sig === sig) return; el.dataset.sig = sig;
  el.innerHTML = vis.map((a, i) => {
    const L = largeurArret(ARRETS.indexOf(a)), r = i ? largeurArret(ARRETS.indexOf(vis[i - 1])) / L : 0;
    const taille = L >= 0.1 * AL ? grand(Number((L / AL).toPrecision(2))) + " a.-l." : L >= 0.5 * UA ? nf.format(L / UA) + " UA" : grand(Number((L / 1e3).toPrecision(2))) + " km";
    const s = 20 - i * 3.2;
    return (i ? '<div class="lien"></div>' : "") + `<button data-arret="${a.cle}" class="${a.cle === arretCle && but === null ? "actif" : ""}${ARRETS.indexOf(a) === cible ? " cible" : ""}" aria-label="${a.nom}">
      <svg viewBox="-13 -13 26 26"><rect class="cadre" x="${-s / 2}" y="${-s / 2}" width="${s}" height="${s}" rx="2"/>${i < 4 ? `<rect class="sous" x="-1.6" y="-1.6" width="3.2" height="3.2"/>` : ""}</svg>
      <span class="etq">${a.nom}<small>${taille} de large${i ? ` · <em>× ${grand(Number(r.toPrecision(2)))}</em>` : ""}</small></span></button>`;
  }).join("");
}
$("chaine") || document.body.insertAdjacentHTML("beforeend", `<nav id="chaine" aria-label="Échelles : de l'univers aux Alpes"></nav>
<div id="barreInt"><span></span><div></div></div><div id="scenes"></div><p id="legendeInt"></p>
<div id="bande"><div class="onglets" id="onglets"></div><svg id="frisesInt" aria-label="Frises de temps emboîtées, linéaires"></svg></div>`);
$("chaine").addEventListener("click", e => { const b = e.target.closest("button[data-arret]"); if (b) aller(b.dataset.arret); });

function aller(cle) {
  const k = ARRETS.findIndex(a => a.cle === cle); if (k < 0) return;
  if (k === 4 && !(cam.lam >= 2.5 || arretCle === "terre")) return;      // Alpes n'existe qu'au-dessus de Terre
  if (window.HDS && HDS.etat && HDS.etat.scen) HDS.demarrerLibre();
  if (cam.lam <= 1.001 && !parMoi) sigma = sigmaDeW(HDS.W);
  clearTimeout(geste.minuteur); geste.k = null; geste.kRef = null;
  but = { k, s: SIG[k] }; arretCle = null; parMoi = true;
  for (let i = Math.min(k, Math.round(cam.lam)); i <= k; i++) approche(i);
  for (let i = k; i <= Math.round(cam.lam); i++) approche(i);
  approche(k);
  // les Alpes se quittent comme on y est arrivé : la caméra de la scène se redresse à la verticale d'abord
  const fa = sceneActive.alpes, A = fa && fa.classList.contains("visible") ? alpesW(fa) : null;
  if (A && (basc.etat === "bascule" || basc.etat === "finie")) { basc.defaut = A.camera(); basc.s = 1; basc.etat = "retour"; fermeScenes("alpes"); }
  else fermeScenes(null);
  chaine(); onglets(); frises(true);
}

// ---------- Alpes : la vue verticale de la descente bascule, sans fondu de formes, vers la vue oblique de la scène ----------
// À l'arrivée, la scène (relief réel, aujourd'hui) est posée sous la même caméra que la descente : à la verticale,
// nord en haut, même largeur au sol, Grenoble au même point de l'écran ; elle apparaît alors (même image), puis
// sa caméra s'incline jusqu'à sa vue d'avion (37°, depuis l'ouest-sud-ouest). Pas d'image au-delà de 1,8° de rotation.
const basc = { etat: "aucune", s: 0, cam: null, nadir: null, defaut: null, t0: 0 };
const LIEUX_A = { "Belledonne": [45.172, 5.993], "Chartreuse": [45.390, 5.790], "Vercors": [45.000, 5.520], "Grésivaudan": [45.355, 5.960],
  "Grenoble": [45.188, 5.724], "Mont-Blanc": [45.833, 6.865], "Écrins": [44.922, 6.360], "Chambéry": [45.566, 5.920] };
function alpesW(f) { try { return f.contentWindow.ALPES || null; } catch (e) { return null; } }
function camNadir(f) {
  const cvs = f.contentDocument.querySelector("canvas"), r = f.getBoundingClientRect(), w = cvs.clientWidth, h = cvs.clientHeight, asp = w / h;
  const fv = (asp < 1 ? 52 : 40) * rad, kmpp = largeurArret(4) / 1000 / iw;
  return { azimut: Math.PI, hauteur: 89 * rad, distance: kmpp * w / (2 * Math.tan(fv / 2) * asp), cible: [0, (ih / 2 - r.top - h / 2) * kmpp, 0] };
}
function alpesBascule(now, dt) {
  const f = sceneActive.alpes, A = f && f.dataset.charge ? alpesW(f) : null;
  if (!A || !A.camera || !A.pret) { if (!f) { basc.etat = "aucune"; basc.defaut = null; } return; }      // la scène n'est maniable qu'entière
  if (basc.etat === "aucune") {
    basc.defaut = basc.defaut || A.camera(); A.aller(0); A.pause();
    basc.nadir = camNadir(f); basc.cam = { ...basc.nadir }; A.regarder(basc.cam); basc.etat = "nadir"; basc.t0 = now; basc.s = 0; return;
  }
  if (basc.etat === "nadir" && but === null && f.classList.contains("visible") && now - (+f.dataset.vu) > 1000) basc.etat = "bascule";
  if (basc.etat !== "bascule" && basc.etat !== "retour") return;
  const cA = A.camera();
  if (basc.etat === "bascule" && (Math.abs(cA.distance - basc.cam.distance) > 1e-6 || Math.abs(cA.azimut - basc.cam.azimut) > 1e-9 || Math.abs(cA.hauteur - basc.cam.hauteur) > 1e-9)) {
    basc.etat = "finie"; basc.cam = cA; return;
  }
  const sens = basc.etat === "bascule" ? 1 : -1, D = basc.defaut, N0 = basc.nadir;
  const amp = Math.max(Math.abs(D.hauteur - N0.hauteur), Math.abs(D.azimut - N0.azimut)) / rad;
  basc.s = Math.min(1, Math.max(0, basc.s + sens * Math.min(dt / 3.2, 1.8 / (1.5 * Math.max(amp, 1)))));
  const e = lisse(0, 1, basc.s);
  basc.cam = { azimut: N0.azimut + (D.azimut - N0.azimut) * e, hauteur: N0.hauteur + (D.hauteur - N0.hauteur) * e,
    distance: N0.distance * Math.pow(D.distance / N0.distance, e), cible: [0, 1, 2].map(i => N0.cible[i] + (D.cible[i] - N0.cible[i]) * e) };
  A.regarder(basc.cam);
  if (sens > 0 && basc.s >= 1) basc.etat = "finie";
  if (sens < 0 && basc.s <= 0) { basc.etat = "nadir"; fermeScenes(null); }
}
// au relais : les lieux de la scène (étiquettes posées par sa propre projection) et les mêmes lieux sur notre globe
function mesureRelaisAlpes(f) {
  const r = f.getBoundingClientRect(), e = [];
  for (const el of f.contentDocument.querySelectorAll(".lieu")) {
    const m = /translate\(([-\d.e]+)px, ([-\d.e]+)px\)/.exec(el.style.transform), ll = LIEUX_A[el.textContent];
    if (!m || !ll || Math.acos(dot(surSphere(...ll), surSphere(GRE.lat, GRE.lon))) * RT > 6e4) continue;
    const q = projette(cam, add(mul(TERRE_UA, UA), mul(mv(RE, surSphere(...ll)), RT))); if (!q) continue;
    e.push(Math.hypot(q[0] - r.left - +m[1], q[1] - r.top - +m[2]) * cam.echelle / 1000);
  }
  e.sort((a, b) => a - b);
  relaisAlpes = { lieux: e.length, ecartKm: e.length ? e[e.length >> 1] : 99, ecarts: e.map(x => +x.toFixed(2)) };
}
let relaisAlpes = null;

// ---------- gestes : pincer et molette dans la plage de l'arrêt (les scènes gardent les leurs) ----------
// La plage d'un arrêt va jusqu'à mi-chemin (en unités de chemin) de ses voisins ; plus loin que la Terre, seulement
// au-dessus des Alpes. Relâché tout près de l'arrêt, on s'y repose ; dans la partie « carte », la carte reprend la main.
const plage = k => [k <= 0 ? -Infinity : (SIG[k - 1] + SIG[k]) / 2, k >= 4 ? SIG[4] : k === 3 ? SIG[3] : (SIG[k] + SIG[k + 1]) / 2];
const geste = { k: null, kRef: null, minuteur: 0, pointeurs: new Map(), dPrec: 0, pris: false };
const modeLibre = () => document.body.dataset.mode === "libre" && !(window.HDS && HDS.etat && HDS.etat.scen);
const horsGeste = el => !el || !el.closest || !!el.closest("#chaine, #bande, #barreInt, #zoomBloc, #bas, #titre, #panneauRecits, #intro, button, input, a, select");
function prendGeste() {
  if (geste.kRef === null) { let k = 0; for (let i = 1; i < SIG.length; i++) if (Math.abs(sigma - SIG[i]) < Math.abs(sigma - SIG[k])) k = i;
    geste.kRef = arretCle ? ARRETS.findIndex(a => a.cle === arretCle) : k; }               // la plage est celle de l'arrêt d'où l'on vient
  if (geste.k === null) geste.k = geste.kRef;
  if (!parMoi) { sigma = sigmaDeW(HDS.W); parMoi = true; }
  if (but !== null) { but = null; vit = 0; }
}
function deplace(ds) {
  const [lo, hi] = plage(geste.k), s2 = Math.min(hi, Math.max(lo, sigma + ds));
  if (Math.abs(s2 - sigma) < 1e-9) return;
  sigma = s2;
  if (arretCle) { arretCle = null; fermeScenes(null); chaine(); onglets(); frises(true); }
}
function finGeste() {
  const k = geste.k; geste.k = null; if (k === null) return;
  if (Math.abs(sigma - SIG[k]) < 0.05) { aller(ARRETS[k].cle); return; }
  if (sigma <= SIG[1] + 1e-9) { HDS.W = WdeLargeur(camera(sigma).w); parMoi = false; }
}
addEventListener("wheel", e => {
  if (!cam || !modeLibre() || horsGeste(e.target)) return;
  const auBord = !parMoi && HDS.W * Math.exp(e.deltaY * 0.0015) < ARRETS[1].W * 0.9999;     // la carte irait sous la Voie lactée
  if (!parMoi && !auBord) return;                                                       // la carte garde son geste
  e.preventDefault(); e.stopImmediatePropagation();
  prendGeste(); deplace(-e.deltaY * 0.0015 / RHO);
  clearTimeout(geste.minuteur); geste.minuteur = setTimeout(finGeste, 260);
}, { capture: true, passive: false });
addEventListener("pointerdown", e => {
  if (!cam || !modeLibre() || horsGeste(e.target)) return;
  geste.pointeurs.set(e.pointerId, [e.clientX, e.clientY]);
  if (geste.pointeurs.size === 2) {
    const [a, b] = [...geste.pointeurs.values()]; geste.dPrec = Math.hypot(a[0] - b[0], a[1] - b[1]); geste.pris = parMoi;
    if (geste.pris) { e.stopImmediatePropagation(); clearTimeout(geste.minuteur); prendGeste(); }
  }
}, true);
addEventListener("pointermove", e => {
  if (!geste.pointeurs.has(e.pointerId)) return;
  geste.pointeurs.set(e.pointerId, [e.clientX, e.clientY]);
  if (geste.pointeurs.size !== 2) return;
  const [a, b] = [...geste.pointeurs.values()], d = Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1]));
  if (!geste.pris) {                                  // la carte mène : on ne prend la main qu'à son bord intérieur
    if (!parMoi && d > geste.dPrec && HDS.W <= ARRETS[1].W * 1.0001) { geste.pris = true; prendGeste(); } else { geste.dPrec = d; return; }
  }
  e.stopImmediatePropagation();
  deplace(Math.log(d / geste.dPrec) / RHO); geste.dPrec = d;
}, true);
const leve = e => { if (!geste.pointeurs.delete(e.pointerId)) return; if (geste.pris && geste.pointeurs.size < 2) { geste.pris = false; finGeste(); } };
addEventListener("pointerup", leve, true); addEventListener("pointercancel", leve, true);

// ---------- fluidité : la carte s'allège pendant les transitions de l'axe ----------
// La toile de la carte est la plus lourde à dessiner (mesuré : 0,4 à 0,7 s par image sans carte graphique).
// Pendant une transition, si les images tardent, on en dessine un sous-échantillon honnête (ordre aléatoire,
// poids compensés par la carte elle-même) et à plus faible définition ; au repos, tout revient en pleine qualité.
const NIVEAUX = [[1, 1], [0.35, 1], [0.35, 0.5], [0.1, 0.5], [0.05, 0.35]];       // [part des points, définition]
const gouv = { niv: 0, memo: 3, dts: [], t: 0, actif: false, tPrec: 0 };
function niveau(n, now) {
  const r0 = NIVEAUX[gouv.niv][1]; gouv.niv = n; gouv.t = now; gouv.dts = [];
  window.__integBudget = NIVEAUX[n][0];
  if (NIVEAUX[n][1] !== r0) { window.__integResol = NIVEAUX[n][1]; dispatchEvent(new Event("resize")); }
}
function gouverne(now, actif) {
  const dt = gouv.tPrec ? now - gouv.tPrec : 16; gouv.tPrec = now;
  if (!actif) { if (gouv.actif) gouv.fin = now; gouv.actif = false; if (gouv.niv && now - (gouv.fin || 0) > 300) niveau(0, now); return; }
  if (!gouv.actif) { gouv.actif = true; if (gouv.memo !== gouv.niv) niveau(gouv.memo, now); return; }
  gouv.dts.push(dt); if (gouv.dts.length > 6) gouv.dts.shift();
  if (gouv.dts.length < 3 || now - gouv.t < 400) return;
  const med = [...gouv.dts].sort((a, b) => a - b)[gouv.dts.length >> 1];
  if (med > 40 && gouv.niv < NIVEAUX.length - 1) { niveau(Math.min(NIVEAUX.length - 1, gouv.niv + (med > 120 ? 2 : 1)), now); gouv.memo = gouv.niv; }
  else if (med < 14 && gouv.niv > 0) { niveau(gouv.niv - 1, now); gouv.memo = gouv.niv; }
}

// ---------- la boucle (appelée par la carte, avant son dessin) ----------
let tPrec = 0, couche = null;
let nIm = 0;
function image(now) {
  nIm++;
  const dt = Math.min(0.05, tPrec ? (now - tPrec) / 1000 : 0.016); tPrec = now;
  if (!HOPS.length) construireChemins();
  if (but !== null && basc.etat !== "retour") {
    const rest = but.s - sigma, sens = Math.sign(rest), A = V0 * vitesse / 0.9;
    vit = Math.min(vit + A * dt, V0 * vitesse, Math.sqrt(2 * A * Math.abs(rest)) + 0.02 * vitesse);
    let pas = sens * Math.min(Math.abs(rest), vit * dt);
    const w0 = camera(sigma).w;
    for (let i = 0; i < 30 && Math.abs(Math.log(camera(sigma + pas).w / w0)) > SAUT * vitesse; i++) pas *= 0.7;
    sigma += pas;
    if (Math.abs(but.s - sigma) < 1e-6) { sigma = but.s; arretCle = ARRETS[but.k].cle; but = null; vit = 0; arrivee(); }
  } else if (!parMoi && window.HDS) {
    sigma = sigmaDeW(HDS.W);                                    // la carte (curseur, pincement, récits) mène
    const k = sigma < (SIG[0] + SIG[1]) / 2 ? 0 : 1, ecart = Math.abs(Math.log(largeurDeW(HDS.W) / largeurArret(k)));
    arretCle = ecart < 0.05 ? ARRETS[k].cle : (sigma < SIG[1] ? null : arretCle);
  }
  cam = camera(sigma);
  // relais carte → scènes
  const Wc = WdeLargeur(cam.w), surCarte = cam.hop === 0 || (cam.hop === 1 && Wc >= 6.8e-5);
  if (parMoi && surCarte && Math.abs(HDS.W - Wc) > 1e-12 * Wc) HDS.W = Wc;
  aCarte = !parMoi ? 1 : surCarte ? 1 - ALPHA_A(Wc) : 0;           // quand la carte mène, elle seule est visible
  if (couche === "carte") aCarte = 1; else if (couche === "integ") aCarte = 0;
  gouverne(now, parMoi && but !== null && surCarte);
  const aInt = 1 - aCarte;
  document.body.classList.toggle("integ-sous", aCarte <= 0.001);
  if (aInt > 0.001) {
    const plein = Object.values(sceneActive).some(f => f.classList.contains("visible") && now - (+f.dataset.vu || now) > 1200);
    if (!plein) rendu(cam, aInt);
  } else { cv.style.opacity = tx.style.opacity = 0; }
  barre(cam.echelle);
  // la scène riche de l'arrêt : visible quand elle est chargée et a eu le temps de dessiner
  alpesBascule(now, dt);
  for (const f of Object.values(sceneActive)) {
    const prete = f.dataset.cle === "alpes" ? basc.etat === "nadir" : now - f.dataset.charge > 1500;
    if (but === null && f.dataset.charge && prete && !f.classList.contains("visible") && f.dataset.cle === sceneVisee()) {
      if (f.dataset.cle === "alpes") { const A = alpesW(f); A.aller(0); A.pause(); A.regarder(basc.cam); mesureRelaisAlpes(f); }
      f.classList.add("visible"); f.dataset.vu = now;
    }
  }
  const fv = Object.values(sceneActive).find(f => f.classList.contains("visible"));
  const nt = fv ? ageScene(fv) : null;
  if (nt !== friseT) { friseT = nt; }
  frises(false); chaine(); onglets();
  // l'axe n'apparaît qu'en exploration libre (les récits et la prise en main gardent leur écran)
  const libre = document.body.dataset.mode === "libre" && !(window.HDS && HDS.etat && HDS.etat.scen);
  $("chaine").hidden = !(parMoi || libre);
  const lg = $("legendeInt"), kk = Math.round(cam.lam), txt = fv ? "" : (cam.hop >= 1 && aInt > 0.5 ? (LEGENDES[ARRETS[Math.min(3, Math.max(1, kk))].cle] || "") : "");
  if (lg.textContent !== txt) lg.textContent = txt; lg.classList.toggle("vue", !!txt);
  if (journal) {
    const f = { t: now, sigma, lam: cam.lam, largeur: cam.w, echelle: surCarte && aCarte > 0.999 ? largeurDeW(HDS.W) / iw : cam.echelle };
    if (surCarte && aCarte > 0 && aCarte < 1) f.echelleCarte = largeurDeW(HDS.W) / iw;
    if (cam.hop === 1) { f.versSoleil = true; f.incl = cam.incl; f.rGal = R_SOLEIL_KPC * 1000 * PC / AL; const s = projette(cam, [0, 0, 0]); f.decentre = s ? Math.hypot(s[0] - iw / 2 - cam.ox, s[1] - ih / 2 - cam.oy) / iw : 1; }   // au centre de vue
    if (cam.hop === 2) { f.versTerre = true; f.dTerre = norm(sub(cam.focus, CIBLE_TERRE_M)); }
    if (cam.hop === 3) { f.versAlpes = true; f.ang = cam.ang; }
    f.hop = cam.hop; f.gouv = gouv.niv;
    if (basc.etat === "bascule" || basc.etat === "finie" || basc.etat === "retour") f.vue = basc.cam.hauteur / rad;
    else if (cam.hop === 3 && but !== null) f.vue = 90;
    journal.push(f);
  }
}
function arrivee() {
  if (but === null && sigma <= SIG[1] + 1e-9) { HDS.W = WdeLargeur(camera(sigma).w); parMoi = false; }
  if (sigma <= SIG[1] + 1e-9) HDS.W = WdeLargeur(camera(sigma).w);      // la carte reçoit l'échelle exacte de l'arrêt
  const A = ARRETS.find(a => a.cle === arretCle);
  if (A.scenes) setTimeout(() => { if (arretCle === A.cle && but === null) ouvreScene(onglet[A.cle] || A.scenes[0][0]); }, 250);
  chaine(); onglets(); frises(true);
}

addEventListener("resize", taille);
taille();
// une erreur ici ne doit jamais arrêter la boucle de la carte : elle est signalée à part, et la boucle continue
window.__integAvant = now => { try { image(now); } catch (e) { setTimeout(() => { throw e; }); } };
window.INT = {
  get pret() { return pret; }, arrets: ARRETS.map(a => a.cle), aller, vois: VOIS, tng: TNG,
  set vitesse(v) { vitesse = v; }, get vitesse() { return vitesse; },
  journal(on) { if (on) { journal = []; return true; } const j = journal; journal = null; return j; },
  etat() {
    const c = cam || camera(sigma);
    return { sigma, lam: c.lam, arret: arretCle, enCours: but !== null, bascule: basc.etat, gouv: gouv.niv, largeur: c.w, echelle: aCarte > 0.999 ? largeurDeW(HDS.W) / iw : c.echelle,
      largeurArret: arretCle ? largeurArret(ARRETS.findIndex(a => a.cle === arretCle)) : null, sol: c.sol || null, incl: c.incl, carte: aCarte, aG: A_G, aE: A_E, expo: EXPO, seuil: SEUIL };
  },
  placer(lam) {                                  // développement et planches : poser la caméra sur l'axe
    const h = Math.max(0, Math.min(3, Math.floor(lam))); but = null; vit = 0; parMoi = true; sigma = SIG[h] + (lam - h) * HOPS[h].S; arretCle = null;
    for (let i = 0; i <= Math.ceil(lam); i++) approche(i);
    if (sigma <= SIG[1] + 1e-9) HDS.W = WdeLargeur(camera(sigma).w);
    if (lam <= 1) parMoi = false;
    fermeScenes(null);
    if (Number.isInteger(lam)) { arretCle = ARRETS[lam].cle; arrivee(); }
  },
  charges: () => [...demandees], camera: s => camera(s ?? sigma), chemins: () => SIG.slice(),
  set couche(v) { couche = v; }, get couche() { return couche; }, get nIm() { return nIm; }, get relaisAlpes() { return relaisAlpes; }, plage: k => plage(k)
};
pret = true;
