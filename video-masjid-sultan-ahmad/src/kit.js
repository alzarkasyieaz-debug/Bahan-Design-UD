// Kit seni bina: pengumpul geometri + bentuk khusus (gerbang lancip, sapuan kornis, larik, piramid, bulan sabit)
import * as THREE from 'three'; import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const M4=THREE.Matrix4, V2=THREE.Vector2; export const PI=Math.PI;
export const mat4=(x=0,y=0,z=0,ry=0,sx=1,sy=sx,sz=sx,rx=0,rz=0)=>new M4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),new THREE.Vector3(sx,sy,sz));
export class Kumpul{ constructor(){this.b={}} add(k,g,m){ let q=g.index?g.toNonIndexed():g.clone(); for(const a of Object.keys(q.attributes)) if(!['position','normal',['kubah','kubahK'].includes(k)?'aS':k==='khat'?'uv':''].includes(a)) q.deleteAttribute(a); if(m)q.applyMatrix4(m); if(this.pra)q.applyMatrix4(this.pra); (this.b[k]??=[]).push(q); return this; }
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
// ---- pelan ditulis sebagai (u,v): u = hadapan (menjauhi kiblat), v = utara timur laut; ruang model x=u, z=-v
export const tembok=(A,B,y=0,z=0)=>{const dx=B[0]-A[0],dz=A[1]-B[1],L=Math.hypot(dx,dz);const m=mat4((A[0]+B[0])/2,y,-(A[1]+B[1])/2,Math.atan2(-dz,dx));m.L=L;if(z)m.multiply(mat4(0,0,z));m.L=L;return m}; // paksi x sepanjang A->B, +z keluar (poligon lawan arah jam)
export const pelat=(P,y0,y1,H=[])=>{const s=keBentuk(P);for(const h of H)s.holes.push(new THREE.Path(h.map(p=>new V2(p[0],p[1]))));const g=timbul(s,y1-y0);g.rotateX(-PI/2);g.translate(0,y0,0);return g}; // plat mendatar daripada pelan (u,v)
export const luas=(P,d)=>{const n=P.length;return P.map((p,i)=>{const a=P[(i+n-1)%n],b=P[(i+1)%n];const u=(q,r)=>{const l=Math.hypot(r[0]-q[0],r[1]-q[1])||1;return[(r[1]-q[1])/l,-(r[0]-q[0])/l]};const A=u(a,p),B=u(p,b);let m=[A[0]+B[0],A[1]+B[1]];const l=Math.hypot(...m)||1;m=[m[0]/l,m[1]/l];const k=Math.min(1/Math.max(m[0]*A[0]+m[1]*A[1],.4),2);return[p[0]+m[0]*d*k,p[1]+m[1]*d*k]})}; // poligon lawan arah jam dikembangkan d meter

// gerbang berkelopak (multifoil): bahagian lengkung pada garis bukaan L (di atas ya) digantikan dengan n kelopak yang membonjol keluar sejauh a
export const kelopak=(L,ya,n,a=.09,m=4)=>{ const i0=L.findIndex(p=>p[1]>=ya-1e-6),i1=L.length-1-[...L].reverse().findIndex(p=>p[1]>=ya-1e-6); const Q=L.slice(i0,i1+1),S=[0]; for(let i=1;i<Q.length;i++)S.push(S[i-1]+Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1])); const T=S.at(-1); const at=s=>{let i=1;while(i<S.length-1&&S[i]<s)i++;const k=(s-S[i-1])/((S[i]-S[i-1])||1);return[Q[i-1][0]+(Q[i][0]-Q[i-1][0])*k,Q[i-1][1]+(Q[i][1]-Q[i-1][1])*k]};
  const O=[]; for(let k=0;k<n;k++)for(let j=0;j<m;j++){const s=T*(k+j/m)/n,p=at(s),b=at(Math.min(T,s+.02)),c=at(Math.max(0,s-.02));const l=Math.hypot(b[0]-c[0],b[1]-c[1])||1;const h=a*Math.sin(PI*j/m);O.push([p[0]-(b[1]-c[1])/l*h,p[1]+(b[0]-c[0])/l*h])} O.push(at(T)); return [...L.slice(0,i0),...O,...L.slice(i1+1)] };
