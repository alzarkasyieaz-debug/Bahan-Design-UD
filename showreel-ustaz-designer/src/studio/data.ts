import * as THREE from 'three';
import { Easing, random } from 'remotion';

export const DUR = 900; // 30 s
export const CUT = 450; // potongan ke babak kedua
export const SPARK = [474, 600] as const; // percikan naik dari tangan, meletup pada bingkai kedua

/** Karya: [tekstur, lebar/tinggi]. Tekstur "dinding" ialah satu video berisi 10 klip. */
export type Item = { tex: string; asp: number; rect: [number, number, number, number] };
const gambar: [string, number][] = [
  ['ebook-cikgu', 0.749], ['poster-dakwah', 1.204], ['dm-niat', 1.778], ['ebook-scroll', 0.772], ['poster-coaching', 1.161], ['latihan-2', 1.297],
  ['dm-bunting', 0.779], ['ebook-30hari', 0.714], ['dm-tawaf', 1.778], ['poster-phd', 0.915], ['video-keluarga', 0.562], ['poster-kombo', 1.358],
  ['dm-kalendar', 0.844], ['buku-walid', 1.178], ['ebook-claude', 0.71], ['dm-tertib', 1.778], ['latihan-1', 1.297], ['poster-empat', 0.911],
  ['dm-saie', 1.778], ['poster-iklan', 0.912], ['ceramah-mic', 0.857], ['dm-cukur', 1.778], ['video-senja', 0.562], ['latihan-3', 1.297],
];
const G: Item[] = gambar.map(([tex, asp]) => ({ tex, asp, rect: [0, 0, 1, 1] }));
// Petak dalam video "dinding" (1800x1640), dikecilkan 2 px supaya jiran tidak bocor
const petak = (x: number, y: number, w: number, h: number): Item => ({
  tex: 'dinding', asp: w / h, rect: [(x + 2) / 1800, 1 - (y + h - 2) / 1640, (w - 4) / 1800, (h - 4) / 1640],
});
export const KLIP = {
  caption: petak(0, 0, 360, 640), empatA: petak(360, 0, 360, 640), empatB: petak(720, 0, 360, 640), empatC: petak(1080, 0, 360, 640), gugup: petak(1440, 0, 360, 640),
  tenang: petak(0, 640, 360, 640), siang: petak(360, 640, 360, 640), senja: petak(720, 640, 360, 640), malam: petak(1080, 640, 360, 640), jawi: petak(0, 1280, 640, 360),
};
const K = KLIP;
// 48 slaid kursus umrah dalam satu imej 8 x 6
const S: Item[] = Array.from({ length: 48 }, (_, i) => ({ tex: 'slaid', asp: 1.778, rect: [((i % 8) + 0.006) / 8, 1 - (Math.floor(i / 8) + 0.99) / 6, 0.985 / 8, 0.98 / 6] }));

export type Panel = Item & { p: THREE.Vector3; h: number; ry: number; lahir: number; id: number; jauh: number };

export type Cam = { p: [number, number, number]; t: [number, number, number]; fov: number };

const bina = (cam: Cam, wh: number) => {
  const c = new THREE.PerspectiveCamera(cam.fov, wh, 0.1, 80);
  c.position.set(...cam.p); c.lookAt(...cam.t); c.updateMatrixWorld(); c.updateProjectionMatrix();
  return c;
};

