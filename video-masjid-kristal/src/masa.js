// Garis masa tunggal: gambar, kapsyen dan audio semuanya membaca fail ini (python/05_audio.py membaca data/masa.json).
export const FPS=30, DUR=60, W=1080, H=1920;
export const T={ imbas:0, gelombang:17.6, gelombangTamat:21.2, orbit:21, puncak:36.5, lelapMula:37.6, lelapTamat:46.2, junam:46.4, lampu:51.3, tajuk:53.6 };
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const lerp=(a,b,t)=>a+(b-a)*t;
export const interp=(ks,t)=>{ if(t<=ks[0][0])return ks[0][1]; for(let i=1;i<ks.length;i++) if(t<=ks[i][0]){const u=(t-ks[i-1][0])/(ks[i][0]-ks[i-1][0]);return lerp(ks[i-1][1],ks[i][1],u)} return ks.at(-1)[1] };
// Spline padu semula jadi (C2) untuk pergerakan licin
export function spline(ts,vs){ const n=ts.length,h=[],al=[0],l=[1],mu=[0],z=[0],c=Array(n).fill(0),b=[],d=[];
  for(let i=0;i<n-1;i++)h[i]=ts[i+1]-ts[i];
  for(let i=1;i<n-1;i++){al[i]=3/h[i]*(vs[i+1]-vs[i])-3/h[i-1]*(vs[i]-vs[i-1]);l[i]=2*(ts[i+1]-ts[i-1])-h[i-1]*mu[i-1];mu[i]=h[i]/l[i];z[i]=(al[i]-h[i-1]*z[i-1])/l[i]}
  for(let j=n-2;j>=0;j--){c[j]=(z[j]||0)-(mu[j]||0)*c[j+1];b[j]=(vs[j+1]-vs[j])/h[j]-h[j]*(c[j+1]+2*c[j])/3;d[j]=(c[j+1]-c[j])/(3*h[j])}
  return x=>{x=clamp(x,ts[0],ts[n-1]);let i=0;while(i<n-2&&x>ts[i+1])i++;const u=x-ts[i];return vs[i]+b[i]*u+c[i]*u*u+d[i]*u*u*u} }
// Waktu tempatan (jam) sepanjang video; matahari dikira dengan astronomi sebenar untuk 8 Februari (tarikh perasmian 2008) di 5.3223N 103.1207E, UTC+8.
// Pada tarikh ini matahari terbenam di azimut kira-kira 255 darjah (barat barat daya), iaitu di belakang kubah apabila dilihat dari timur laut di atas sungai.
export const jam=t=>interp([[0,8.35],[36.6,9.2],[37.6,9.3],[38.6,9.95],[40,12],[42.2,15.6],[44,17.9],[45.2,18.78],[46.4,19.08],[48,19.33],[50,19.82],[52,20.2],[60,20.45]],t);
export function matahari(j){ const D=Math.PI/180,lat=5.3223*D,dec=-15.2*D,ha=(j-13.36)*15*D; // tengah hari suria tempatan ~13:22
  const el=Math.asin(Math.sin(lat)*Math.sin(dec)+Math.cos(lat)*Math.cos(dec)*Math.cos(ha));
  const e=-Math.cos(dec)*Math.sin(ha), n=Math.cos(lat)*Math.sin(dec)-Math.sin(lat)*Math.cos(dec)*Math.cos(ha);
  return {el:el/D,dir:[e,Math.sin(el),-n]} } // x=timur, y=atas, z=selatan
