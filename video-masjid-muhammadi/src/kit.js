// Kit seni bina: pengumpul geometri + bentuk khusus Masjid Muhammadi (gerbang bulat, gerbang tirus, ogee, kornis bergigi, langkan, kubah lapan segi berusuk)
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
export const pinggul=(hx,z0,z1,y0,y1,r0,r1)=>{ // bumbung limas: cucur ±hx, z0..z1 (belakang..depan), rabung r0..r1 pada y1
  const a=[-hx,y0,z0],b=[hx,y0,z0],c=[hx,y0,z1],e=[-hx,y0,z1],p=[0,y1,r0],q=[0,y1,r1];const P=[];const T=(...v)=>v.forEach(x=>P.push(...x));T(e,c,q);T(c,b,p);T(c,p,q);T(b,a,p);T(a,e,q);T(a,q,p);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.computeVertexNormals();return g};
// kubah lapan segi berusuk: profil [apotem,y]; keratan = lapan segi (sudut dilembutkan) + rusuk halus
export function kubahLapan(P,{rusuk=24,tr=.035,lapan=.8,n=192,seg=46}={}){ const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal').getPoints(seg); const pos=[],I=[]; for(let j=0;j<=seg;j++)for(let i=0;i<=n;i++){const t=i/n*2*PI,q=((t%(PI/4))+PI/4)%(PI/4)-PI/8,ok=Math.cos(PI/8)/Math.cos(Math.abs(q)-PI/8+0)||1; const u=((t+PI/8)%(PI/4)+PI/4)%(PI/4)-PI/8; const k=1+lapan*(1/Math.cos(u)-1); const w=Math.abs(((t+PI/8)/(2*PI)*rusuk+.5)%1-.5)*2*PI/rusuk*c[j].x; const b=tr*Math.max(0,1-w/.075)*Math.min(1,c[j].x/.35); const r=c[j].x*k+b; pos.push(Math.sin(t)*r,c[j].y,Math.cos(t)*r); if(j<seg&&i<n){const a=j*(n+1)+i;I.push(a,a+1,a+n+1,a+1,a+n+2,a+n+1)}} const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(I);g.computeVertexNormals();return g; }
export const cincin=(R,r,n=28,m=8)=>new THREE.TorusGeometry(R,r,m,n);
