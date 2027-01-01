// Laluan drone FPV. Koordinat three.js: x=timur, y=atas dari paras Selat Johor, z=selatan; pusat = tengah dewan solat.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180, TH=-21.4*D; // paksi masjid (u ke timur sepanjang dewan, v ke utara arah bandar)
const m=(t,u,v,y)=>[t,u*Math.cos(TH)-v*Math.sin(TH),y,-(u*Math.sin(TH)+v*Math.cos(TH))];
export function binaLaluan(){
  // 1-2: rendah di atas Selat Johor dari arah Singapura, melintas Jalan Abu Bakar dan pokok di lereng, memanjat melepasi menara selatan dan bumbung dewan, menjunam di utara lalu berpusing menghadap pintu masuk utama
  const K=[m(0,122,-650,30),m(2.2,70,-505,17),m(4.4,24,-360,13.5),m(6.2,-1,-246,23),m(7.7,-8,-160,41),m(8.9,-6,-94,57),m(9.9,-9,-44,67),m(10.8,-10,-4,70),m(11.7,-6,36,66),m(12.7,2,78,57),m(13.7,14,122,51),m(14.6,29,154,50),m(15.5,37,174,52),m(16.5,27,184,55),m(17.6,8,172,56),m(19.3,-9,140,55)];
  // 3: orbit lawan arah jam sambil naik; 4: masa berlalu di timur laut, matahari terbenam tepat di barat
  const orb=[[21.2,102,121,54],[23.4,126,110,53],[25.8,160,102,52],[28.2,197,99,56],[30.6,233,103,64],[33.2,275,112,78],[35,300,121,89],[36.6,318,128,95],[38.5,340,137,94],[40.5,364,147,86],[43,382,150,73],[45.9,391,151,61]];
  for(const [t,a,r,y] of orb) K.push(m(t,8+Math.cos(a*D)*r,Math.sin(a*D)*r,y));
  // 5: junam ke arah laut, pusing balik rendah di atas Selat Johor, lalu memanjat lereng ke hadapan muka selatan
  K.push(m(46.8,133,38,53),m(47.7,124,-16,41),m(48.6,104,-80,30),m(49.4,74,-138,22),m(50.1,38,-176,15),m(50.8,6,-189,12.4),m(51.6,-10,-178,14),m(52.8,-10,-155,18.6),m(54.5,-6,-135,22),m(57.2,0,-117,24.3),m(60,2,-105,25.6));
  const ts=K.map(k=>k[0]), pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const L=[m(0,20,-140,26),m(1.6,8,-60,26),m(3.2,-2,-20,28),m(5,0,-10,30),m(7,-4,20,32),m(8.4,-6,40,30),m(9.4,-6,70,28),m(10.3,-4,104,30),m(11.2,2,146,34),m(12.2,18,180,38),m(13.4,42,206,44),m(14.2,50,222,49),m(14.9,30,246,54),m(15.5,-16,236,54),m(16.2,-20,150,44),m(16.9,-6,70,32),m(17.6,0,30,29),m(21,3,0,30),m(25.8,2,0,31),m(30.6,4,0,31),m(33.2,7,0,30),m(36.6,10,0,29),m(39.6,6,-3,31),m(43,-3,-8,37),m(46,-6,-10,41),m(48,-6,-10,41)];
  const lt=L.map(k=>k[0]), look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=m(0,3,-4,0);
  const yp=(p,l)=>[Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))];
  const A0=46.1,A1=47.8,B0=48.6,B1=50.8; const ar=(u,v)=>Math.atan2(u*Math.cos(TH)-v*Math.sin(TH),-(u*Math.sin(TH)+v*Math.cos(TH))), yLuar=ar(-.34,-.94); // hala junaman: selatan-barat daya ke laut, dalam yaw three.js
  const naikke=(y,a)=>{while(y<a)y+=2*Math.PI;while(y>=a+2*Math.PI)y-=2*Math.PI;return y};
  const [ya,pa]=yp(at(A0),look.map(q=>q(A0))), yb=ya+Math.atan2(Math.sin(yLuar-ya),Math.cos(yLuar-ya));
  const dirAt=t=>{ const p=at(t); if(t<=A0) return yp(p,look.map(q=>q(t))); const s=yp(p,[sas[1],interp([[49,26],[53,34],[56,40],[60,42]],t),sas[3]]), yc=yb-naikke(yb-s[0],0);
    const u=ss(A0,A1,t),w=ss(B0,B1,t); const y=ya+(yb-ya)*u+(yc-yb)*w; const pj=interp([[A0,pa],[46.8,-25*D],[47.6,-28*D],[48.4,-19*D],[49.2,-9*D],[49.9,-3*D],[60,1*D]],t); return [y,lerp(lerp(yp(p,look.map(q=>q(Math.min(t,48))))[1],pj,ss(A0,46.8,t)),s[1],ss(49.0,51.0,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const h=.12,p=at(t),a=at(t-h),b=at(t+h); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*h)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(h*h)); const [yw,pt0]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); let pt=0;{let c=0;for(let i=-3;i<=3;i++){const q=4-Math.abs(i);pt+=dirAt(Math.max(0,t+i*.07))[1]*q;c+=q}pt/=c}
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.8*ss(36,38,t)*(1-ss(46,47,t)); const roll=clamp(lat/9.81*.42-yr*.10,-.50,.50)*damp*(1-.9*ss(50.2,51.9,t))*lerp(.35,1,ss(1,4,t))*(1-.72*ss(16.0,17.2,t)*(1-ss(21.5,24,t)));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,84],[5,90],[12,88],[17.6,78],[23,80],[36,80],[40,76],[46,76],[48.2,98],[50.6,92],[53,66],[56,60],[60,58]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
