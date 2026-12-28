// Laluan drone FPV. Koordinat three.js: x=timur, y=atas dari paras air, z=selatan; pusat = kubah utama.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180, TH=-23.6*D; // paksi masjid (u menjauhi kiblat, v ke utara timur laut)
const e=(t,x,n,y)=>[t,x,y,-n], m=(t,u,v,y)=>[t,u*Math.cos(TH)-v*Math.sin(TH),y,-(u*Math.sin(TH)+v*Math.cos(TH))];
const PJ=0; // paksi junaman = paksi masjid, keluar melepasi bulatan air pancut
export function binaLaluan(){
  // 1-2: dari atas Taman Tasik Shah Alam (selatan), melilit menara barat daya, memanjat dan melintas betul-betul di atas bulan sabit kubah, menjunam di antara dua menara hadapan, lalu berpusing mengelilingi air pancut
  const K=[m(0,-243,-619,50),m(2.2,-200,-472,41),m(4.4,-155,-332,45),m(6.2,-117,-216,62),m(7.7,-90,-120,80),m(8.9,-77,-57,90),m(9.9,-55,-15,106),m(10.8,-20,-1,122),m(11.6,16,4,124),m(12.6,58,6,97),m(13.6,102,4,61),m(14.6,143,-9,35),m(15.6,181,-35,22),m(16.6,211,-18,17.5),m(17.6,223,14,17),m(19.3,216,46,20)];
  // 3: orbit lawan arah jam sambil naik dari paras serambi ke atas hujung menara; 4: masa berlalu di hadapan ketika matahari terbenam di sebalik kubah (azimut 293)
  const orb=[[21,22,205,26],[23.4,52,180,34],[25.8,88,162,46],[28.2,126,156,62],[30.6,166,148,81],[33.2,213,132,106],[35,249,120,133],[36.5,282,117,152],[38.5,314,146,150],[40.5,339,190,129],[43,354,224,105],[45.9,361,238,92]];
  for(const [t,a,r,y] of orb) K.push(m(t,Math.cos(a*D)*r,Math.sin(a*D)*r,y));
  // 5: junam keluar melepasi air pancut, pusing balik rendah di hujung padang, kembali mara ke arah masjid
  K.push(m(46.9,245,3,85),m(47.8,260,-5,64),m(48.6,275,-13,44),m(49.4,289,-16,29),m(50.3,299,-11,22),m(51.2,300,-3,20),m(52.3,293,3,19.2),m(53.6,282,3.5,19.4),m(55,273,2.5,20.4),m(57.5,265,1,22),m(60,260,0,23.2));
  const ts=K.map(k=>k[0]), pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const L=[m(0,-120,-330,20),m(1.6,-95,-250,30),m(3.2,-50,-120,46),m(5,-20,-40,64),m(7,-20,-10,74),m(8.4,-20,0,84),m(9.4,0,0,96),m(10.3,40,3,92),m(11.2,92,4,56),m(12.2,142,0,24),m(13.4,176,-10,13),m(14.4,206,-14,13),m(15.2,222,8,15),m(15.9,190,34,24),m(16.7,90,16,42),m(17.6,40,2,50),m(21,10,0,46),m(25.8,0,0,48),m(30.6,0,0,62),m(33.2,0,0,76),m(36.5,8,0,88),m(39.6,6,0,86),m(43,0,0,82),m(46,0,0,80),m(48,0,0,80)];
  const lt=L.map(k=>k[0]), look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=m(0,2,0,0);
  const yp=(p,l)=>[Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))];
  const A0=46.15,A1=48.35,B0=49.45,B1=51.85; const yLuar=Math.atan2(Math.cos(TH+PJ),-Math.sin(TH+PJ))-.14; // hala keluar dari masjid (azimut 113.6) dalam yaw three.js
  const naikke=(y,a)=>{while(y<a)y+=2*Math.PI;while(y>=a+2*Math.PI)y-=2*Math.PI;return y};
  const [ya,pa]=yp(at(A0),look.map(q=>q(A0))), yb=naikke(yLuar,ya);
  const dirAt=t=>{ const p=at(t); if(t<=A0) return yp(p,look.map(q=>q(t))); const s=yp(p,[sas[1],interp([[49,42],[53,72],[56,86],[60,91]],t),sas[3]]), yc=naikke(s[0],yb);
    const u=ss(A0,A1,t),w=ss(B0,B1,t); const y=ya+(yb-ya)*u+(yc-yb)*w; const pj=interp([[A0,pa],[46.7,-34*D],[47.4,-40*D],[48.2,-28*D],[49.0,-11*D],[49.6,-4*D],[60,-3*D]],t); return [y,lerp(lerp(yp(p,look.map(q=>q(Math.min(t,48))))[1],pj,ss(A0,46.8,t)),s[1],ss(49.6,51.8,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const h=.12,p=at(t),a=at(t-h),b=at(t+h); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*h)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(h*h)); const [yw,pt0]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); let pt=0;{let c=0;for(let i=-3;i<=3;i++){const q=4-Math.abs(i);pt+=dirAt(Math.max(0,t+i*.07))[1]*q;c+=q}pt/=c}
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.8*ss(36,38,t)*(1-ss(46,47,t)); const roll=clamp(lat/9.81*.42-yr*.10,-.50,.50)*damp*(1-.85*ss(51.5,53.5,t))*lerp(.35,1,ss(1,4,t))*(1-.72*ss(16.0,17.2,t)*(1-ss(21.5,24,t)));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,84],[5,90],[12,88],[17.6,78],[23,80],[36,80],[40,76],[46,76],[48.2,98],[50.6,92],[53,66],[60,62]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
