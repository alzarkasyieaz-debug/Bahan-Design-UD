// Laluan drone FPV. Koordinat three.js: x=timur, y=atas dari paras Sungai Kuantan, z=selatan; pusat = tengah dewan solat.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180, TH=-22*D; // paksi masjid (u = azimut 112 menjauhi kiblat, v = azimut 22; -v ke arah Padang MBK 1)
const m=(t,u,v,y)=>[t,u*Math.cos(TH)-v*Math.sin(TH),y,-(u*Math.sin(TH)+v*Math.cos(TH))];
export function binaLaluan(){
  // 1-2: rendah di atas Sungai Kuantan, melepasi Menara Kuantan 188, memanjat di atas bandar dan pintu gerbang hadapan, melintas di antara empat menara di atas kubah, kemudian berpusing ke kanan mengelilingi timur dan kembali ke atas padang
  const K=[m(0,236,-655,26),m(2.0,206,-540,15),m(4.0,176,-418,19),m(5.6,136,-318,36),m(7.1,78,-222,41),m(8.4,32,-146,49),m(9.5,8,-84,60),m(10.5,0,-26,68),m(11.5,10,32,67),m(12.5,46,70,60),m(13.4,90,66,55),m(14.3,122,26,52),m(15.2,126,-34,48),m(16.2,102,-98,44),m(17.6,54,-146,42),m(19.3,16,-156,43)];
  // 3: orbit ikut arah jam sambil naik; 4: masa berlalu di timur laut, matahari terbenam tepat di barat di belakang masjid
  const orb=[[21.2,-98,150,45],[23.6,-122,136,47],[26.1,-149,126,52],[28.6,-178,122,60],[31.1,-207,121,71],[33.7,-236,121,84],[36.6,-266,124,98],[38.5,-284,132,97],[40.5,-302,142,90],[43,-324,148,77],[45.9,-339,150,63]];
  for(const [t,a,r,y] of orb) K.push(m(t,4+Math.cos(a*D)*r,-4+Math.sin(a*D)*r,y));
  // 5: junam melepasi timur masjid, pusing balik rendah di atas padang, lalu menghala ke pintu gerbang yang menyala
  K.push(m(46.8,146,26,54),m(47.7,140,-32,45),m(48.6,112,-88,38),m(49.4,76,-130,32.5),m(50.1,42,-162,25),m(50.8,12,-182,18.6),m(51.6,-8,-181,16.8),m(52.8,-12,-166,18.8),m(54.5,-9,-150,21.5),m(57.2,-5,-133,24.5),m(60,-4,-123,26.5));
  const ts=K.map(k=>k[0]), pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const L=[m(0,150,-420,40),m(1.6,110,-330,36),m(3.2,66,-210,30),m(5,24,-100,30),m(7,2,-30,32),m(8.4,0,6,32),m(9.4,2,40,28),m(10.3,16,86,28),m(11.1,44,112,32),m(11.9,88,108,36),m(12.7,118,76,38),m(13.5,112,30,40),m(14.3,60,2,38),m(15.2,20,-8,34),m(16.2,8,-14,31),m(17.6,4,-16,29),m(21,2,-10,29),m(26,2,-4,29),m(31,2,0,29),m(33.7,2,0,28),m(36.6,2,0,27),m(39.6,2,0,29),m(43,0,0,34),m(46,0,0,38),m(48,0,0,38)];
  const lt=L.map(k=>k[0]), look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=m(0,0,-20,0);
  const yp=(p,l)=>[Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))];
  const A0=46.1,A1=47.8,B0=48.6,B1=50.8; const ar=(u,v)=>Math.atan2(u*Math.cos(TH)-v*Math.sin(TH),-(u*Math.sin(TH)+v*Math.cos(TH))), yLuar=ar(-.20,-.98); // hala junaman: ke arah padang dan bandar di selatan, dalam yaw three.js
  const naikke=(y,a)=>{while(y<a)y+=2*Math.PI;while(y>=a+2*Math.PI)y-=2*Math.PI;return y};
  const [ya,pa]=yp(at(A0),look.map(q=>q(A0))), yb=ya+Math.atan2(Math.sin(yLuar-ya),Math.cos(yLuar-ya));
  const dirAt=t=>{ const p=at(t); if(t<=A0) return yp(p,look.map(q=>q(t))); const s=yp(p,[sas[1],interp([[49,24],[53,31],[56,36],[60,38]],t),sas[3]]), yc=yb-naikke(yb-s[0],0);
    const u=ss(A0,A1,t),w=ss(B0,B1,t); const y=ya+(yb-ya)*u+(yc-yb)*w; const pj=interp([[A0,pa],[46.8,-25*D],[47.6,-28*D],[48.4,-19*D],[49.2,-9*D],[49.9,-3*D],[60,1*D]],t); return [y,lerp(lerp(yp(p,look.map(q=>q(Math.min(t,48))))[1],pj,ss(A0,46.8,t)),s[1],ss(49.0,51.0,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const h=.12,p=at(t),a=at(t-h),b=at(t+h); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*h)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(h*h)); const [yw,pt0]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); let pt=0;{let c=0;for(let i=-3;i<=3;i++){const q=4-Math.abs(i);pt+=dirAt(Math.max(0,t+i*.07))[1]*q;c+=q}pt/=c}
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.8*ss(36,38,t)*(1-ss(46,47,t)); const roll=clamp(lat/9.81*.42-yr*.10,-.50,.50)*damp*(1-.9*ss(50.2,51.9,t))*lerp(.35,1,ss(1,4,t))*(1-.72*ss(16.0,17.2,t)*(1-ss(21.5,24,t)));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,84],[5,90],[12,88],[17.6,78],[23,80],[36,80],[40,76],[46,76],[48.2,98],[50.6,92],[53,66],[56,60],[60,58]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
