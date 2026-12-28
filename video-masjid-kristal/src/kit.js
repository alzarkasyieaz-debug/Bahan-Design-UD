// Kit seni bina: pengumpul geometri + bentuk khusus Masjid Kristal (panel kaca bersegi pada kubah dan menara, gerbang ogee, tembok berukir berduri)
import * as THREE from 'three'; import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const M4=THREE.Matrix4, V2=THREE.Vector2; export const PI=Math.PI;
export const mat4=(x=0,y=0,z=0,ry=0,sx=1,sy=sx,sz=sx,rx=0,rz=0)=>new M4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
export class Kumpul{ constructor(){this.b={}} add(k,g,m){ let q=g.index?g.toNonIndexed():g.clone(); for(const a of Object.keys(q.attributes)) if(!['position','normal','aU','aS'].includes(a)) q.deleteAttribute(a); if(m)q.applyMatrix4(m); (this.b[k]??=[]).push(q); return this; }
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
export const lLancip=(x,w,y0,ys,h,cx=.10,cy=.62,n=14)=>lengkungSisi(x,w,y0,ys,t=>[2*t*(1-t)*cx+t*t,(2*t*(1-t)*cy+t*t)*h],n); // gerbang lancip: sisi hampir lurus ke puncak tajam
export const lOgee=(x,w,y0,ys,h,n=16)=>lengkungSisi(x,w,y0,ys,t=>{const b=(p0,p1,p2,p3)=>{const q=1-t;return q*q*q*p0+3*q*q*t*p1+3*q*t*t*p2+t*t*t*p3};return[b(0,-.09,.90,1),b(0,.90,.60,1)*h]},n);
const jalurLuar=(L,tb)=>{const N=L.length,O=[];for(let i=0;i<N;i++){const a=L[Math.max(0,i-1)],p=L[i],b=L[Math.min(N-1,i+1)];const n1=[-(p[1]-a[1]),p[0]-a[0]],n2=[-(b[1]-p[1]),b[0]-p[0]];const u=n=>{const l=Math.hypot(...n);return l<1e-6?null:[n[0]/l,n[1]/l]};const A=u(n1)||u(n2),B=u(n2)||u(n1);let m=[A[0]+B[0],A[1]+B[1]];const l=Math.hypot(...m)||1;m=[m[0]/l,m[1]/l];const k=Math.min(1/Math.max(m[0]*A[0]+m[1]*A[1],.35),1.9);O.push([p[0]+m[0]*tb*k,p[1]+m[1]*tb*k])}return O};
const keBentuk=P=>{const s=new THREE.Shape();P.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));s.closePath();return s};
const timbul=(s,d)=>new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false,curveSegments:1});
export const bingkai=(L,tb,td,ya=-1e9)=>{const Q=L.filter(p=>p[1]>=ya-1e-4).filter((p,i,a)=>!i||Math.hypot(p[0]-a[i-1][0],p[1]-a[i-1][1])>1e-3),O=jalurLuar(Q,tb);return timbul(keBentuk([...Q,...O.reverse()]),td)}; // jalur di luar garis bukaan, menonjol td
export const isi=(L,z=0)=>{const g=new THREE.ShapeGeometry(keBentuk(L),1);g.translate(0,0,z);return g};
export const dinding=(u0,u1,y0,y1,d,lub=[])=>{const s=keBentuk([[u0,y0],[u1,y0],[u1,y1],[u0,y1]]);for(const L of lub)s.holes.push(new THREE.Path(L.map(p=>new V2(p[0],Math.max(p[1],y0+.001)))));const g=timbul(s,d);g.translate(0,0,-d);return g}; // muka luar pada z=0
export const segitiga=(w,h,d)=>timbul(keBentuk([[-w/2,0],[w/2,0],[0,h]]),d);
export const poli=(P,d)=>timbul(keBentuk(P),d);
// ---- khusus Masjid Kristal. Pelan ditulis sebagai (u,v): u menjauhi kiblat, v ke sungai (utara timur laut); ruang model x=u, z=-v
export const tembok=(A,B,y=0,z=0)=>{const dx=B[0]-A[0],dz=A[1]-B[1],L=Math.hypot(dx,dz);const m=mat4((A[0]+B[0])/2,y,-(A[1]+B[1])/2,Math.atan2(-dz,dx));m.L=L;if(z)m.multiply(mat4(0,0,z));m.L=L;return m}; // paksi x sepanjang A->B, +z keluar (poligon lawan arah jam)
export const pelat=(P,y0,y1,H=[])=>{const s=keBentuk(P);for(const h of H)s.holes.push(new THREE.Path(h.map(p=>new V2(p[0],p[1]))));const g=timbul(s,y1-y0);g.rotateX(-PI/2);g.translate(0,y0,0);return g}; // plat mendatar daripada pelan (u,v)
export const luas=(P,d)=>{const n=P.length;return P.map((p,i)=>{const a=P[(i+n-1)%n],b=P[(i+1)%n];const u=(q,r)=>{const l=Math.hypot(r[0]-q[0],r[1]-q[1])||1;return[(r[1]-q[1])/l,-(r[0]-q[0])/l]};const A=u(a,p),B=u(p,b);let m=[A[0]+B[0],A[1]+B[1]];const l=Math.hypot(...m)||1;m=[m[0]/l,m[1]/l];const k=Math.min(1/Math.max(m[0]*A[0]+m[1]*A[1],.4),2);return[p[0]+m[0]*d*k,p[1]+m[1]*d*k]})}; // poligon lawan arah jam dikembangkan d meter
// Panel kaca: setiap panel membawa aU=(u,v,lebar,tinggi) untuk garis kerangka dan aS=(benih, jenis, id) untuk warna dan cahaya
let BENIH=1; export const benih=()=>BENIH++;
export class Panel{ constructor(jenis,id=0){this.p=[];this.n=[];this.u=[];this.s=[];this.j=jenis;this.id=id}
  tri(P,N,Uq,sd,id=this.id){for(let i=0;i<3;i++){this.p.push(...P[i]);this.n.push(...N[i]);this.u.push(...Uq[i]);this.s.push(sd,this.j,id)}}
  empat(A,B,C,D,{N,U=[-1,1],V=[-1,1],w,h,sd=benih(),id}={}){ const s=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],l=a=>Math.hypot(...a),x=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]; let n=x(s(B,A),s(D,A)); if(l(n)<1e-7)n=x(s(C,D),s(D,A)); const q=l(n)||1; n=n.map(v=>v/q); N=N||[n,n,n,n]; const wb=w??l(s(B,A)),wt=w??l(s(C,D)),hh=h??(l(s(D,A))+l(s(C,B)))/2; const E=[[U[0],V[0],wb,hh],[U[1],V[0],wb,hh],[U[1],V[1],wt,hh],[U[0],V[1],wt,hh]]; this.tri([A,B,C],[N[0],N[1],N[2]],[E[0],E[1],E[2]],sd,id); this.tri([A,C,D],[N[0],N[2],N[3]],[E[0],E[2],E[3]],sd,id); }
  geo(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(this.p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(this.n,3));g.setAttribute('aU',new THREE.Float32BufferAttribute(this.u,4));g.setAttribute('aS',new THREE.Float32BufferAttribute(this.s,3));return g} }
