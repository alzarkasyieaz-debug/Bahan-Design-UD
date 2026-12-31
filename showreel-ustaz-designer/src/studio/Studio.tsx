import React, { useLayoutEffect, useMemo, useRef, useState } from 'react';
import { ThreeCanvas, useOffthreadVideoTexture } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { AbsoluteFill, Audio, cancelRender, continueRender, delayRender, random, staticFile, useCurrentFrame, useRemotionEnvironment, useVideoConfig } from 'remotion';
import * as THREE from 'three';
import { camera, CUT, DUR, Item, KLIP, Panel, panel1, panel2, SPARK } from './data';
import { Teks } from './Teks';
import { starPts } from '../components/theme';

const NAMA = ['ebook-cikgu', 'poster-dakwah', 'dm-niat', 'ebook-scroll', 'poster-coaching', 'latihan-1', 'latihan-2', 'latihan-3', 'dm-bunting', 'ebook-30hari', 'dm-tawaf', 'poster-phd', 'video-keluarga', 'poster-kombo', 'dm-kalendar', 'buku-walid', 'ebook-claude', 'dm-tertib', 'poster-empat', 'dm-saie', 'poster-iklan', 'ceramah-mic', 'dm-cukur', 'video-senja', 'slaid', 'skrin-a', 'skrin-b', 'skrin-c', 'watak-depan', 'watak-depan-biru', 'watak-tangan', 'watak-tangan-biru', 'watak-tangan-emas'];
type Tex = Record<string, THREE.Texture>;
let muat: Promise<Tex> | null = null;
const muatkan = () => {
  muat ??= Promise.all(NAMA.map(async (n) => {
    const t = await new THREE.TextureLoader().loadAsync(staticFile(`studio/${n}.webp`));
    t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
    return [n, t] as const;
  })).then((x) => Object.fromEntries(x));
  return muat;
};

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (f: number, a: number, b: number) => { const x = clamp((f - a) / (b - a)); return x * x * (3 - 2 * x); };
const keluar = (x: number) => 1 - (1 - clamp(x)) ** 4;

const VERT = 'varying vec2 vUv; varying float vD; varying float vY; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vY=w.y; vec4 m=viewMatrix*w; vD=-m.z; gl_Position=projectionMatrix*m; }';
const FPANEL = `uniform sampler2D map; uniform vec4 rect; uniform float op, dim, asp, pantul, kabur; varying vec2 vUv; varying float vD; varying float vY;
float rb(vec2 p, vec2 b, float r){ vec2 q=abs(p)-b+r; return min(max(q.x,q.y),0.)+length(max(q,0.))-r; }
void main(){ vec3 c=texture2D(map, rect.xy+vUv*rect.zw, kabur).rgb; vec2 p=(vUv-.5)*vec2(asp,1.); float d=rb(p, vec2(asp,1.)*.5, .035); float w=fwidth(d)+.0005;
float a=1.-smoothstep(-w,w,d); float t=smoothstep(-.012-w,-.012,d); c=mix(c, c*.45+vec3(.42,.52,.72)*.75, t*.7);
float fog=smoothstep(5.,26.,vD)*.72; c=mix(c*dim, vec3(.016,.036,.082), fog); float r=mix(1., .16*exp(vY*1.7), pantul); gl_FragColor=vec4(c, a*op*r); }`;
const Kad: React.FC<{ tex: THREE.Texture; it: Item; h: number; op: number; dim: number; pantul?: boolean; order?: number; kabur?: number }> = ({ tex, it, h, op, dim, pantul = false, order = 0, kabur = 0 }) => {
  const u = useMemo(() => ({ map: { value: tex }, rect: { value: new THREE.Vector4(...it.rect) }, op: { value: 1 }, dim: { value: 1 }, asp: { value: it.asp }, pantul: { value: pantul ? 1 : 0 }, kabur: { value: 0 } }), []);
  u.rect.value.set(...it.rect); u.asp.value = it.asp;
  u.kabur.value = it.tex === 'dinding' ? 0 : kabur; u.map.value = tex; u.op.value = op; u.dim.value = dim;
  return (
    <mesh renderOrder={order}>
      <planeGeometry args={[h * it.asp, h]} />
      <shaderMaterial uniforms={u} vertexShader={VERT} fragmentShader={FPANEL} transparent depthWrite={false} side={THREE.DoubleSide} />
    </mesh>
  );
};