type Lapis = { n: number; h: [number, number]; d: [number, number]; item: Item[] };
/** Letak panel dalam ruang skrin kamera akhir supaya tidak bertindih dan tidak menutup watak atau teks */
const susun = (seed: string, cam: Cam, wh: number, lapis: Lapis[], elak: [number, number, number, number][], longgar: number) => {
  const c = bina(cam, wh); const tan = Math.tan((cam.fov * Math.PI) / 360);
  const ada: [number, number, number, number][] = []; const out: Panel[] = [];
  const v = new THREE.Vector3(); const f = new THREE.Vector3(); c.getWorldDirection(f);
  lapis.forEach((L, li) => {
    let dapat = 0;
    for (let i = 0; i < 4000 && dapat < L.n; i++) {
      const r = (k: string) => random(`${seed}-${li}-${i}-${k}`);
      const it = L.item[dapat % L.item.length];
      const d = L.d[0] + (L.d[1] - L.d[0]) * r('d'); let h = L.h[0] + (L.h[1] - L.h[0]) * r('h');
      if (it.asp > 1.5) h *= 0.72; else if (it.asp < 0.65) h *= 1.18;
      const hn = h / (2 * d * tan); const wn = (hn * it.asp) / wh; // separuh saiz dalam NDC x2
      const nx = (r('x') * 2 - 1) * 1.06; const ny = r('y') * 2.1 - 1.02;
      const a: [number, number, number, number] = [nx - wn, ny - hn, nx + wn, ny + hn];
      const tindih = (b: number[], s: number) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > -s / wh && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > -s;
      if (elak.some((e) => tindih(e, 0)) || ada.some((e) => tindih(e, longgar))) continue;
      v.set(nx, ny, 0.5).unproject(c).sub(c.position).normalize();
      const p = c.position.clone().addScaledVector(v, d / v.dot(f));
      if (p.y - h / 2 < 0.12) continue;
      ada.push(a); dapat++;
      out.push({ ...it, p, h, ry: -Math.atan2(p.x - cam.t[0], 9) * 0.9 + (r('ry') - 0.5) * 0.22, lahir: 0, id: out.length, jauh: d });
    }
  });
  return out;
};

export const camera = (f: number, P: boolean): Cam => {
  const e = (a: number, b: number) => { const x = Math.min(1, Math.max(0, (f - a) / (b - a))); return x * x * x * (x * (6 * x - 15) + 10); };
  const m = (p: number, a: number, b: number) => a + (b - a) * p;
  if (f < CUT) {
    const u = Math.min(1, f / CUT); const p = 1 - (1 - u) ** 1.7; // tarik keluar perlahan
    const g = Math.sin(f / 95) * 0.02;
    return P
      ? { p: [m(p, -0.5, -0.1) + g, m(p, 1.3, 1.36), m(p, 2.2, 4.6)], t: [m(p, -0.44, -0.2), m(p, 1.04, 1.12), 0], fov: 34 }
      : { p: [m(p, -0.66, 0.42) + g, m(p, 1.28, 1.36), m(p, 1.95, 3.95)], t: [m(p, -0.27, 0.26), m(p, 1.1, 1.15), 0], fov: 30 };
  }
  const a = e(CUT - 90, 640); const b = Easing.bezier(0.3, 0, 0.15, 1)(Math.min(1, Math.max(0, (f - 578) / 312))); const g = Math.sin(f / 95) * 0.02;
  return P
    ? { p: [m(b, m(a, 0.35, 0.2), 0.42) + g, m(b, m(a, 1.3, 1.36), 1.8), m(b, m(a, 2.5, 3.8), 6.5)], t: [m(b, m(a, 0.3, 0.16), 0.38), m(b, m(a, 1.08, 1.26), 1.1), 0], fov: 34 }
    : { p: [m(b, m(a, -0.35, -0.12), 0.36) + g, m(b, m(a, 1.26, 1.32), 1.75), m(b, m(a, 2.15, 3.2), 7.5)], t: [m(b, m(a, 0.2, 0.06), 0.3), m(b, m(a, 1.1, 1.24), 1.66), 0], fov: 30 };
};

