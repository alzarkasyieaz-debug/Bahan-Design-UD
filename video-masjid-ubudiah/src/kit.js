// Kit seni bina: pengumpul geometri + bentuk Indo-Saracenic
import * as THREE from 'three'; import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const M4=THREE.Matrix4, V2=THREE.Vector2;
export const mat4=(x=0,y=0,z=0,ry=0,sx=1,sy=sx,sz=sx,rx=0,rz=0)=>new M4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
export class Kumpul{ constructor(){this.b={}} add(k,g,m,inst=[null]){ for(const i of inst){ let q=g.index?g.toNonIndexed():g.clone(); for(const a of Object.keys(q.attributes)) if(!['position','normal'].includes(a)) q.deleteAttribute(a); if(i)q.applyMatrix4(i); if(m)q.applyMatrix4(m); (this.b[k]??=[]).push(q)} return this; }
  mesh(mats){ const G=new THREE.Group(); for(const k in this.b){ const g=mergeGeometries(this.b[k]); const m=new THREE.Mesh(g,mats[k]); if(!mats[k])throw Error('bahan '+k); m.castShadow=!mats[k].userData.tiadaBayang; m.receiveShadow=true; m.name=k; G.add(m); } return G; } }
export const kotak=(w,h,d)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(0,h/2,0);return g};
export const oktagon=(ap,h,ap2=ap,open=false)=>{const c=Math.cos(Math.PI/8);const g=new THREE.CylinderGeometry(ap2/c,ap/c,h,8,1,open);g.rotateY(Math.PI/8);g.translate(0,h/2,0);const q=g.toNonIndexed();q.computeVertexNormals();return q}; // sisi rata menghadap +z
export const silinder=(r1,r2,h,n=16)=>{const g=new THREE.CylinderGeometry(r2,r1,h,n);g.translate(0,h/2,0);return g};
export const larik=(pts,n=32)=>new THREE.LatheGeometry(pts.map(p=>new V2(p[0],p[1])),n);
// kubah bawang: r = jejari tapak, bulge = gelembung, H = tinggi ke puncak
export function kubah(r,H,bulge=1.12,n=40,seg=36){ const c=new THREE.CatmullRomCurve3([[.86,0],[.985,.10],[1,.235],[.955,.37],[.82,.52],[.60,.665],[.37,.785],[.185,.885],[.07,.96],[.018,1]].map(p=>new THREE.Vector3(p[0]*r*bulge,p[1]*H,0)),false,'centripetal'); return larik(c.getPoints(seg).map(p=>[Math.max(p.x,.001),p.y]),n); }
export const mahkota=(s=1)=>larik([[.05,0],[.34,.05],[.16,.22],[.10,.42],[.30,.62],[.36,.82],[.26,1.02],[.09,1.16],[.07,1.5],[.17,1.62],[.18,1.76],[.07,1.9],[.045,2.5],[.004,3.2]].map(p=>[p[0]*s,p[1]*s]),14);
// gerbang ladam berpuncak: laluan dari tapak kiri ke tapak kanan
export function garisGerbang(w,hs,{ladam=.10,puncak=.62,n=14,kunci=0}={}){ const a=w/2,P=[[-a,0],[-a,kunci?hs+w*.10-Math.sin(kunci)*a*(1+ladam)-.02:hs-w*.16]]; const R=a*(1+ladam); const L=[]; for(let i=0;i<=n;i++){const u=i/n; const th=kunci?-kunci+u*(kunci+Math.PI/2):(-.32+u*(.32+1))*Math.PI/2; let x=-Math.cos(kunci?th:Math.max(th,-.5))*R, y=Math.sin(th)*R*(1+puncak*.32*u*u); if(u>.72){const k=(u-.72)/.28;y+=k*k*a*puncak*.34} L.push([x,hs+y+w*.10])} L[L.length-1][0]=0; P.push(...L); const Rr=L.slice(0,-1).reverse().map(p=>[-p[0],p[1]]); return [...P,...Rr,[a,hs-w*.16],[a,0]]; }
export function dindingGerbang(W,H,d,bays){ const s=new THREE.Shape([new V2(-W/2,0),new V2(W/2,0),new V2(W/2,H),new V2(-W/2,H)]); // lubang dimulakan sedikit di atas lantai -> potong dari bawah
  const s2=new THREE.Shape(); s2.moveTo(-W/2,0); const B=[...bays].sort((a,b)=>a.x-b.x); for(const b of B){ if(b.y0>0)continue; const L=garisGerbang(b.w,b.hs,b); L.forEach(p=>s2.lineTo(b.x+p[0],p[1])) } s2.lineTo(W/2,0);s2.lineTo(W/2,H);s2.lineTo(-W/2,H); for(const b of B){ if(!(b.y0>0))continue; const L=garisGerbang(b.w,b.hs,b).map(p=>new V2(b.x+p[0],b.y0+p[1])); s2.holes.push(new THREE.Path(L)) } const g=new THREE.ExtrudeGeometry(s2,{depth:d,bevelEnabled:false,curveSegments:8}); g.translate(0,0,-d); return g; } // muka luar pada z=0