const R3=(a,r,y)=>[Math.sin(a)*r,y,Math.cos(a)*r];
// permukaan putaran bersegi n (panel rata), P=[[jejari,aras]...] dari bawah ke atas
export const putarSegi=(P,n,jenis,{rot=0,id=0,lajur=false}={})=>{const g=new Panel(jenis,id);for(let j=0;j<P.length-1;j++)for(let i=0;i<n;i++){const a=(i/n)*2*PI+rot,b=((i+1)/n)*2*PI+rot;g.empat(R3(a,...P[j]),R3(b,...P[j]),R3(b,...P[j+1]),R3(a,...P[j+1]),{id:lajur?id*37+i:id})}return g.geo()};
// kubah kecil berusuk: licin, setiap juring menggelembung sedikit; rusuk pada sempadan juring
export const putarRusuk=(P,n,jenis,{id=0,sub=3,gembung=.05}={})=>{const g=new Panel(jenis,id),m=P.length;const nr=P.map((p,i)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(m-1,i+1)];const l=Math.hypot(b[1]-a[1],b[0]-a[0])||1;return[(b[1]-a[1])/l,-(b[0]-a[0])/l]}); const T=(i,q)=>{const a=(i+q)/n*2*PI,c=(i+.5)/n*2*PI;return{a,am:c+(a-c)*1.9,f:1+gembung*(1-Math.pow(2*q-1,2))-gembung*.5}};
  for(let j=0;j<m-1;j++)for(let i=0;i<n;i++){const sd=i*1.37+id;for(let k=0;k<sub;k++){const p=T(i,k/sub),q=T(i,(k+1)/sub);const V=(t,J)=>R3(t.a,P[J][0]*t.f,P[J][1]),N=(t,J)=>[Math.sin(t.am)*nr[J][0],nr[J][1],Math.cos(t.am)*nr[J][0]];const w=2*P[j][0]*Math.sin(PI/n),wt=2*P[j+1][0]*Math.sin(PI/n);const A=V(p,j),B=V(q,j),C=V(q,j+1),D=V(p,j+1);const u0=2*k/sub-1,u1=2*(k+1)/sub-1,v0=2*j/(m-1)-1,v1=2*(j+1)/(m-1)-1;const E=[[u0,v0,w,9],[u1,v0,w,9],[u1,v1,wt,9],[u0,v1,wt,9]],Nn=[N(p,j),N(q,j),N(q,j+1),N(p,j+1)];g.tri([A,B,C],[Nn[0],Nn[1],Nn[2]],[E[0],E[1],E[2]],sd);g.tri([A,C,D],[Nn[0],Nn[2],Nn[3]],[E[0],E[2],E[3]],sd)}}return g.geo()};
