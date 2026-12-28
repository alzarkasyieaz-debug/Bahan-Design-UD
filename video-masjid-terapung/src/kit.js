// Kit seni bina: pengumpul geometri + bentuk khusus Masjid Tengku Tengah Zaharah (gerbang berpundak, tingkap celah, dinding bersudut serong, dek berbibir, kubah tirus)
import * as THREE from 'three'; import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const M4=THREE.Matrix4, V2=THREE.Vector2; export const PI=Math.PI;
export const mat4=(x=0,y=0,z=0,ry=0,sx=1,sy=sx,sz=sx,rx=0,rz=0)=>new M4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
export class Kumpul{ constructor(){this.b={}} add(k,g,m){ let q=g.index?g.toNonIndexed():g.clone(); for(const a of Object.keys(q.attributes)) if(!['position','normal'].includes(a)) q.deleteAttribute(a); if(m)q.applyMatrix4(m); (this.b[k]??=[]).push(q); return this; }
  mesh(mats){ const G=new THREE.Group(); for(const k in this.b){ const g=mergeGeometries(this.b[k]); if(!mats[k])throw Error('bahan '+k); const m=new THREE.Mesh(g,mats[k]); m.castShadow=!mats[k].userData.tiadaBayang; m.receiveShadow=true; m.name=k; G.add(m); } return G; } }
export const kotak=(w,h,d)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(0,h/2,0);return g};
export const oktagon=(ap,h,ap2=ap,open=false)=>{const c=Math.cos(PI/8);const g=new THREE.CylinderGeometry(ap2/c,ap/c,h,8,1,open);g.rotateY(PI/8);g.translate(0,h/2,0);const q=g.toNonIndexed();q.computeVertexNormals();return q};
export const silinder=(r1,r2,h,n=16)=>{const g=new THREE.CylinderGeometry(r2,r1,h,n);g.translate(0,h/2,0);return g};
export const larik=(pts,n=32)=>new THREE.LatheGeometry(pts.map(p=>new V2(p[0],p[1])),n);
export const licin=(P,n=32,seg=40)=>{const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal');return larik(c.getPoints(seg).map(p=>[Math.max(p.x,.001),p.y]),n)};
export const satah=(w,h)=>{const g=new THREE.PlaneGeometry(w,h);g.translate(0,h/2,0);return g};
// ---- garis bukaan: senarai titik dari tapak kiri, naik, lengkung, turun ke tapak kanan
export const lSegi=(x,w,y0,y1)=>[[x-w/2,y0],[x-w/2,y1],[x+w/2,y1],[x+w/2,y0]];
export const lBulat=(x,w,y0,ys,f=1,n=22)=>{const a=w/2,L=[[x-a,y0],[x-a,ys]];for(let i=1;i<n;i++){const t=PI-i/n*PI;L.push([x+a*Math.cos(t),ys+a*f*Math.sin(t)])}L.push([x+a,ys],[x+a,y0]);return L};
export const lSegmen=(x,w,y0,ys,h,n=22)=>{const a=w/2,R=(a*a+h*h)/(2*h),t0=Math.asin(a/R),L=[[x-a,y0],[x-a,ys]];for(let i=1;i<n;i++){const t=-t0+2*t0*i/n;L.push([x+R*Math.sin(t),ys+R*Math.cos(t)-(R-h)])}L.push([x+a,ys],[x+a,y0]);return L};
const lengkungSisi=(x,w,y0,ys,f,n)=>{const a=w/2,A=[[x-a,y0]],B=[];for(let i=0;i<=n;i++){const [u,v]=f(i/n);A.push([x-a*(1-u),ys+v]);if(i<n)B.unshift([x+a*(1-u),ys+v])}return [...A,...B,[x+a,y0]]};
export const lTuju=(x,w,y0,ys,h,n=11)=>{const a=w/2,R=(h*h+a*a)/(2*a),m=Math.asin(Math.min(1,h/R));return lengkungSisi(x,w,y0,ys,t=>[R*(1-Math.cos(m*t))/a,R*Math.sin(m*t)],n)}; // gerbang tirus tingkat dua menara
export const lOgee=(x,w,y0,ys,h,n=16)=>lengkungSisi(x,w,y0,ys,t=>{const b=(p0,p1,p2,p3)=>{const q=1-t;return q*q*q*p0+3*q*q*t*p1+3*q*t*t*p2+t*t*t*p3};return[b(0,-.09,.90,1),b(0,.90,.60,1)*h]},n);
const jalurLuar=(L,tb)=>{const N=L.length,O=[];for(let i=0;i<N;i++){const a=L[Math.max(0,i-1)],p=L[i],b=L[Math.min(N-1,i+1)];const n1=[-(p[1]-a[1]),p[0]-a[0]],n2=[-(b[1]-p[1]),b[0]-p[0]];const u=n=>{const l=Math.hypot(...n);return l<1e-6?null:[n[0]/l,n[1]/l]};const A=u(n1)||u(n2),B=u(n2)||u(n1);let m=[A[0]+B[0],A[1]+B[1]];const l=Math.hypot(...m)||1;m=[m[0]/l,m[1]/l];const k=Math.min(1/Math.max(m[0]*A[0]+m[1]*A[1],.35),1.9);O.push([p[0]+m[0]*tb*k,p[1]+m[1]*tb*k])}return O};
const keBentuk=P=>{const s=new THREE.Shape();P.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));s.closePath();return s};
const timbul=(s,d)=>new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false,curveSegments:1});
export const bingkai=(L,tb,td,ya=-1e9)=>{const Q=L.filter(p=>p[1]>=ya-1e-4).filter((p,i,a)=>!i||Math.hypot(p[0]-a[i-1][0],p[1]-a[i-1][1])>1e-3),O=jalurLuar(Q,tb);return timbul(keBentuk([...Q,...O.reverse()]),td)}; // jalur di luar garis bukaan, menonjol td
export const isi=(L,z=0)=>{const g=new THREE.ShapeGeometry(keBentuk(L),1);g.translate(0,0,z);return g};
export const dinding=(u0,u1,y0,y1,d,lub=[])=>{const s=keBentuk([[u0,y0],[u1,y0],[u1,y1],[u0,y1]]);for(const L of lub)s.holes.push(new THREE.Path(L.map(p=>new V2(p[0],Math.max(p[1],y0+.001)))));const g=timbul(s,d);g.translate(0,0,-d);return g}; // muka luar pada z=0
export const segitiga=(w,h,d)=>timbul(keBentuk([[-w/2,0],[w/2,0],[0,h]]),d);
export const poli=(P,d)=>timbul(keBentuk(P),d);
// ---- khusus Masjid Terapung. Pelan ditulis sebagai (u,v): u menjauhi kiblat, v ke utara timur laut; ruang model x=u, z=-v
export const tembok=(A,B,y=0,z=0)=>{const dx=B[0]-A[0],dz=A[1]-B[1],L=Math.hypot(dx,dz);const m=mat4((A[0]+B[0])/2,y,-(A[1]+B[1])/2,Math.atan2(-dz,dx));m.L=L;if(z)m.multiply(mat4(0,0,z));m.L=L;return m}; // paksi x sepanjang A->B, +z keluar (poligon lawan arah jam)
export const lPundak=(x,w,y0,ys,yt,w2=w*.66)=>{ // gerbang berpundak: jenang lebar, dua lekuk kecil, kepala tirus
  const a=w/2,b=w2/2,s=(a-b)/2,R=[[a,y0],[a,ys]];for(let i=0;i<2;i++){const cy=ys+i*s*1.12;for(let j=0;j<=5;j++){const t=j/5*PI/2;R.push([a-(i+1)*s+s*Math.cos(t),cy+s*Math.sin(t)])}}
  const yb=ys+2*s*1.12,H=yt-yb;for(let j=1;j<=12;j++){const t=j/12,q=1-t;R.push([q*q*q*b+3*q*q*t*b*1.06+3*q*t*t*b*.56,yb+(3*q*q*t*.50+3*q*t*t*.82+t*t*t)*H])}
  const o=[];for(const p of R)if(!o.length||Math.hypot(p[0]-o.at(-1)[0],p[1]-o.at(-1)[1])>1e-3)o.push(p);return [...o.map(p=>[x-p[0],p[1]]),...o.slice(0,-1).reverse().map(p=>[x+p[0],p[1]])]};