/** Watak: gambar sebenar pada satah, dengan cahaya tepi yang berubah */
const FWATAK = 'uniform sampler2D map; uniform vec3 warna; uniform float op, mul; varying vec2 vUv; void main(){ vec4 c=texture2D(map,vUv); gl_FragColor=vec4(c.rgb*mul*warna, c.a*op); }';
const Satah: React.FC<{ tex: THREE.Texture; w: number; h: number; mul?: number; op?: number; warna?: string; tambah?: boolean; order: number; z?: number; sisi?: boolean }> = ({ tex, w, h, mul = 1, op = 1, warna = '#ffffff', tambah = false, order, z = 0, sisi = false }) => {
  const u = useMemo(() => ({ map: { value: tex }, warna: { value: new THREE.Vector3(...[1, 3, 5].map((i) => parseInt(warna.slice(i, i + 2), 16) / 255)) }, op: { value: 1 }, mul: { value: 1 } }), []);
  u.map.value = tex; u.op.value = op; u.mul.value = mul;
  return (
    <mesh renderOrder={order} position-z={z}>
      <planeGeometry args={[w, h]} />
      <shaderMaterial uniforms={u} vertexShader={VERT} fragmentShader={FWATAK} transparent depthWrite={false} side={sisi ? THREE.DoubleSide : THREE.FrontSide} blending={tambah ? THREE.AdditiveBlending : THREE.NormalBlending} />
    </mesh>
  );
};

const FCAHAYA = 'uniform vec3 warna; uniform float op, garis; varying vec2 vUv; void main(){ vec2 p=(vUv-.5)*2.; float r=length(p); float a=mix(pow(clamp(1.-r,0.,1.),2.2), exp(-abs(p.y)*26.)*pow(clamp(1.-abs(p.x),0.,1.),2.4), garis); float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5; gl_FragColor=vec4(max(vec3(0.),warna*a*op+n*.010*smoothstep(0.,.05,a)), 1.); }';
const Cahaya: React.FC<{ p: [number, number, number]; s: [number, number]; warna: [number, number, number]; op: number; garis?: boolean; order?: number; rx?: number; tembus?: boolean }> = ({ p, s, warna, op, garis = false, order = 1, rx = 0, tembus = false }) => {
  const u = useMemo(() => ({ warna: { value: new THREE.Vector3(...warna) }, op: { value: 1 }, garis: { value: garis ? 1 : 0 } }), []);
  u.op.value = op;
  return op <= 0.002 ? null : (
    <mesh position={p} rotation-x={rx} renderOrder={order}>
      <planeGeometry args={s} />
      <shaderMaterial uniforms={u} vertexShader={VERT} fragmentShader={FCAHAYA} transparent depthWrite={false} depthTest={!tembus} blending={THREE.AdditiveBlending} />
    </mesh>
  );
};

/** Butiran cahaya: percikan emas dan debu studio */
type Titik = { p: [number, number, number]; s: number; a: number };
const Butir: React.FC<{ data: Titik[]; warna: [number, number, number]; H: number; order: number }> = ({ data, warna, H, order }) => {
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const u = useMemo(() => ({ warna: { value: new THREE.Vector3(...warna) }, H: { value: H } }), []);
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(data.flatMap((d) => d.p)), 3));
  geo.setAttribute('sa', new THREE.BufferAttribute(new Float32Array(data.flatMap((d) => [d.s, d.a])), 2));
  return data.length ? (
    <points geometry={geo} renderOrder={order} frustumCulled={false}>
      <shaderMaterial uniforms={u} transparent depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending}
        vertexShader="attribute vec2 sa; varying float vA; uniform float H; void main(){ vA=sa.y; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=max(1.5, sa.x*H*1.9/-m.z); }"
        fragmentShader="uniform vec3 warna; varying float vA; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=pow(clamp(1.-r,0.,1.),1.8); vec3 c=mix(warna, vec3(1.,.95,.82), a*a*.8); gl_FragColor=vec4(c*a*vA,1.); }" />
    </points>
  ) : null;
};

