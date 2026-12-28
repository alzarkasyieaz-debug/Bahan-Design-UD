// Laluan drone FPV. Koordinat three.js: x=timur, y=atas dari paras air, z=selatan; pusat = kubah utama.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180, TH=-25.4*D; // paksi masjid (u menjauhi kiblat, v ke utara timur laut)
const e=(t,x,n,y)=>[t,x,y,-n], m=(t,u,v,y)=>[t,u*Math.cos(TH)-v*Math.sin(TH),y,-(u*Math.sin(TH)+v*Math.cos(TH))];
const PJ=0; // paksi junaman = paksi masjid, keluar melalui pintu gerbang ke Medan Bandar
export function binaLaluan(){
  // 1-2: menyusur Sungai Kedah dari barat daya, belok di pertemuan Sungai Anak Bukit, melintas kubah, melingkari Balai Nobat dan Balai Besar, turun ke Medan Bandar di hadapan masjid
  const K=[e(0,-1010,-330,96),e(2.4,-660,-352,74),e(4.6,-395,-318,57),e(6.8,-208,-190,48),e(8.7,-84,-82,48),m(10.2,-4,-4,51.5),m(11.5,42,46,50),m(12.8,87,70,42),m(14.3,117,40,29),m(16.0,115,-22,13),m(17.6,99,-39,7.0),m(19.3,76,-26,10.5)];
  // 3: orbit lawan arah jam sambil naik: hadapan, menara (utara), sungai (barat), madrasah (selatan); 4: masa berlalu di hadapan ketika matahari terbenam di sebalik kubah (azimut 293)
  const orb=[[21,-8,57,20.0],[23.4,36,50,21.0],[25.8,86,49,23.5],[28.2,136,50,27.5],[30.6,190,50,33],[33.2,250,49,40],[36.5,318,46,48.5],[39.6,351,51,46],[43,361,60,39],[45.9,363,66,35]];
  for(const [t,a,r,y] of orb) K.push(m(t,Math.cos(a*D)*r,Math.sin(a*D)*r,y));
  // 5: junam melepasi gerbang ke Medan Bandar, pusing balik, kembali melintasi bumbung gerbang
  K.push(m(46.9,73,1.5,31),m(47.8,80,-4,21.5),m(48.6,87,-10,12.8),m(49.4,94.5,-11,7.8),m(50.3,101.5,-7,6.0),m(51.2,103.5,-1.5,5.6),m(52.3,98,.6,6.2),m(53.6,86.5,.8,8.6),m(54.9,73.5,.5,12.8),m(56.1,64.5,.2,15.8),m(57.6,59,0,16.4),m(60,54.5,-.4,15.2));
  const ts=K.map(k=>k[0]), pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const L=[e(0,-640,-350,-4),e(1.2,-545,-352,0),e(2.3,-330,-290,6),e(3.4,-150,-150,12),e(4.5,-40,-46,18),e(5.8,0,0,21),e(8.6,8,12,22),m(9.7,34,60,22),m(10.6,74,150,20),m(11.6,118,128,12),m(12.6,152,60,8),m(13.6,146,-8,9),m(14.8,72,-34,13),m(16.1,14,-6,15),m(17.6,4,0,16),m(21,2,0,15.5),m(28.5,0,0,17),m(33.2,0,0,21),m(36.5,0,0,25),m(39.6,0,0,26),m(43,0,0,27),m(46,0,0,28),m(48,0,0,28)];
  const lt=L.map(k=>k[0]), look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=m(0,2,0,0);
  const yp=(p,l)=>[Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))];
  const A0=46.15,A1=48.35,B0=49.45,B1=51.85; const yLuar=Math.atan2(Math.cos(TH+PJ),-Math.sin(TH+PJ))-.14; // hala keluar dari masjid (azimut 68.5) dalam yaw three.js
  const naikke=(y,a)=>{while(y<a)y+=2*Math.PI;while(y>=a+2*Math.PI)y-=2*Math.PI;return y};
  const [ya,pa]=yp(at(A0),look.map(q=>q(A0))), yb=naikke(yLuar,ya);
  const dirAt=t=>{ const p=at(t); if(t<=A0) return yp(p,look.map(q=>q(t))); const s=yp(p,[sas[1],interp([[49,16],[53,17.6],[56,19.6],[60,22.6]],t),sas[3]]), yc=naikke(s[0],yb);
    const u=ss(A0,A1,t),w=ss(B0,B1,t); const y=ya+(yb-ya)*u+(yc-yb)*w; const pj=interp([[A0,pa],[46.7,-36*D],[47.4,-38*D],[48.2,-23*D],[49.0,-8*D],[49.6,-3*D],[60,-3*D]],t); return [y,lerp(lerp(yp(p,look.map(q=>q(Math.min(t,48))))[1],pj,ss(A0,46.8,t)),s[1],ss(49.6,51.8,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const h=.12,p=at(t),a=at(t-h),b=at(t+h); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*h)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(h*h)); const [yw,pt0]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); let pt=0;{let c=0;for(let i=-3;i<=3;i++){const q=4-Math.abs(i);pt+=dirAt(Math.max(0,t+i*.07))[1]*q;c+=q}pt/=c}
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.8*ss(36,38,t)*(1-ss(46,47,t)); const roll=clamp(lat/9.81*.42-yr*.10,-.50,.50)*damp*(1-.85*ss(51.5,53.5,t))*lerp(.35,1,ss(1,4,t));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,84],[5,90],[12,88],[17.6,78],[23,80],[36,80],[40,76],[46,76],[48.2,98],[50.6,92],[53,66],[60,62]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
