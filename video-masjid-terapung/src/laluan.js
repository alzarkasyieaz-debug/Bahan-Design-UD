// Laluan drone FPV. Koordinat three.js: x=timur, y=atas dari paras air, z=selatan; pusat = kubah utama.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180, TH=-21.7*D; // paksi masjid (u menjauhi kiblat, v ke utara timur laut)
const e=(t,x,n,y)=>[t,x,y,-n], m=(t,u,v,y)=>[t,u*Math.cos(TH)-v*Math.sin(TH),y,-(u*Math.sin(TH)+v*Math.cos(TH))];
export function binaLaluan(){
  // 1-2: dari hujung selatan Pantai Batu Buruk, menyusur pantai dan lagun ke masjid, melintas di atas kubah, turun ke muka air
  const K=[e(0,392,812,74),e(2.4,330,690,60),e(4.6,250,528,47),e(6.8,168,356,39),e(8.7,104,210,40),e(10.2,52,92,45.5),e(11.5,8,2,47),e(12.8,2,-66,37),e(14.3,34,-104,20),e(16.0,86,-88,8.5),e(17.6,109,-55,5.2),e(19.3,112,-22,8)];
  // 3: orbit lawan arah jam sambil naik: timur, utara, barat, selatan; 4: masa berlalu, tiba di timur ketika matahari terbenam di arah kiblat
  const orb=[[21,22,92,12.5],[23.4,66,80,17],[25.8,112,70,21],[28.2,160,66,25],[30.6,208,62,30],[33.2,258,55,37],[36.5,312,46,47],[39.6,338,47,48],[43,352,55,46],[45.9,364,60,44]];
  for(const [t,a,r,y] of orb) K.push(m(t,10+Math.cos(a*D)*r,4+Math.sin(a*D)*r,y));
  // 5: junam ke lagun, meluncur di atas air, pusing balik
  K.push(m(46.9,71.5,3.5,38.5),m(47.8,78,-6,25),m(48.6,86,-13,13),m(49.4,96,-14,7),m(50.3,107,-9,5),m(51.3,114,-2,4.6),m(52.6,115.5,2,4.7),m(56,109,3.5,5.4),m(60,97,3,7.6));
  const ts=K.map(k=>k[0]), pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const L=[e(0,190,985,4),e(1.2,192,965,4),e(2.3,165,850,5),e(3.4,82,430,14),e(4.5,22,120,21),e(5.8,6,14,20),e(8.6,5,2,19),e(9.9,7,-8,13),e(11.0,16,-72,8),e(12.0,48,-150,10),e(13.0,96,-128,14),e(13.9,70,-52,15),e(14.8,18,-8,14),m(16.1,12,4,14),m(17.6,13,4,15),m(21,12,4,14),m(28.5,8,4,15),m(33.2,7,5,20),m(36.5,6,6,25),m(39.6,5,5,25),m(43,2,2,28),m(46,0,2,30),m(48,0,2,30)];
  const lt=L.map(k=>k[0]), look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=m(0,13,4,0);
  const yp=(p,l)=>[Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))];
  const A0=46.15,A1=48.35,B0=49.45,B1=51.85; const yLuar=Math.atan2(Math.cos(TH),-Math.sin(TH))-.14; // hala keluar dari masjid (azimut 111.7) dalam yaw three.js
  const naikke=(y,a)=>{while(y<a)y+=2*Math.PI;while(y>=a+2*Math.PI)y-=2*Math.PI;return y};
  const [ya,pa]=yp(at(A0),look.map(q=>q(A0))), yb=naikke(yLuar,ya);
  const dirAt=t=>{ const p=at(t); if(t<=A0) return yp(p,look.map(q=>q(t))); const s=yp(p,[sas[1],interp([[49,16],[53,17.2],[60,17.6]],t),sas[3]]), yc=naikke(s[0],yb);
    const u=ss(A0,A1,t),w=ss(B0,B1,t); const y=ya+(yb-ya)*u+(yc-yb)*w; const pj=interp([[A0,pa],[46.7,-36*D],[47.4,-38*D],[48.2,-23*D],[49.0,-8*D],[49.6,-3*D],[60,-3*D]],t); return [y,lerp(lerp(yp(p,look.map(q=>q(Math.min(t,48))))[1],pj,ss(A0,46.8,t)),s[1],ss(49.6,51.8,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const h=.12,p=at(t),a=at(t-h),b=at(t+h); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*h)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(h*h)); const [yw,pt0]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); let pt=0;{let c=0;for(let i=-3;i<=3;i++){const q=4-Math.abs(i);pt+=dirAt(Math.max(0,t+i*.07))[1]*q;c+=q}pt/=c}
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.8*ss(36,38,t)*(1-ss(46,47,t)); const roll=clamp(lat/9.81*.42-yr*.10,-.50,.50)*damp*(1-.85*ss(51.5,53.5,t))*lerp(.35,1,ss(1,4,t));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,84],[5,90],[12,88],[17.6,78],[23,80],[36,80],[40,76],[46,76],[48.2,98],[50.6,92],[53,66],[60,62]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