/** Panel babak pertama: muncul satu demi satu di belakang meja */
export const panel1 = (P: boolean): Panel[] => {
  const wh = P ? 9 / 16 : 16 / 9; const cam = camera(CUT - 1, P);
  const it = [K.siang, G[0], G[2], K.empatB, G[1], G[5], K.tenang, G[3], S[5], G[4], K.jawi, G[6], S[7], G[7], G[11], K.malam, G[8], G[13], G[16], S[18], S[12], G[9], S[25], G[12], S[33], G[14]];
  const elak: [number, number, number, number][] = P ? [[-0.9, -1, 0.25, 0.32], [0.2, -1, 1, 0.18], [-1, -1, 1, -0.2]] : [[-0.66, -1, -0.1, 0.40], [-0.2, -1, 1, 0.24], [-1, -1, 1, -0.4]];
  const L = susun(`satu${P}`, cam, wh, [
    { n: 6, h: [0.62, 0.74], d: [5.4, 6.6], item: it }, { n: 12, h: [0.6, 0.8], d: [7.5, 10], item: it.slice(6) }, { n: 14, h: [0.6, 0.8], d: [11, 15], item: it.slice(12).concat(it) },
  ], elak, 0.035);
  const susunan = L.map((x) => ({ x, k: random(`lahir1${x.id}`) })).sort((a, b) => a.k - b.k).map((o) => o.x);
  susunan.forEach((x, i) => { x.lahir = i < 4 ? -40 : 56 + (i - 4) * ((P ? 230 : 290) / Math.max(1, susunan.length - 5)); });
  return L;
};

/** Panel babak kedua: lautan karya, dibina mengikut bingkai akhir */
export const panel2 = (P: boolean): Panel[] => {
  const wh = P ? 9 / 16 : 16 / 9; const cam = camera(DUR, P);
  const besar = [K.siang, G[0], G[1], K.empatB, G[2], K.tenang, G[3], K.malam, G[5], K.jawi, G[4], K.senja, G[6]];
  const sedang = [G[7], K.empatC, G[8], G[9], K.gugup, S[2], G[11], G[12], K.caption, G[13], S[7], G[14], G[16], K.empatA, G[17], S[18], S[12], G[19], S[5], G[20], G[15], G[23], S[11], S[30]];
  const lain = G.filter((g) => !g.tex.startsWith('video-') && !g.tex.startsWith('dm-t'));
  const kecil = S.flatMap((s, i) => (i % 3 === 0 ? [s, lain[(i / 3) % lain.length]] : [s]));
  const elak: [number, number, number, number][] = P ? [[-0.42, -1, 0.5, 0.26], [-1, -1, -0.3, 0.18], [-1, -1, 1, -0.11]] : [[-0.17, -1, 0.21, 0.0], [-0.8, -1, -0.1, -0.12], [-0.56, -1, 0.56, -0.42]];
  const L = susun(`dua${P}`, cam, wh, [
    { n: P ? 8 : 9, h: [0.78, 0.98], d: [5.2, 7], item: besar }, { n: P ? 20 : 24, h: [0.72, 0.95], d: [8, 11.5], item: sedang },
    { n: P ? 40 : 62, h: [0.62, 0.85], d: [12.5, 17], item: kecil }, { n: P ? 60 : 90, h: [0.5, 0.75], d: [18, 26], item: kecil.slice(9).concat(kecil) },
  ], elak, 0.02);
  // Yang sudah kelihatan awal: beberapa sedia ada, selebihnya terbang keluar daripada letupan cahaya
  const awal = bina(camera(560, P), wh); const q = new THREE.Vector3(); let n = 0;
  L.forEach((x) => {
    q.copy(x.p).project(awal);
    const nampak = q.z < 1 && Math.abs(q.x) < 1.1 && Math.abs(q.y) < 1.1;
    // Jangan ada panel kecil atau panel tepat di belakang watak semasa percikan naik
    const lapang = x.jauh < 13 && (q.y > 0.5 || q.x < -0.25 || q.x > 0.72);
    if (nampak && lapang && n < 7 && random(`a${x.id}`) < 0.7) { x.lahir = 400 + n * 24; n++; } else x.lahir = SPARK[1] - 4 + random(`b${x.id}`) * 110;
  });
  return L;
};