// dinding kaca rata pada satah z=0: petak nx x ny
export const kacaRata=(x0,x1,y0,y1,nx,ny,jenis,id=0,z=0)=>{const g=new Panel(jenis,id);for(let i=0;i<nx;i++)for(let j=0;j<ny;j++){const a=x0+(x1-x0)*i/nx,b=x0+(x1-x0)*(i+1)/nx,c=y0+(y1-y0)*j/ny,d=y0+(y1-y0)*(j+1)/ny;g.empat([a,c,z],[b,c,z],[b,d,z],[a,d,z])}return g.geo()};
// profil kubah besar dan kubah sederhana: [r/R, y/R], disurih daripada keratan Mosqpedia dan disahkan pada foto
export const PUTAMA=[[.92,0],[.985,.165],[1.018,.345],[1.0,.525],[.94,.70],[.82,.870],[.655,1.02],[.455,1.145],[.255,1.265]];
export const PSEDANG=[[.91,0],[.985,.185],[1.015,.375],[.975,.60],[.87,.815],[.70,.965],[.47,1.10],[.225,1.245]];
export const PPUTIK=[[.80,0],[.93,.10],[1.0,.26],[1.0,.44],[.95,.64],[.84,.84],[.68,1.02],[.48,1.18],[.28,1.30],[.14,1.39]]; // kubah menara portal
export const PTEMU=[[1.0,0],[1.02,.16],[.99,.34],[.92,.53],[.80,.71],[.62,.88],[.40,1.0],[.17,1.08],[.02,1.10]]; // kubah kecil galeri
export const silang=(R,t=.34,d=.10)=>{const s=new THREE.Shape(),n=40,r2=R*(1-t*.55),c=R*t*.42,a0=PI/2+.30,a1=PI/2-.30+2*PI;for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;const f=i?'lineTo':'moveTo';s[f](Math.cos(a)*R,Math.sin(a)*R)}for(let i=n;i>=0;i--){const a=a0+.10+(a1-a0-.20)*i/n;s.lineTo(Math.cos(a)*r2,Math.sin(a)*r2+c)}s.closePath();const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.translate(0,0,-d/2);return g}; // bulan sabit hampir bulat, terbuka di atas
