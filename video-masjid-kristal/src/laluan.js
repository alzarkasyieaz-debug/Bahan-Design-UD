// Laluan drone FPV. Koordinat three.js: x=timur, y=atas dari paras air, z=selatan; pusat = kubah utama.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180, TH=-22.5*D; // paksi masjid (u menjauhi kiblat, v ke utara timur laut)
const e=(t,x,n,y)=>[t,x,y,-n], m=(t,u,v,y)=>[t,u*Math.cos(TH)-v*Math.sin(TH),y,-(u*Math.sin(TH)+v*Math.cos(TH))];
const PJ=44*D, j_=(t,u,v,y)=>m(t,u*Math.cos(PJ)-v*Math.sin(PJ),u*Math.sin(PJ)+v*Math.cos(PJ),y); // paksi junaman: 44 darjah dari paksi gerbang timur, ke arah sungai
export function binaLaluan(){
  // 1-2: menyusur Sungai Terengganu dari timur laut, melintas Jambatan Sultan Mahmud dan kubah, berpusing di atas pulau, turun ke anak sungai di timur masjid
  const K=[e(0,640,790,78),e(2.4,520,645,64),e(4.6,392,492,53),e(6.8,262,334,47),e(8.7,150,190,48),e(10.2,62,76,50.5),e(11.5,-3,-6,51),m(12.8,-8,-72,41),m(14.3,28,-112,23),m(16.0,80,-98,9.5),m(17.6,101,-64,5.6),m(19.3,101,-26,8)];
  // 3: orbit lawan arah jam sambil naik: timur, sungai, barat, selatan; 4: masa berlalu, tiba di timur laut ketika matahari terbenam di sebalik kubah (azimut 255)
  const orb=[[21,9,90,12.5],[23.4,54,80,17],[25.8,102,71,21],[28.2,152,67,25],[30.6,204,63,31],[33.2,258,56,39],[36.5,322,48,49],[39.6,362,49,49],[43,388,57,45],[45.9,404,63,41]];
  for(const [t,a,r,y] of orb) K.push(m(t,Math.cos(a*D)*r,Math.sin(a*D)*r,y));
  // 5: junam ke sungai, meluncur di atas air, pusing balik
  K.push(j_(46.9,74,2.5,36.5),j_(47.8,80,-6,25),j_(48.6,88,-13,13),j_(49.4,98,-14,7),j_(50.3,109,-9,5),j_(51.3,116,-2,4.6),j_(52.6,117.5,2,4.7),j_(56,111,2,5.4),j_(60,100,-1,7.6));
  const ts=K.map(k=>k[0]), pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const L=[e(0,300,400,-6),e(1.2,270,352,0),e(2.3,205,262,6),e(3.4,120,150,12),e(4.5,45,56,17),e(5.8,6,8,19),e(8.6,0,0,20),e(9.9,-8,-14,14),m(11.0,-9,-64,8),m(12.0,-6,-150,10),m(13.0,52,-172,14),m(13.9,62,-92,15),m(14.8,16,-22,14),m(16.1,4,-2,14),m(17.6,3,0,15),m(21,2,0,15),m(28.5,0,0,16),m(33.2,0,0,21),m(36.5,0,0,26),m(39.6,0,0,26),m(43,0,0,28),m(46,0,0,29),m(48,0,0,29)];
  const lt=L.map(k=>k[0]), look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=m(0,2,0,0);
  const yp=(p,l)=>[Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))];
  const A0=46.15,A1=48.35,B0=49.45,B1=51.85; const yLuar=Math.atan2(Math.cos(TH+PJ),-Math.sin(TH+PJ))-.14; // hala keluar dari masjid (azimut 68.5) dalam yaw three.js
  const naikke=(y,a)=>{while(y<a)y+=2*Math.PI;while(y>=a+2*Math.PI)y-=2*Math.PI;return y};
  const [ya,pa]=yp(at(A0),look.map(q=>q(A0))), yb=naikke(yLuar,ya);
  const dirAt=t=>{ const p=at(t); if(t<=A0) return yp(p,look.map(q=>q(t))); const s=yp(p,[sas[1],interp([[49,16],[53,17.2],[56,18.6],[60,21.4]],t),sas[3]]), yc=naikke(s[0],yb);
    const u=ss(A0,A1,t),w=ss(B0,B1,t); const y=ya+(yb-ya)*u+(yc-yb)*w; const pj=interp([[A0,pa],[46.7,-36*D],[47.4,-38*D],[48.2,-23*D],[49.0,-8*D],[49.6,-3*D],[60,-3*D]],t); return [y,lerp(lerp(yp(p,look.map(q=>q(Math.min(t,48))))[1],pj,ss(A0,46.8,t)),s[1],ss(49.6,51.8,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const h=.12,p=at(t),a=at(t-h),b=at(t+h); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*h)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(h*h)); const [yw,pt0]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); let pt=0;{let c=0;for(let i=-3;i<=3;i++){const q=4-Math.abs(i);pt+=dirAt(Math.max(0,t+i*.07))[1]*q;c+=q}pt/=c}
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.8*ss(36,38,t)*(1-ss(46,47,t)); const roll=clamp(lat/9.81*.42-yr*.10,-.50,.50)*damp*(1-.85*ss(51.5,53.5,t))*lerp(.35,1,ss(1,4,t));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,84],[5,90],[12,88],[17.6,78],[23,80],[36,80],[40,76],[46,76],[48.2,98],[50.6,92],[53,66],[60,62]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