// bingkai gerbang bervoussoir berselang-seli
export function voussoir(w,hs,opt,tb=.32,td=.14){ const L=garisGerbang(w,hs,opt).slice(1,-1); const A=[],B=[]; for(let i=0;i<L.length-1;i++){ const p=L[i],q=L[i+1]; const dx=q[0]-p[0],dy=q[1]-p[1],l=Math.hypot(dx,dy); if(l<1e-3)continue; const g=new THREE.BoxGeometry(l*1.04,tb,td); g.translate(0,tb/2,td/2); g.rotateZ(Math.atan2(dy,dx)); g.translate((p[0]+q[0])/2+opt.x,(p[1]+q[1])/2+(opt.y0||0),0); (i%2?A:B).push(g) } return [mergeGeometries(A),mergeGeometries(B)]; }
export const merlon=(w,h,d)=>{const s=new THREE.Shape();s.moveTo(-w/2,0);s.lineTo(w/2,0);s.lineTo(w/2,h*.45);s.quadraticCurveTo(w*.46,h*.72,0,h);s.quadraticCurveTo(-w*.46,h*.72,-w/2,h*.45);const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.translate(0,0,-d/2);return g};
export const cincin=(n,f)=>Array.from({length:n},(_,i)=>f(i/n*Math.PI*2,i));
export const PI=Math.PI;
// ---- bentuk khusus Masjid Ubudiah (ditala daripada foto rujukan)
// Profil kubah diukur daripada lima foto rujukan (kamera diselesaikan dengan menara 38.4 m dan garis pusat kubah 18.3 m); meter, y dari paras tanah masjid
const licin=(P,n,seg)=>{const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal');return larik(c.getPoints(seg).map(p=>[Math.max(p.x,.001),p.y]),n)};
const tegas=(P,n)=>{const g=larik(P,n).toNonIndexed();g.computeVertexNormals();return g}; // tepi kolar kekal tajam
const PU=[[7.02,16.1],[7.18,17],[7.49,18],[7.91,19],[8.35,20],[8.75,21],[9.03,22],[9.15,23.2],[9.12,24],[8.98,25],[8.72,26],[8.34,27],[7.80,28],[7.08,29],[6.10,30],[5.43,30.55],[4.69,31.02],[3.85,31.44],[2.95,31.80],[2.10,32.13],[1.55,32.55],[1.24,33.15],[1.07,33.8],[.95,34.42],[.84,34.9],[.74,35.4]];
export const kubahUtama=(n=192)=>licin(PU,n,150);
export const puncakUtama=()=>larik([[.70,35.30],[.77,35.32],[.77,35.46],[.70,35.8],[.62,36.3],[.50,36.9],[.40,37.4],[.40,37.95],[.57,38.05],[.58,38.35],[.50,38.5],[.44,39.0],[.34,40.4],[.22,42.0],[.20,42.35],[.27,42.4],[.27,42.6],[.05,42.7]],28);
// kubah anjung: hampir separuh sfera, leher cekung berusuk, dua kolar bertingkat, tiang puncak langsing (tapak pada y=6.3, jejari 4.59)
const PA=[[4.18,6.1],[4.36,6.6],[4.53,7.2],[4.59,7.8],[4.55,8.5],[4.38,9.3],[4.08,10.1],[3.64,10.85],[3.06,11.5],[2.40,12.05],[1.78,12.5],[1.34,12.9],[1.04,13.3],[.86,13.65],[.74,14.0]];
export const kubahAnjung=(n=120)=>licin(PA,n,100);
export const puncakAnjung=()=>tegas([[.70,13.98],[.80,14.0],[.80,14.12],[.71,14.76],[.57,14.78],[.51,15.33],[.30,15.36],[.26,16.0],[.19,17.9],[.11,20.0],[.02,20.1]],28);
// kubah sederhana licin: tiga suku sfera, cakera bibir, leher cekung, gelang berkembar, tombak. R=1, y=0 di tengah sfera
export const kubahSederhana=(R,n=64)=>{const P=[];for(let i=0;i<=40;i++){const a=-.56+i/40*(.56+1.02);P.push([Math.cos(a),Math.sin(a)])} return larik([...P,[.545,.855],[.56,.885],[.545,.915],[.44,.945],[.32,1.02],[.22,1.14],[.175,1.24],[.17,1.27],[.215,1.29],[.215,1.33],[.15,1.36],[.145,1.40],[.19,1.42],[.19,1.46],[.10,1.50],[.095,1.62],[.13,1.64],[.13,1.68],[.085,1.71],[.075,1.9],[.045,2.4],[.012,2.82]].map(p=>[p[0]*R,p[1]*R]),n)};
// kubah bawang pavilion wuduk: paling lebar di bawah, cekung ke hujung. R=1, y=0 di tapak
export const kubahBawang=(R,n=72)=>licin([[.80,0],[.93,.16],[1,.38],[.985,.60],[.90,.82],[.74,1.02],[.53,1.19],[.33,1.33],[.18,1.46],[.09,1.60],[.055,1.78],[.03,2.05],[.008,2.35]].map(p=>[p[0]*R,p[1]*R]),n,70);
// kubah menara: jejari 1.49 m, puncak kubah 36.3 m, hujung 38.4 m
export const kubahMenara=(n=40)=>licin([[1.40,33.5],[1.47,33.9],[1.49,34.25],[1.46,34.72],[1.34,35.25],[1.07,35.78],[.68,36.14],[.30,36.31],[.13,36.36]],n,46);
export const pakuMenara=()=>larik([[.17,36.3],[.11,36.5],[.12,36.6],[.23,36.68],[.23,36.80],[.13,36.90],[.15,36.98],[.10,37.2],[.05,37.8],[.008,38.4]],14);
export const buah=(s=1)=>larik([[.70,0],[.72,.05],[.62,.22],[.61,.27],[.70,.42],[.76,.66],[.72,.90],[.56,1.10],[.35,1.24],[.24,1.40],[.21,1.55],[.33,1.60],[.33,1.69],[.18,1.76],[.15,1.90],[.26,1.95],[.25,2.03],[.11,2.10],[.10,2.25],[.06,2.8],[.012,3.4]].map(p=>[p[0]*s,p[1]*s]),16);
export const trifoil=(w,h,d)=>{const s=new THREE.Shape(),P=[[-.30,0],[-.22,.20],[-.47,.30],[-.52,.46],[-.38,.58],[-.18,.52],[-.24,.72],[-.10,.90],[0,1.06]];const L=[...P,...P.slice(0,-1).reverse().map(p=>[-p[0],p[1]])];L.forEach((p,i)=>i?s.lineTo(p[0]*w,p[1]*h):s.moveTo(p[0]*w,p[1]*h));const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.translate(0,0,-d/2);return g};
export const kurungan=(L,H,d,n=4)=>{const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(L,0);s.lineTo(L,-H*.10);for(let i=0;i<n;i++){const x0=L*(1-i/n),x1=L*(1-(i+1)/n),y0=-H*(.10+.90*Math.pow(i/n,1.15)),y1=-H*(.10+.90*Math.pow((i+1)/n,1.15));s.quadraticCurveTo(x0-(x0-x1)*.05,y1+(y0-y1)*.0,x1,y1)}s.lineTo(0,0);const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false,curveSegments:5});g.translate(0,0,-d/2);g.rotateY(-Math.PI/2);return g}; // menghala +z
// panel marmar di atas gerbang (dari ys ke yt), berlubang mengikut lengkung
export const panelGerbang=(W,ys,yt,d,w,hs,opt={})=>{const L=garisGerbang(w,hs,opt).filter(p=>p[1]>ys);const s=new THREE.Shape();s.moveTo(-W/2,ys);L.forEach(p=>s.lineTo(p[0],p[1]));s.lineTo(W/2,ys);s.lineTo(W/2,yt);s.lineTo(-W/2,yt);const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});return g};
