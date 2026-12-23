// Laluan drone FPV. Koordinat three.js: x=timur, y=atas, z=selatan; pusat = masjid.
import {spline,lerp,ss,clamp,T,interp} from './masa.js';
const D=Math.PI/180;
// Titik kawalan ditulis dalam paksi masjid: x = selatan, z = barat (hadapan, menara jam), y = meter atas paras sungai (tanah masjid 7.5 m)
const TH=Math.PI/2-202.69*D, ds=([t,x,y,z])=>[t,x*Math.cos(TH)+z*Math.sin(TH),y,-x*Math.sin(TH)+z*Math.cos(TH)];
export function binaLaluan(){
  const K=[[0,40,8,400],[2.2,26,9,300],[4.0,10,14,215],[5.6,2,22.5,135],[7.0,-6,33,66],[8.2,-8,41,14],[9.4,4,41,-38],[10.7,36,36.5,-74],[12.0,75,31.5,-58],[13.3,88,28,-8],[14.6,71,28,33],[16.0,31,25.5,50],[17.6,-8,15.2,61],[19.3,-35,16.6,45]];
  // orbit: satu pusingan penuh ikut jam (utara, timur, selatan, barat), radius mengecil, naik ke puncak; masa berlalu semasa bergerak ke timur
  const orb=[[21,-72,43,23],[23.4,-120,35,26],[25.8,-174,43.5,27.5],[28.2,-226,41,28.5],[30.6,-276,37,30],[33.2,-328,40,33.5],[36.5,-392,40,38.5],[39.6,-437,41,41.5],[43,-486,45,42],[45.9,-524,47,40.5]];
  for(const [t,a,r,y] of orb) K.push([t,Math.sin(a*D)*r,y,Math.cos(a*D)*r]);
  K.push([46.9,-9.6,37.5,-31],[47.8,-9.3,31,-9],[48.6,-9.6,24.5,13],[49.4,-9,18,34],[50.2,-6,13.8,53],[51.2,-1,12.4,65],[52.6,3,12.0,70],[56,2.4,13.2,66.5],[60,-.5,15.6,62]);
  const Kd=K.map(ds), ts=Kd.map(k=>k[0]); const pos=[1,2,3].map(i=>spline(ts,Kd.map(k=>k[i])));
  const L=[[0,14,12,200],[2.2,4,17,40],[4,0,20,20],[5.6,0,21,14],[7.0,0,18,-2],[8.2,1,10,-34],[9.4,26,8,-74],[10.7,66,14,-36],[12.0,30,17,-6],[13.3,4,18,4],[15,0,18,6],[17.6,0,18,8],[21,0,18,2],[24,0,18.5,0],[28.5,0,19.5,0],[33.2,0,22,4],[36.5,0,25,9],[39.6,0,27,6],[43,0,29,10],[45.9,-4,30,20],[46.9,-9,22,22],[47.8,-9,14,40],[48.8,-7,11,68],[49.8,2,13,110]].map(ds);
  const lt=L.map(k=>k[0]); const look=[1,2,3].map(i=>spline(lt,L.map(k=>k[i])));
  const at=t=>pos.map(q=>q(t)), sas=ds([0,0,0,14]);
  const yawPitch=t=>{ const p=at(t),l=look.map(q=>q(t)); return [Math.atan2(l[0]-p[0],l[2]-p[2]),Math.atan2(l[1]-p[1],Math.hypot(l[0]-p[0],l[2]-p[2]))]; };
  const dirAt=t=>{ // selepas 49.8: pusing balik 180 darjah ke arah masjid
    const a=yawPitch(Math.min(t,49.8)); if(t<=49.8) return a; const p=at(t),dx=sas[1]-p[0],dz=sas[3]-p[2]; const y1=Math.atan2(dx,dz); const pt=Math.atan2(interp([[49.8,16],[53,18.6],[60,18.4]],t)-p[1],Math.hypot(dx,dz)); let y0=yawPitch(49.8)[0]; let d=y1-y0; while(d>Math.PI*1.5)d-=2*Math.PI; while(d<Math.PI*.5)d+=2*Math.PI; const u=ss(49.8,51.7,t); return [y0+d*u,lerp(a[1],pt,ss(49.8,51.8,t))]; };
  const n1=(t,s)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
  return t=>{ const e=.12,p=at(t),a=at(t-e),b=at(t+e); const v=[0,1,2].map(i=>(b[i]-a[i])/(2*e)); const ac=[0,1,2].map(i=>(b[i]+a[i]-2*p[i])/(e*e)); const sp=Math.hypot(...v)||1; const [yw,pt]=dirAt(t); const w=Math.max(0,t-.18),[y2]=dirAt(t+.18),[y3]=dirAt(w); 
    const right=[-Math.cos(yw),Math.sin(yw)]; const lat=(ac[0]*right[0]+ac[2]*right[1]); let yr=y2-y3; yr=Math.atan2(Math.sin(yr),Math.cos(yr))/.36; const damp=1-.75*ss(36,38,t)*(1-ss(46,47,t))-.0; const roll=clamp(lat/9.81*.42-yr*.10,-.62,.62)*damp*(1-.75*ss(51.5,53.5,t));
    const j=interp([[0,1],[36,.8],[38,.25],[46,.3],[47.5,1.3],[51,1.2],[53.5,.25],[60,.15]],t); const fov=interp([[0,88],[5,92],[12,88],[19,80],[23,82],[36,80],[40,76],[46,78],[48.4,98],[50.6,94],[53,72],[60,66]],t);
    return {p:[p[0]+n1(t,1)*.10*j,p[1]+n1(t,2)*.10*j,p[2]+n1(t,3)*.10*j],yaw:yw+n1(t,4)*.004*j,pitch:pt+n1(t,5)*.004*j,roll:roll+n1(t,6)*.007*j,fov,sp:Math.hypot(...v),v}; }; }