// gerbang ogee gemuk (ladam) seperti serambi Masjid Zahir: sisi hampir tegak, bahu bulat, hujung runcing
export const lZahir=(x,w,y0,ys,h,n=14)=>lengkungSisi(x,w,y0,ys,t=>{const b=(p0,p1,p2,p3)=>{const q=1-t;return q*q*q*p0+3*q*q*t*p1+3*q*t*t*p2+t*t*t*p3};return[b(0,-.10,.62,1),b(0,.62,.80,1)*h]},n);
const R3=(a,r,y)=>[Math.sin(a)*r,y,Math.cos(a)*r];
// kubah berjahitan: P=[[jejari,aras]..] dari bawah ke atas, n keping menegak yang menggelembung sedikit; aS=(kedudukan merentas keping -1..1, nisbah tinggi, nombor keping)
export const kubahJahit=(P,n,sub=3,gembung=.02,rot=0)=>{ const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal'),Q=c.getPoints(Math.max(18,P.length*2)).map(p=>[Math.max(p.x,.01),p.y]),m=Q.length,pos=[],nor=[],aS=[]; const nr=Q.map((p,i)=>{const a=Q[Math.max(0,i-1)],b=Q[Math.min(m-1,i+1)],l=Math.hypot(b[1]-a[1],b[0]-a[0])||1;return[(b[1]-a[1])/l,-(b[0]-a[0])/l]});
  for(let j=0;j<m-1;j++)for(let i=0;i<n;i++)for(let k=0;k<sub;k++){ const T=q=>{const a=(i+q)/n*2*PI+rot,c=(i+.5)/n*2*PI+rot;return{a,am:c+(a-c)*(1+gembung*n*.9),f:1+gembung*(1-Math.pow(2*q-1,2)),x:2*q-1}},p=T(k/sub),q=T((k+1)/sub); const V=(t,J)=>[R3(t.a,Q[J][0]*t.f,Q[J][1]),[Math.sin(t.am)*nr[J][0],nr[J][1],Math.cos(t.am)*nr[J][0]],[t.x,J/(m-1),i]]; const A=V(p,j),B=V(q,j),C=V(q,j+1),D=V(p,j+1); for(const v of[A,B,C,A,C,D]){pos.push(...v[0]);nor.push(...v[1]);aS.push(...v[2])} }
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('aS',new THREE.Float32BufferAttribute(aS,3));return g };
// larik licin berpaksi tegak dengan titik lurus (untuk kemuncak berbuah)
export const buah=(L,n=12)=>larik(L,n);
// bulan sabit hampir bulat, terbuka di atas
export const silang=(R,t=.34,d=.10)=>{const s=new THREE.Shape(),n=30,r2=R*(1-t*.55),c=R*t*.42,a0=PI/2+.30,a1=PI/2-.30+2*PI;for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;const f=i?'lineTo':'moveTo';s[f](Math.cos(a)*R,Math.sin(a)*R)}for(let i=n;i>=0;i--){const a=a0+.10+(a1-a0-.20)*i/n;s.lineTo(Math.cos(a)*r2,Math.sin(a)*r2+c)}s.closePath();const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.translate(0,0,-d/2);return g};
export const piramid=(w,h,d=w)=>{const g=new THREE.ConeGeometry(Math.SQRT1_2,1,4,1,false,PI/4);g.scale(w,h,d);g.translate(0,h/2,0);const q=g.toNonIndexed();q.computeVertexNormals();return q};

// ---- tambahan Masjid Negeri Sultan Abu Bakar
const kumpulSegi=()=>{const P=[];return{P,q(a,b,c,d){P.push(...a,...b,...c,...a,...c,...d)},t(a,b,c){P.push(...a,...b,...c)},g(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.computeVertexNormals();return g}}};
// sapuan profil [[jarak keluar, tinggi]..] mengelilingi poligon pelan (u,v) lawan arah jam; lubang ditulis ikut arah jam supaya "keluar" bermaksud ke arah bukaan
export const sapu=(P,prof)=>{const k=kumpulSegi(),R=prof.map(([d,y])=>(Math.abs(d)<1e-6?P:luas(P,d)).map(p=>[p[0],y,-p[1]]));const n=P.length;for(let j=0;j<R.length-1;j++)for(let i=0;i<n;i++){const a=(i+1)%n;k.q(R[j][i],R[j][a],R[j+1][a],R[j+1][i])}return k.g()};
export const ikutJam=P=>[...P].reverse();