const corak = () => {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 512; const g = c.getContext('2d')!;
  g.fillStyle = '#04070f'; g.fillRect(0, 0, 2048, 512); g.strokeStyle = 'rgba(227,176,75,.34)'; g.lineWidth = 2.4;
  for (let x = 0; x <= 2048; x += 128) for (let y = 0; y <= 512; y += 128) { g.beginPath(); starPts(x, y, 64).split(' ').forEach((s, i) => { const [a, b] = s.split(',').map(Number); if (i) g.lineTo(a, b); else g.moveTo(a, b); }); g.closePath(); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};

const Monitor: React.FC<{ x: number; z: number; ry: number; tex: THREE.Texture; on: number; klip?: { tex: THREE.Texture; it: Item } }> = ({ x, z, ry, tex, on, klip }) => {
  const w = 0.62; const h = w * 0.5625; const y = 0.86 + 0.13 + h / 2;
  // tetingkap pratonton dalam skrin-b: x 10-830, y 38-508 daripada 1280x720
  const ph = (470 / 720) * h; const pw = klip ? Math.min(ph * klip.it.asp, (815 / 1280) * w) : 0;
  return (
    <group position={[x, y, z]} rotation-y={ry}>
      <mesh position-z={-0.014}><boxGeometry args={[w + 0.022, h + 0.022, 0.024]} /><meshStandardMaterial color="#0c0f16" roughness={0.4} metalness={0.6} /></mesh>
      <Satah tex={tex} w={w} h={h} mul={0.15 + on * 0.85} order={4} />
      {klip ? <group position={[((420 - 640) / 1280) * w, ((360 - 273) / 720) * h, 0.001]}><Kad tex={klip.tex} it={klip.it} h={pw / klip.it.asp} op={on} dim={1} order={5} /></group> : null}
      <mesh position={[0, -h / 2 - 0.06, -0.03]}><boxGeometry args={[0.05, 0.14, 0.02]} /><meshStandardMaterial color="#11151f" roughness={0.4} metalness={0.7} /></mesh>
      <mesh position={[0, -h / 2 - 0.124, 0.01]}><boxGeometry args={[0.24, 0.01, 0.17]} /><meshStandardMaterial color="#11151f" roughness={0.4} metalness={0.7} /></mesh>
    </group>
  );
};

const Meja: React.FC<{ tex: Tex; video: THREE.Texture | null; on: number; arah: 1 | -1; klip: Item; panel: THREE.Texture; led: number }> = ({ tex, video, on, arah, klip, panel, led }) => {
  const s = arah; const cx = 0.5 * s;
  const gelap = <meshStandardMaterial color="#1b2336" roughness={0.36} metalness={0.45} />;
  return (
    <group>
      <mesh position={[cx, 0.835, 0.66]}><boxGeometry args={[3.5, 0.05, 0.84]} />{gelap}</mesh>
      <mesh position={[cx, 0.405, 1.05]}><planeGeometry args={[3.42, 0.81]} /><meshStandardMaterial map={panel} roughness={0.55} metalness={0.25} emissiveMap={panel} emissive="#ffffff" emissiveIntensity={0.35 * led} /></mesh>
      <mesh position={[cx, 0.405, 0.65]}><boxGeometry args={[3.42, 0.81, 0.78]} /><meshStandardMaterial color="#070b14" roughness={0.6} /></mesh>
      <mesh position={[cx, 0.803, 1.083]}><planeGeometry args={[3.5, 0.0055]} /><meshBasicMaterial color={new THREE.Color(1.0 * led, 0.4 * led, 0.07 * led)} /></mesh>
      <Cahaya p={[cx, 0.79, 1.075]} s={[4.1, 0.42]} warna={[0.55, 0.33, 0.1]} op={0.42 * led} garis order={6} />
      <Cahaya p={[1.3 * s, 0.8615, 0.68]} s={[2.9, 0.85]} warna={[0.10, 0.19, 0.42]} op={0.75 * on} rx={-Math.PI / 2} order={3} />
      <Cahaya p={[-0.42 * s, 0.8615, 0.7]} s={[1.9, 0.8]} warna={[0.07, 0.10, 0.20]} op={0.8} rx={-Math.PI / 2} order={3} />
      {([[0.66, 0.42, -0.1, 'skrin-a'], [1.31, 0.45, -0.24, 'skrin-b'], [1.93, 0.6, -0.42, 'skrin-c']] as [number, number, number, string][]).map(([x, z, ry, n]) => (
        <group key={n} position={[x * s, 0.8622, z]} rotation-y={ry * s}><group position-z={0.2} rotation-x={-Math.PI / 2} scale={[1, -1, 1]}><Satah tex={tex[n]} w={0.62} h={0.32} mul={0.75} op={0.16 * on} tambah order={4} sisi /></group></group>
      ))}
      {/* konsol dan papan kekunci di hadapan watak */}
      <mesh position={[-0.42 * s, 0.89, 0.42]} rotation-x={0.16}><boxGeometry args={[0.98, 0.09, 0.3]} />{gelap}</mesh>
      {Array.from({ length: 30 }, (_, i) => (
        <mesh key={i} position={[-0.42 * s - 0.42 + (i % 10) * 0.093, 0.945 - Math.floor(i / 10) * 0.012, 0.35 + Math.floor(i / 10) * 0.075]}>
          <cylinderGeometry args={[0.013, 0.015, 0.022, 10]} /><meshStandardMaterial color={i % 7 === 0 ? '#e3b04b' : '#3a4664'} roughness={0.35} metalness={0.5} emissive={i % 7 === 0 ? '#e3b04b' : '#22335f'} emissiveIntensity={0.55 * on} />
        </mesh>
      ))}
      <mesh position={[0.72 * s, 0.869, 0.8]}><boxGeometry args={[0.46, 0.016, 0.15]} /><meshStandardMaterial color="#1c2436" roughness={0.5} emissive="#2c56b8" emissiveIntensity={0.35 * on} /></mesh>
      <Monitor x={0.66 * s} z={0.42} ry={-0.1 * s} tex={tex['skrin-a']} on={on} />
      <Monitor x={1.31 * s} z={0.45} ry={-0.24 * s} tex={tex['skrin-b']} on={ss(on, 0.1, 1)} klip={video ? { tex: video, it: klip } : undefined} />
      <Monitor x={1.93 * s} z={0.6} ry={-0.42 * s} tex={tex['skrin-c']} on={ss(on, 0.2, 1)} />
      <pointLight position={[1.2 * s, 1.2, 0.95]} intensity={1.5 * on} color="#5f8dff" distance={3} />
      <pointLight position={[-0.2 * s, 1.9, 1.7]} intensity={1.6} color="#cfdcff" distance={5} />
    </group>
  );
};

const Panel3: React.FC<{ x: Panel; f: number; tex: THREE.Texture | null; asal?: [number, number, number]; terang: number; kabur: number }> = ({ x, f, tex, asal, terang, kabur }) => {
  const u = (f - x.lahir) / (asal ? 46 : 34);
  if (u <= 0 || !tex) return null;
  const e = keluar(u); const r = (k: string) => random(`g${x.id}${k}`);
  const ap = Math.sin(f / (55 + r('v') * 40) + r('f') * 6.3) * 0.035;
  const p: [number, number, number] = asal
    ? [asal[0] + (x.p.x - asal[0]) * e, asal[1] + (x.p.y - asal[1]) * e + Math.sin(Math.PI * clamp(u)) * 0.18 + ap, asal[2] + (x.p.z - asal[2]) * e]
    : [x.p.x + (r('d') - 0.5) * 0.0006 * (f - (f < CUT ? CUT : DUR)), x.p.y + ap, x.p.z - (1 - e) * 0.7];
  const s = asal ? 0.06 + 0.94 * e : 0.9 + 0.1 * e;
  const op = clamp(u * (asal ? 3 : 1.3)); const kilat = asal ? (1 - ss(u, 0.1, 1)) * 0.55 : (1 - ss(u, 0, 1.6)) * 0.25;
  const ry = x.ry + Math.sin(f / 80 + r('y') * 6) * 0.03 + (asal ? (1 - e) * (r('t') - 0.5) * 3 : 0);
  return (
    <>
      <group position={p} rotation-y={ry} scale={s}><Kad tex={tex} it={x} h={x.h} op={op} dim={terang + kilat} order={-Math.round(x.jauh * 10)} kabur={kabur} /></group>
      {p[1] < 2.2 ? <group position={[p[0], -p[1], p[2]]} rotation-y={ry} scale={[s, -s, s]}><Kad tex={tex} it={x} h={x.h} op={op} dim={terang} pantul order={-900} kabur={kabur + 1.5} /></group> : null}
    </>
  );
};

const FLANTAI = 'uniform vec3 pusat; uniform float kuat; varying vec2 vUv; varying float vD; varying vec3 vW; void main(){ float r=length((vW.xz-pusat.xz)*vec2(.75,1.)); float g=exp(-r*.62)*kuat; vec3 c=vec3(.008,.017,.038)+vec3(.030,.066,.150)*g; float a=1.-smoothstep(9.,22.,vD); float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5; gl_FragColor=vec4(c+n*.010, a); }';
const VLANTAI = 'varying vec2 vUv; varying float vD; varying vec3 vW; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vec4 m=viewMatrix*w; vD=-m.z; gl_Position=projectionMatrix*m; }';
const Lantai: React.FC<{ kuat: number }> = ({ kuat }) => {
  const u = useMemo(() => ({ pusat: { value: new THREE.Vector3(0, 0, -0.6) }, kuat: { value: 1 } }), []); u.kuat.value = kuat;
  return <mesh rotation-x={-Math.PI / 2} position-y={-0.002} renderOrder={-1000}><planeGeometry args={[80, 80]} /><shaderMaterial uniforms={u} vertexShader={VLANTAI} fragmentShader={FLANTAI} transparent depthWrite={false} /></mesh>;
};

const TANGAN: [number, number, number] = [0.16, 1.3, 0.05];
const LETUP: [number, number, number] = [-0.42, 1.86, -0.4];
const laluan = (t: number): [number, number, number] => {
  const e = t * t * (3 - 2 * t); const a = 0.6 + t * 9.2; const r = 0.13 * Math.sin(Math.PI * clamp(t)) + 0.02;
  return [TANGAN[0] + (LETUP[0] - TANGAN[0]) * e + Math.cos(a) * r, TANGAN[1] + (LETUP[1] - TANGAN[1]) * e, TANGAN[2] + (LETUP[2] - TANGAN[2]) * e + Math.sin(a) * r];
};

/** Video hanya tersedia semasa render. Bingkai ditahan sehingga gambar video tiba DAN adegan dilukis semula. */
const useDinding = (f: number) => {
  const { advance } = useThree(); const tahan = useRef<number | null>(null);
  const render = useRemotionEnvironment().isRendering;
  // eslint-disable-next-line react-hooks/rules-of-hooks -- persekitaran tidak berubah sepanjang hayat komponen
  const video = render ? useOffthreadVideoTexture({ src: staticFile('studio/dinding.mp4') }) : null;
  if (video) video.colorSpace = THREE.NoColorSpace;
  useLayoutEffect(() => {
    if (!render) return undefined;
    const h = delayRender(`Bingkai video ${f}`); tahan.current = h;
    return () => continueRender(h);
  }, [f, render]);
  useLayoutEffect(() => {
    if (!video) return;
    advance(performance.now());
    if (tahan.current !== null) { continueRender(tahan.current); tahan.current = null; }
  }, [video, advance]);
  return video;
};

const Dunia: React.FC<{ tex: Tex; H: number; P: boolean }> = ({ tex, H, P }) => {
  const f = useCurrentFrame();
  const video = useDinding(f);
  const { camera: cam, size } = useThree();
  const k = camera(f, P);
  const c = cam as THREE.PerspectiveCamera; c.fov = k.fov; c.aspect = size.width / size.height; c.position.set(...k.p); c.lookAt(...k.t); c.updateProjectionMatrix(); c.updateMatrixWorld();
  const p1 = useMemo(() => panel1(P), [P]); const p2 = useMemo(() => panel2(P), [P]); const depan = useMemo(corak, []);
  const T = (n: string) => (n === 'dinding' ? video : tex[n]);
  const satu = f < CUT;
  const hidup = satu ? ss(f, 6, 46) : 1; const skrin = satu ? ss(f, 26, 70) : 1;
  // percikan
  const t = (f - SPARK[0]) / (SPARK[1] - SPARK[0]); const nyala = f >= SPARK[0] && f < SPARK[1] ? ss(f, SPARK[0], SPARK[0] + 16) : 0; const lepas = f >= SPARK[1] ? Math.exp(-(f - SPARK[1]) / 16) : 0;
  const kepala = laluan(clamp(t));
  const ekor: Titik[] = [];
  if (!satu && f >= SPARK[0]) {
    for (let i = 0; i < 90; i++) {
      const tt = Math.min(t, 1) - i * 0.0075; const umur = i / 90 + Math.max(0, t - 1) * 1.6; if (tt < 0 || umur > 1) continue;
      const q = laluan(tt); const r = (z: string) => random(`e${Math.round(tt * 400)}${i % 3}${z}`) - 0.5; const j = 0.10 * umur;
      ekor.push({ p: [q[0] + r('x') * j, q[1] + r('y') * j - umur * 0.05, q[2] + r('z') * j], s: 0.03 * (1 - umur) + 0.006, a: (1 - umur) ** 1.4 * (i ? 0.8 : 1.4) });
    }
    if (f >= SPARK[1]) for (let i = 0; i < 160; i++) {
      const r = (z: string) => random(`l${i}${z}`); const umur = (f - SPARK[1]) / (40 + r('u') * 70); if (umur > 1) continue;
      const th = r('a') * 6.283; const ph = Math.acos(2 * r('b') - 1); const d = (0.5 + r('c') * 2.2) * keluar(umur);
      ekor.push({ p: [LETUP[0] + Math.sin(ph) * Math.cos(th) * d, LETUP[1] + Math.cos(ph) * d * 0.8 - umur * umur * 0.25, LETUP[2] + Math.sin(ph) * Math.sin(th) * d * 0.8], s: 0.012 + r('s') * 0.022, a: (1 - umur) * 0.95 });
    }
  }
  const debu: Titik[] = Array.from({ length: 90 }, (_, i) => { const r = (z: string) => random(`d${i}${z}`); return { p: [(r('x') - 0.5) * 7, ((r('y') * 3.4 + f * 0.0011 * (0.4 + r('v'))) % 3.4) + 0.1, (r('z') - 0.6) * 5], s: 0.004 + r('s') * 0.008, a: 0.10 + 0.32 * r('a') * (0.5 + 0.5 * Math.sin(f / 22 + i)) } as Titik; });
  const wA = 1050 * 0.00082; const hA = 1068 * 0.00082; const wB = 880 * 0.00094; const hB = 720 * 0.00094;
  const nafas = Math.sin(f / 26) * 0.0016;
  const emas = nyala * 0.9 + lepas * 1.5;
  return (
    <>
      <ambientLight intensity={0.55} color="#9fb6e8" />
      <directionalLight position={[-2, 4, 3]} intensity={0.9 * hidup} color="#b9ccff" />
      {!satu ? <pointLight position={kepala} intensity={emas * 1.6} color="#ffb84a" distance={3.5} /> : null}
      <Lantai kuat={0.35 + 0.65 * hidup} />
      <Cahaya p={[satu ? -0.35 : 0.35, 1.45, -3.2]} s={[13, 7.4]} warna={[0.075, 0.16, 0.37]} op={0.35 + 0.65 * hidup} order={-950} />
      {(satu ? p1 : p2).map((x) => <Panel3 key={`${satu}${x.id}`} x={x} f={f} tex={T(x.tex)} asal={satu || x.lahir < SPARK[1] - 5 ? undefined : LETUP} terang={satu ? 0.55 + 0.27 * ss(f, 60, 260) : 0.95} kabur={satu ? 2.6 * (1 - ss(f, 90, 300)) : 0} />)}
      {/* watak */}
      {satu ? (
        <group key="depan" position={[-0.45, 1.56 - hA / 2 + nafas, 0]}>
          <Satah tex={tex['watak-depan']} w={wA} h={hA} mul={0.03 + 0.97 * ss(f, 14, 60)} order={2} />
          <Satah tex={tex['watak-depan-biru']} w={wA} h={hA} warna="#6ea0ff" op={0.62 * ss(f, 0, 24)} tambah order={3} z={0.001} />
        </group>
      ) : (
        <group key="tangan" position={[0.45, 1.53 - hB / 2 + nafas, 0]}>
          <Satah tex={tex['watak-tangan']} w={wB} h={hB} order={2} />
          <Satah tex={tex['watak-tangan-biru']} w={wB} h={hB} warna="#6ea0ff" op={0.5} tambah order={3} z={0.001} />
          <Satah tex={tex['watak-tangan-emas']} w={wB} h={hB} warna="#ffb24a" op={clamp(emas)} tambah order={3} z={0.002} />
        </group>
      )}
      <Meja key={satu ? 'satu' : 'dua'} tex={tex} video={video} on={skrin} arah={satu ? 1 : -1} klip={satu ? KLIP.jawi : KLIP.siang} panel={depan} led={satu ? 0.02 + 0.98 * ss(f, 262, 306) : 0.02 + 0.98 * ss(f, 738, 775)} />
      <Butir data={debu} warna={[0.55, 0.68, 1]} H={H} order={20} />
      {ekor.length ? <Butir data={ekor} warna={[1, 0.62, 0.18]} H={H} order={22} /> : null}
      <Cahaya p={kepala} s={[0.75, 0.75]} warna={[1, 0.62, 0.22]} op={nyala * 0.85} order={21} tembus />
      <Cahaya p={kepala} s={[2.6, 0.3]} warna={[1, 0.7, 0.3]} op={nyala * 0.7} garis order={21} tembus />
      <Cahaya p={LETUP} s={[5 + (1 - lepas) * 3, 5 + (1 - lepas) * 3]} warna={[1, 0.66, 0.26]} op={lepas * 0.9} order={23} tembus />
      <Cahaya p={LETUP} s={[9, 0.7]} warna={[1, 0.78, 0.42]} op={lepas * 1.1} garis order={23} tembus />
    </>
  );
};

export const Studio2027: React.FC = () => {
  const f = useCurrentFrame(); const { width: W, height: H } = useVideoConfig(); const P = H > W;
  const [tex, setTex] = useState<Tex | null>(null);
  const [h] = useState(() => delayRender('Memuatkan tekstur studio'));
  useLayoutEffect(() => { muatkan().then((t) => { setTex(t); continueRender(h); }).catch(cancelRender); }, [h]);
  const masuk = ss(f, 0, 14); const tutup = 1 - ss(f, DUR - 14, DUR - 1);
  const kilat = f >= CUT ? Math.exp(-(f - CUT) / 3.2) : 0;
  return (
    <AbsoluteFill style={{ background: '#01040a' }}>
      <AbsoluteFill style={{ opacity: masuk * tutup, background: '#02050d' }}>
        {tex ? (
          <ThreeCanvas width={W} height={H} flat gl={{ antialias: true, alpha: true }} camera={{ fov: 30, near: 0.1, far: 80, position: [0, 1.3, 4] }}>
            <Dunia tex={tex} H={H} P={P} />
          </ThreeCanvas>
        ) : null}
        <AbsoluteFill style={{ background: 'radial-gradient(75% 75% at 50% 46%, transparent 55%, rgba(0,2,8,.62) 100%)' }} />
        <Teks f={f} P={P} />
        <AbsoluteFill style={{ background: '#cfe0ff', opacity: kilat * 0.5 }} />
      </AbsoluteFill>
      <Audio src={staticFile('audio/studio.mp3')} />
    </AbsoluteFill>
  );
};
