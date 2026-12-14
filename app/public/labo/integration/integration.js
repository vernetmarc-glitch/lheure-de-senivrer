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
const LEGENDES = { galaxie: "Hypothèse : disque, bras et barre d'après Reid et al. 2019 ; étoiles voisines du catalogue HYG (Hipparcos, Gliese).",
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
    c.fov = h === 0 ? 12 : 12 + 33 * lisse(0.3, 2.0, d) - 10 * lisse(DEC_SOL() - 2, DEC_SOL(), d);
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
const PROJ = `uniform vec3 cam, rr, uu, bb; uniform vec2 tn;
vec4 projette(vec3 q, out float z, out float dist) { vec3 v = q - cam; z = -dot(v, bb); dist = length(v);
  return vec4(dot(v, rr) / tn.x, dot(v, uu) / tn.y, 0.0, z); }`;
const PPTS = prog(`${PROJ}
in vec3 ap; in vec4 ac; uniform float mode, px, mlim, dfoc, unite, taille, al; out vec3 col; out float a;
void main() {
  float z, d; gl_Position = projette(ap, z, d);
  if (mode < 0.5) { a = ac.w * al; gl_PointSize = taille * px; }
  else { float mr = ac.w + 5.0 * log(max(d * unite, 1e-9) / dfoc) / log(10.0); float f = pow(10.0, -0.4 * (mr - mlim));
    a = pow(min(f, 1.0), 1.7) * al; gl_PointSize = clamp(1.3 + 2.2 * log(1.0 + f) / log(10.0), 1.0, 9.0) * px; }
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

// la galaxie : modèle d'après les paramètres publiés (hypothèse signalée) — disque exponentiel,
// bras spiraux logarithmiques (Reid et al. 2019), barre (Wegg et al. 2015), bulbe
function graine(s) { return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
function galaxieModele() {
  const R = graine(7), G = () => Math.sqrt(-2 * Math.log(R() + 1e-12)) * Math.cos(2 * Math.PI * R());
  const N = 90000, pos = new Float32Array(N * 3), col = new Float32Array(N * 4);
  // bras (rayon de référence kpc, angle de référence °, pas °) — Reid et al. 2019, repère galactocentrique
  const BRAS = [[5.0, 20, 12], [5.0, 200, 12], [5.0, 110, 12], [5.0, 290, 12], [8.26, 180 - 9, 11.4]];
  const soleil = [-R_SOLEIL_KPC, 0, 0];
  const AMAS = Array.from({ length: 260 }, () => { const k = Math.floor(R() * 4), [r0, p0, pas] = BRAS[k], r = 3.5 + 11 * Math.pow(R(), 1.1);
    const ph = p0 * rad + Math.log(r / r0) / Math.tan(pas * rad) + G() * 0.08; return [r * Math.cos(ph), r * Math.sin(ph)]; });
  for (let i = 0; i < N; i++) {
    const t = R(); let x, y, z, c;
    if (t < 0.14) {                                           // bulbe et barre (≈ 27° de la ligne Soleil–centre)
      const bx = G() * 1.5, by = G() * 0.5, a = 27 * rad; x = bx * Math.cos(a) - by * Math.sin(a); y = bx * Math.sin(a) + by * Math.cos(a); z = G() * 0.3;
      c = [1.0, 0.7, 0.4, 0.22];
    } else if (t < 0.50) {                                    // bras : étoiles réparties le long des bras, en grumeaux
      const k = Math.floor(R() * BRAS.length), [r0, p0, pas] = BRAS[k];
      const r = k === 4 ? 7.0 + R() * 2.6 : 3.2 + 12 * Math.pow(R(), 1.15);
      const ph = p0 * rad + Math.log(r / r0) / Math.tan(pas * rad) + G() * 0.05;
      const ec = G() * (0.18 + 0.05 * r) * (k === 4 ? 0.6 : 1);
      x = r * Math.cos(ph) + ec * Math.sin(ph); y = r * Math.sin(ph) - ec * Math.cos(ph); z = G() * 0.08;
      const jeune = R() < 0.07; c = jeune ? [1.0, 0.42, 0.7, 0.85] : [0.78, 0.8, 1.0, 0.5];
    } else if (t < 0.58) {                                    // amas et régions de formation d'étoiles sur les bras
      const [ax, ay] = AMAS[Math.floor(R() * AMAS.length)]; x = ax + G() * 0.12; y = ay + G() * 0.12; z = G() * 0.05;
      c = R() < 0.5 ? [1.0, 0.5, 0.78, 0.8] : [0.7, 0.8, 1.0, 0.7];
    } else {                                                   // disque exponentiel (longueur 2,6 kpc), plus épais
      const r = -2.6 * Math.log(1 - R() * 0.995), ph = R() * 2 * Math.PI; x = r * Math.cos(ph); y = r * Math.sin(ph); z = G() * 0.3;
      c = [0.95, 0.62, 0.8, 0.3];
    }
    // repère héliocentrique galactique (pc) : x vers le centre
    pos[3 * i] = (x - soleil[0]) * 1000; pos[3 * i + 1] = (y - soleil[1]) * 1000; pos[3 * i + 2] = z * 1000;
    col.set(c, 4 * i);
  }
  // le Soleil est à l'origine : x_helio = x_gc + 8,2 ; le centre galactique est donc en (+8 200, 0, 0) pc
  return nuage(pos, col);
}
const FR = { "Proxima Centauri": "Proxima du Centaure", "Rigil Kentaurus": "Alpha du Centaure", "Toliman": "Alpha du Centaure B", "Barnard's Star": "étoile de Barnard",
  "Betelgeuse": "Bételgeuse", "Vega": "Véga", "Polaris": "étoile Polaire", "Kapteyn's Star": "étoile de Kapteyn", "Van Maanen's Star": "étoile de Van Maanen",
  "Spica": "l'Épi", "Aldebaran": "Aldébaran", "Regulus": "Régulus", "Achernar": "Achernar", "Luyten's Star": "étoile de Luyten", "Teegarden's Star": "étoile de Teegarden" };
let GALAXIE = null, ETOILES = null, NOMS = [], ORBITES = [], POINTS_PL = null, TEX_T = null, TEX_A = null, texT = 0, texA = 0;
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
  if (k >= 2) chargeEtoiles();
  if (k >= 3 && !TEX_T) { TEX_T = 1; texture("../terre/donnees/surface-juin.jpg", false).then(t => { TEX_T = t; texT = performance.now(); }); }
  if (k >= 4 && !TEX_A) { TEX_A = 1; texture("../alpes/donnees/mosaique_2048.jpg", true).then(t => { TEX_A = t; texA = performance.now(); }); }
}

function taille() {
  iw = innerWidth; ih = innerHeight; DPR = Math.min(2, devicePixelRatio || 1);
  for (const c of [cv, tx]) { c.width = Math.round(iw * DPR); c.height = Math.round(ih * DPR); }
  const lam = cam ? cam.lam : 0; construireChemins();
  if (cam) { const h = Math.min(HOPS.length - 1, Math.floor(lam)); sigma = SIG[h] + (lam - h) * HOPS[h].S; if (but !== null) but.s = SIG[but.k]; }
  frises(true);
}

function attribut(buf, loc, n) { gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, 0, 0); }
function regleCam(P, c, origine, unite) {     // caméra exprimée dans le repère d'une couche (origine en m, unité en m)
  gl.useProgram(P.p);
  const q = mul(sub(c.pos, origine), 1 / unite);
  gl.uniform3fv(P.U("cam"), q); gl.uniform3fv(P.U("rr"), c.r); gl.uniform3fv(P.U("uu"), c.u); gl.uniform3fv(P.U("bb"), c.b);
  gl.uniform2f(P.U("tn"), c.tanx, c.tany);
}
function dessinePoints(N, c, origine, unite, mode, al, o = {}) {
  if (!N || al <= 0.002) return;
  regleCam(PPTS, c, origine, unite);
  gl.uniform1f(PPTS.U("mode"), mode); gl.uniform1f(PPTS.U("px"), DPR); gl.uniform1f(PPTS.U("al"), al);
  gl.uniform1f(PPTS.U("taille"), o.taille || 1.6); gl.uniform1f(PPTS.U("mlim"), o.mlim ?? 5.5);
  gl.uniform1f(PPTS.U("dfoc"), o.dfoc || 1); gl.uniform1f(PPTS.U("unite"), o.unitePc || 1);
  const ap = gl.getAttribLocation(PPTS.p, "ap"), ac = gl.getAttribLocation(PPTS.p, "ac");
  attribut(N.p, ap, 3); attribut(N.c, ac, 4);
  gl.drawArrays(gl.POINTS, 0, N.n);
  gl.disableVertexAttribArray(ap); gl.disableVertexAttribArray(ac);
}
function projette(c, p) {                       // point (m, héliocentrique galactique) → pixels CSS
  const v = sub(p, c.pos), z = -dot(v, c.b); if (z <= 0) return null;
  return [iw / 2 + dot(v, c.r) / (z * c.tanx) * iw / 2, ih / 2 - dot(v, c.u) / (z * c.tany) * ih / 2, z];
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
  // la galaxie (modèle) : s'efface quand les étoiles voisines prennent le relais
  if (!GALAXIE) GALAXIE = galaxieModele();
  const aG = 1 - lisse(1.4, 2.6, d);
  if (aG > 0) dessinePoints(GALAXIE, c, [0, 0, 0], PC, 0, (0.42 - 0.22 * lisse(INCL0, 89.5, c.incl ?? 89.5)) * aG, { taille: 1.5 + 1.2 * lisse(0, 1.8, d) });
  if (aG > 0.05) etq([R_SOLEIL_KPC * 1000 * PC, 0, 0], "centre de la Voie lactée", aG * (1 - lisse(0.8, 1.6, d)) * 0.9);
  // étoiles voisines (HYG), éclat relatif à la distance du point visé : la carte du voisinage
  if (ETOILES) {
    const aE = lisse(0.9, 2.0, d);
    if (aE > 0) dessinePoints(ETOILES, c, [0, 0, 0], PC, 1, aE, { mlim: 4.6, dfoc: Math.max(pcm, 1e-9), unitePc: 1 });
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
        const w = f.contentWindow; w.addEventListener("error", e => console.error("scène " + cle + " : " + e.message)); } catch (e) { /* même origine attendue */ }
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
  if (cam.lam <= 1.001) sigma = sigmaDeW(HDS.W);
  but = { k, s: SIG[k] }; arretCle = null; parMoi = true;
  for (let i = Math.min(k, Math.round(cam.lam)); i <= k; i++) approche(i);
  for (let i = k; i <= Math.round(cam.lam); i++) approche(i);
  approche(k);
  fermeScenes(null); chaine(); onglets(); frises(true);
}

// ---------- la boucle (appelée par la carte, avant son dessin) ----------
let tPrec = 0;
function image(now) {
  const dt = Math.min(0.05, tPrec ? (now - tPrec) / 1000 : 0.016); tPrec = now;
  if (!HOPS.length) construireChemins();
  if (but !== null) {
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
  const aInt = 1 - aCarte;
  document.body.classList.toggle("integ-sous", aCarte <= 0.001);
  if (aInt > 0.001) {
    const plein = Object.values(sceneActive).some(f => f.classList.contains("visible") && now - (+f.dataset.vu || now) > 1200);
    if (!plein) rendu(cam, aInt);
  } else { cv.style.opacity = tx.style.opacity = 0; }
  barre(cam.echelle);
  // la scène riche de l'arrêt : visible quand elle est chargée et a eu le temps de dessiner
  for (const f of Object.values(sceneActive)) {
    if (but === null && f.dataset.charge && now - f.dataset.charge > 1500 && !f.classList.contains("visible") && f.dataset.cle === sceneVisee()) { f.classList.add("visible"); f.dataset.vu = now; }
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
    if (cam.hop === 1) { f.versSoleil = true; f.incl = cam.incl; f.rGal = R_SOLEIL_KPC * 1000 * PC / AL; const s = projette(cam, [0, 0, 0]); f.decentre = s ? Math.hypot(s[0] - iw / 2, s[1] - ih / 2) / iw : 1; }
    if (cam.hop === 2) { f.versTerre = true; f.dTerre = norm(sub(cam.focus, CIBLE_TERRE_M)); }
    if (cam.hop === 3) { f.versAlpes = true; f.ang = cam.ang; }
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
window.__integAvant = image;
window.INT = {
  get pret() { return pret; }, arrets: ARRETS.map(a => a.cle), aller,
  set vitesse(v) { vitesse = v; }, get vitesse() { return vitesse; },
  journal(on) { if (on) { journal = []; return true; } const j = journal; journal = null; return j; },
  etat() {
    const c = cam || camera(sigma);
    return { sigma, lam: c.lam, arret: arretCle, enCours: but !== null, largeur: c.w, echelle: aCarte > 0.999 ? largeurDeW(HDS.W) / iw : c.echelle,
      largeurArret: arretCle ? largeurArret(ARRETS.findIndex(a => a.cle === arretCle)) : null, sol: c.sol || null, incl: c.incl, carte: aCarte };
  },
  placer(lam) {                                  // développement et planches : poser la caméra sur l'axe
    const h = Math.min(3, Math.floor(lam)); but = null; vit = 0; parMoi = true; sigma = SIG[h] + (lam - h) * HOPS[h].S; arretCle = null;
    for (let i = 0; i <= Math.ceil(lam); i++) approche(i);
    if (sigma <= SIG[1] + 1e-9) HDS.W = WdeLargeur(camera(sigma).w);
    if (lam <= 1) parMoi = false;
    fermeScenes(null);
    if (Number.isInteger(lam)) { arretCle = ARRETS[lam].cle; arrivee(); }
  },
  charges: () => [...demandees], camera: s => camera(s ?? sigma), chemins: () => SIG.slice()
};
pret = true;
