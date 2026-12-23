// Laluan drone FPV. Koordinat three.js: x=timur, y=atas, z=selatan; pusat = masjid.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180;
export function binaLaluan(fr){ // fr = sudut (darjah, satah x-z) arah hadapan masjid
  const K=[[0,790,9,-128],[2.5,694,10,-130],[4.8,592,20,-88],[7.2,536,46,20],[9.9,502,66,178],[12.0,434,68,262],[14.3,312,61,222],[16.7,212,50,140],[19,140,42,76]];
  // orbit: sudut menurun, radius mengecil, naik ke puncak
  const orb=[[21,22,103,37],[23.5,-32,80,33],[26,-94,64,36.5],[28.5,-160,56,40],[31,-228,51,47],[33.6,-295,47,61],[36.5,-348,43,76],[40,-362,41,81],[43.5,-372,41,79],[46,-378,38,77]];
  for(const [t,a,r,y] of orb) K.push([t,Math.cos(a*D)*r,y,Math.sin(a*D)*r]);
  const f=[Math.cos(fr*D),Math.sin(fr*D)], s=[-f[1],f[0]]; const P=(d,o,y)=>[f[0]*d+s[0]*o,y,f[1]*d+s[1]*o];
  K.push([47.2,...P(-4,4,76)],[48.2,...P(23,5,64)],[49.1,...P(36,6,41)],[50.0,...P(50,6,27)],[51.0,...P(65,3,24.8)],[52.6,...P(76,-3,25.6)],[56,...P(80,-3,27.5)],[60,...P(86,0,30.5)]);
  const ts=K.map(k=>k[0]); const pos=[1,2,3].map(i=>spline(ts,K.map(k=>k[i])));
  const c=(y)=>[0,y,0];
  const L=[[0,600,14,-120],[2.5,540,14,-90],[4.8,500,22,40],[7.2,466,34,225],[9.3,452,40,280],[10.7,392,38,276],[11.6,290,38,232],[12.8,150,40,130],[15,20,41,12],[19,...c(41)],[23.5,...c(38)],[28.5,...c(42)],[33.6,...c(50)],[36.5,-6,54,2],[40,-40,56,6],[43.5,-60,58,4],[46.1,-44,56,0],[47.0,...P(26,4,48)],[48.1,...P(40,5,21)],[49.0,...P(66,6,16)],[49.8,...P(110,4,26)]];
  const lt=L.map(k=>k[0]); const look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)); 
  const yawPitch=t=>{ const p=at(t),l=look.map(q=>q(t)); return [Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))]; };
  const dirAt=t=>{ // selepas 49.8: pusing balik 180° ke arah masjid
    const a=yawPitch(Math.min(t,49.8)); if(t<=49.8) return a; const p=at(t); const y1=Math.atan2(-p[0],-p[2]); const pt=Math.atan2(interp([[49.8,38],[53,43],[60,44.5]],t)-p[1],Math.hypot(p[0],p[2])); let y0=yawPitch(49.8)[0]; let d=y1-y0; while(d>Math.PI*1.5)d-=2*Math.PI; while(d<Math.PI*.5)d+=2*Math.PI; const u=ss(49.8,51.7,t); return [y0+d*u,lerp(a[1],pt,ss(49.8,51.8,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const e=.12,p=at(t),a=at(t-e),b=at(t+e); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*e)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(e*e)); const sp=Math.hypot(...v)||1; const [yw,pt]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); 
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.75*ss(36,38,t)*(1-ss(46,47,t))-.0; const roll=clamp(lat/9.81*.42-yr*.10,-.62,.62)*damp*(1-.75*ss(51.5,53.5,t));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,88],[5,92],[12,88],[19,80],[23,82],[36,80],[40,76],[46,78],[48.4,98],[50.6,94],[53,72],[60,66]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