export const lCelah=(x,w,y0,y1)=>{const a=w/2;return[[x-a,y0],[x-a,y1-w*.95],[x-a*.72,y1-w*.42],[x,y1],[x+a*.72,y1-w*.42],[x+a,y1-w*.95],[x+a,y0]]};
export const dindingSerong=(L,y0,y1,d,lub=[],c=.4,c2=c)=>{const s=keBentuk([[-L/2,y0],[L/2,y0],[L/2,y1-c2],[L/2-c2,y1],[-L/2+c,y1],[-L/2,y1-c]].filter((p,i,a)=>!i||Math.hypot(p[0]-a[i-1][0],p[1]-a[i-1][1])>1e-4));for(const l of lub)s.holes.push(new THREE.Path(l.map(p=>new V2(p[0],Math.max(p[1],y0+.002)))));const g=timbul(s,d);g.translate(0,0,-d);return g};
export const pelat=(P,y0,y1,H=[])=>{const s=keBentuk(P);for(const h of H)s.holes.push(new THREE.Path(h.map(p=>new V2(p[0],p[1]))));const g=timbul(s,y1-y0);g.rotateX(-PI/2);g.translate(0,y0,0);return g}; // plat mendatar daripada pelan (u,v)
export const luas=(P,d)=>{const n=P.length;return P.map((p,i)=>{const a=P[(i+n-1)%n],b=P[(i+1)%n];const u=(q,r)=>{const l=Math.hypot(r[0]-q[0],r[1]-q[1])||1;return[(r[1]-q[1])/l,-(r[0]-q[0])/l]};const A=u(a,p),B=u(p,b);let m=[A[0]+B[0],A[1]+B[1]];const l=Math.hypot(...m)||1;m=[m[0]/l,m[1]/l];const k=Math.min(1/Math.max(m[0]*A[0]+m[1]*A[1],.4),2);return[p[0]+m[0]*d*k,p[1]+m[1]*d*k]})}; // poligon lawan arah jam dikembangkan d meter
export const PKUBAH=[[1.02,0],[1.0,.05],[.992,.2],[.985,.33],[.962,.41],[.915,.485],[.855,.555],[.79,.622],[.715,.688],[.625,.745],[.52,.796],[.40,.846],[.27,.893],[.145,.942],[.06,.977],[.001,1]]; // disurih daripada foto (kubah utama)
export const PKECIL=[[1.0,0],[1.012,.1],[1.0,.24],[.955,.40],[.875,.54],[.755,.665],[.60,.775],[.42,.868],[.235,.94],[.09,.982],[.001,1]];
export const kubahLicin=(P,R,H,n=72)=>licin(P.map(p=>[p[0]*R,p[1]*H]),n,44);
export const cincin=(R,r,n=28,m=8)=>new THREE.TorusGeometry(R,r,m,n);
