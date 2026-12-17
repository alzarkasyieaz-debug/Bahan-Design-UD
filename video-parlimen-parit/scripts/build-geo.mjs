// Menukar sempadan GeoJSON rasmi (DOSM / data.gov.my, repo dosm-malaysia/aksara-front,
// packages/datagovmy-ui/src/lib/geojson) kepada laluan SVG yang telah diunjurkan.
// Guna:  node scripts/build-geo.mjs /laluan/ke/aksara-front/packages/datagovmy-ui/src/lib/geojson
// Output: src/data/geo.json  (dijana — jangan sunting manual)
// Fail sumber dibaca sebagai TEKS dan dihurai sebagai JSON — tiada kod luar dijalankan.
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const src = process.argv[2];
if (!src) { console.error('Nyatakan folder geojson aksara-front.'); process.exit(1); }

// Unjuran equirectangular ringkas (latitud Malaysia ~1–7°, herotan < 1%)
const LON0 = 99.4, LAT0 = 7.5, K = 85; // 1 darjah = 85 unit
const proj = ([lon, lat]) => [(lon - LON0) * K, (LAT0 - lat) * K];

/** Ambil hanya objek "geometry" dan "properties" daripada fail .ts (objek literal) melalui JSON.parse. */
const readTsObject = (file) => {
  let txt = fs.readFileSync(file, 'utf8');
  txt = txt.replace(/^\s*export default\s*/m, '').replace(/;\s*$/, '');
  txt = txt.replace(/([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:/g, '$1"$2":'); // kunci tanpa petikan
  txt = txt.replace(/,(\s*[}\]])/g, '$1'); // koma hujung
  return JSON.parse(txt);
};

const toPath = (geom, dp) => {
  const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates;
  let d = '';
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const poly of polys) for (const ring of poly) {
    let last = '';
    ring.forEach((c, i) => {
      const [x, y] = proj(c);
      minX = Math.min(minX, x); minY = Math.min(minY, y); maxX = Math.max(maxX, x); maxY = Math.max(maxY, y);
      const pt = `${x.toFixed(dp)},${y.toFixed(dp)}`;
      if (pt === last) return;
      d += (i === 0 ? 'M' : 'L') + pt;
      last = pt;
    });
    d += 'Z';
  }
  return { d, bbox: [minX, minY, maxX, maxY].map((v) => +v.toFixed(2)) };
};

const states = {};
for (const f of fs.readdirSync(path.join(src, 'state'))) {
  if (f.startsWith('_') || f === 'index.ts') continue;
  const o = readTsObject(path.join(src, 'state', f));
  const name = o.properties.state;
  states[name] = toPath(o.geometry, name === 'Perak' ? 2 : 1);
}
const parit = readTsObject(path.join(src, 'parlimen', 'p.069_parit.ts'));
const out = {
  source: 'DOSM / data.gov.my — dosm-malaysia/aksara-front (geojson negeri & parlimen P.069 Parit)',
  projection: { LON0, LAT0, K },
  states,
  parit: toPath(parit.geometry, 2),
};
fs.writeFileSync(path.join(root, 'src/data/geo.json'), JSON.stringify(out));
console.log('geo.json:', Object.keys(states).length, 'negeri + P.069 Parit', (fs.statSync(path.join(root, 'src/data/geo.json')).size / 1024).toFixed(0) + ' KB');