// kubah berusuk berbentuk poligon n sisi: P=[[apotem,tinggi]..] bawah ke atas. Setiap panel rata merentas, melengkung ke atas. aS=(jarak merentas panel dalam meter, jarak sepanjang lengkung, nombor panel)
export const kubahOkt=(P,n=8,sub=4,seg=26)=>{ const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal'),Q=c.getPoints(seg).map(p=>[Math.max(p.x,.01),p.y]),m=Q.length,pos=[],nor=[],aS=[],tn=Math.tan(PI/n); const S=[0]; for(let i=1;i<m;i++)S.push(S[i-1]+Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1])); const nr=Q.map((p,i)=>{const a=Q[Math.max(0,i-1)],b=Q[Math.min(m-1,i+1)],l=Math.hypot(b[1]-a[1],b[0]-a[0])||1;return[(b[1]-a[1])/l,-(b[0]-a[0])/l]});
  for(let i=0;i<n;i++){ const a=i/n*2*PI,ca=Math.cos(a),sa=Math.sin(a); const V=(q,j)=>{const ap=Q[j][0],x=q*ap*tn;pos.push(ap*ca-x*sa,Q[j][1],ap*sa+x*ca);nor.push(nr[j][0]*ca,nr[j][1],nr[j][0]*sa);aS.push(x,S[j],i)}; for(let j=0;j<m-1;j++)for(let k=0;k<sub;k++){const p=-1+2*k/sub,q=-1+2*(k+1)/sub;V(p,j);V(p,j+1);V(q,j+1);V(p,j);V(q,j+1);V(q,j)} }
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('aS',new THREE.Float32BufferAttribute(aS,3));return g };
// rusuk pada bucu kubah poligon
export const rusukOkt=(P,w=.07,d=.06,n=8,seg=18)=>{ const c=new THREE.CatmullRomCurve3(P.map(p=>new THREE.Vector3(p[0],p[1],0)),false,'centripetal'),Q=c.getPoints(seg),k=kumpulSegi(),cs=Math.cos(PI/n); for(let i=0;i<n;i++){ const a=(i+.5)/n*2*PI,ca=Math.cos(a),sa=Math.sin(a); const V=(j,s,o)=>{const p=Q[j],b=Q[Math.min(Q.length-1,j+1)],e=Q[Math.max(0,j-1)],l=Math.hypot(b.y-e.y,b.x-e.x)||1,r=p.x/cs+(o?(b.y-e.y)/l*d:-.03);return[r*ca-s*w/2*sa,p.y+(o?-(b.x-e.x)/l*d:0),r*sa+s*w/2*ca]}; for(let j=0;j<Q.length-1;j++){ k.q(V(j,-1,1),V(j+1,-1,1),V(j+1,1,1),V(j,1,1)); k.q(V(j,-1,0),V(j+1,-1,0),V(j+1,-1,1),V(j,-1,1)); k.q(V(j,1,1),V(j+1,1,1),V(j+1,1,0),V(j,1,0)); } } return k.g() };
// bumbung limas: segi empat (hx,hz) di aras y0 ke rabung separuh panjang rx di aras y1
export const limas=(hx,hz,y0,rx,y1,rz=0)=>{const k=kumpulSegi();const a=[-hx,y0,hz],b=[hx,y0,hz],c=[hx,y0,-hz],d=[-hx,y0,-hz],e=[-rx,y1,rz],f=[rx,y1,rz],g=[rx,y1,-rz],h=[-rx,y1,-rz];k.q(a,b,f,e);k.q(b,c,g,f);k.q(c,d,h,g);k.q(d,a,e,h);if(rz>0)k.q(e,f,g,h);return k.g()};
