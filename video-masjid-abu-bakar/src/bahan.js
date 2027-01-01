// Bahan Masjid Negeri Sultan Abu Bakar: dinding krim, hiasan putih, pilaster beralur, kubah bersisik kelabu arang. Corak halus dijana dalam shader.
// Koordinat setempat q: x=u (timur sepanjang paksi dewan, 111.4 darjah), y=tinggi dari halaman, z=-v (v = utara).
import * as THREE from 'three'; import {M,U} from './langit.js';
const PI=Math.PI; export const HADAPAN=111.4, DEK=19.6; export const TH=PI/2-HADAPAN*PI/180;
export const uL={value:0}; const uY0={value:DEK},uR={value:new THREE.Vector2(Math.cos(TH),Math.sin(TH))};
const KEP=/*glsl*/`#define MASJID
#include <common>
uniform float uLit,uY0; uniform vec2 uRt; vec3 lok(vec3 p){return vec3(p.x*uRt.x-p.z*uRt.y,p.y-uY0,p.x*uRt.y+p.z*uRt.x);} vec3 lokN(vec3 p){return vec3(p.x*uRt.x-p.z*uRt.y,p.y,p.x*uRt.y+p.z*uRt.x);}
float gr(float v,float p,float w,float f){float x=abs(fract(v/p+.5)-.5)*p;return (1.-smoothstep(w,w+f,x))*clamp(w/(f+1e-4)*1.5,0.,1.);}
float kot(vec2 p,vec2 c,vec2 h){vec2 d=abs(p-c)-h;return min(max(d.x,d.y),0.)+length(max(d,0.));}
// ruang teduh: anjung di bawah menara, beranda berlengkung dan pavilion (0..1)
float dalam(vec3 q){ if(q.y<-.5) return 0.; float s=0.; vec2 p=q.xz; vec2 ns=vec2(p.x,abs(p.y)-20.); vec2 ew=vec2(abs(p.x)-24.2,p.y); if(q.y<5.9) s=max(smoothstep(.25,-.9,kot(ns,vec2(0.),vec2(3.05)))*.85,smoothstep(.25,-.9,kot(ew,vec2(0.),vec2(3.05)))*.85); if(q.y>7.13&&q.y<11.) s=max(s,smoothstep(.15,-.6,kot(ns,vec2(0.),vec2(3.1)))*.72); if(q.y<5.2&&p.y<-26.) s=max(s,smoothstep(.2,-2.2,min(kot(p,vec2(-14.5,-35.),vec2(4.9)),kot(p,vec2(12.5,-35.),vec2(4.9))))*.6); return s; }`;
// ---- lampu limpah malam (tafsiran): dinding keemasan disuluh dari halaman, menara disuluh dari setiap dek, kubah kekal gelap dengan pinggir sejuk
const banjir=/*glsl*/`{ vec3 q=lok(vWP); float y=q.y; vec3 nw=inverseTransformDirection(normal,viewMatrix); vec3 nl=lokN(nw); float tg=max(1.-abs(nw.y),0.),bw=max(-nw.y,0.),at=max(nw.y,0.); float naik=smoothstep(uLit*34.-2.,uLit*34.-6.,y);
  float dN=max(abs(q.x),abs(abs(q.z)-20.)),dE=max(abs(abs(q.x)-24.2),abs(q.z)); float ns=step(dN,4.4),ew=step(dE,4.4)*(1.-ns); vec3 hg=vec3(1.,.70,.36),pt=vec3(1.,.86,.64);
  float a0=ns>.5?(y>17.?17.1:y>12.?12.1:y>7.1?7.1:0.):(ew>.5?(y>13.?13.:y>7.1?7.1:0.):(y>6.2?6.2:0.)); float h=max(y-a0,0.); float g=(ns+ew>.5&&y>7.)?.66*exp(-h/2.8)+.17:.62*exp(-h/2.9)+.085; float arah=.72+.28*dot(nl.xz,normalize(vec2(.45,.89)));
  if(length(q.xz)>34.&&ns+ew<.5) g*=.72; totalEmissiveRadiance+=diffuseColor.rgb*mix(hg,pt,smoothstep(6.,20.,y))*g*(1.-.8*dalam(q))*(tg*arah+bw*.85+at*.34)*naik*uLit*.80; }`;
const GUA=`{ float dl=dalam(lok(vWP)); diffuseColor.rgb*=1.-.66*dl; }`, GUAE=`{ float dl=dalam(lok(vWP)); totalEmissiveRadiance+=diffuseColor.rgb/(1.-.66*dl)*vec3(1.,.50,.16)*uLit*dl*.95; }`;
const pasang=({gua,...o},b,e,key,lain)=>M(new THREE.MeshStandardMaterial({roughness:.72,metalness:0,...o}),sh=>{ sh.uniforms.uLit=uL;sh.uniforms.uY0=uY0;sh.uniforms.uRt=uR; sh.fragmentShader=sh.fragmentShader.replace('#include <common>',KEP); if(b||gua)sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>',(o.map?'#include <map_fragment>\n':'')+(b||'')+(gua?GUA:'')); sh.fragmentShader=sh.fragmentShader.replace('#include <emissivemap_fragment>',(e??banjir)+(gua?GUAE:'')); lain&&lain(sh); },key);
const muka=`vec3 q=lok(vWP),n0=lokN(inverseTransformDirection(normalize(vNormal),viewMatrix)); vec2 tg_=normalize(vec2(-n0.z,n0.x)+1e-5); float u=dot(q.xz,tg_); float fw=distance(vWP,cameraPosition)*uPix*1.2;`;
const lusuh=`{ ${muka} float a=vn3(vWP*vec3(.7,.14,.7)),b=vn3(vWP*3.),c=vn2(vec2(u*1.7,q.y*.10+7.)); float tg=1.-abs(n0.y); diffuseColor.rgb*=1.-.06*a-.025*(b-.5); diffuseColor.rgb*=1.-.08*tg*smoothstep(.55,.95,c); }`;
const V_=sh=>{ sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nattribute vec3 aS; varying vec3 vS;').replace('#include <begin_vertex>','#include <begin_vertex>\nvS=aS;'); sh.fragmentShader=sh.fragmentShader.replace('#include <common>','varying vec3 vS;\n#include <common>'); };
const kacaW=(c,e,k)=>pasang({color:c,roughness:.18,metalness:.05},'',`{ totalEmissiveRadiance+=vec3(${e})*uLit*1.5; }`,k);
export const bahan=()=>({
  putih:pasang({gua:1,color:0xf3f0e7,roughness:.62},lusuh,null,'putih'),
  krim:pasang({gua:1,color:0xe9d6a0,roughness:.74},lusuh,null,'krim'),
  // pilaster beralur: jalur putih menegak dengan alur krim
  alur:pasang({gua:1,color:0xf0ece0,roughness:.66},`{ ${muka} float g=abs(fract(u/.105)-.5)*2.; float l=smoothstep(.30,.62,g); l=mix(l,.45,smoothstep(.25,.9,fw/.105)); diffuseColor.rgb=mix(diffuseColor.rgb*vec3(.80,.74,.58),diffuseColor.rgb,1.-.72*l*(1.-abs(n0.y))); }`,null,'alur'),
  // daun tingkap berbilah
  bilah:pasang({gua:1,color:0xf1eee6,roughness:.6},`{ ${muka} float k=fract(q.y/.075); float l=smoothstep(.0,.55,k); l=mix(l,.62,smoothstep(.25,.9,fw/.075)); diffuseColor.rgb*=mix(.56,1.,l); }`,null,'bilah'),
  bilahK:pasang({gua:1,color:0xe6d5a6,roughness:.6},`{ ${muka} float k=fract(q.y/.085); float l=smoothstep(.0,.6,k); l=mix(l,.6,smoothstep(.25,.9,fw/.085)); diffuseColor.rgb*=mix(.50,1.,l); }`,null,'bilahK'),
  // kekisi pengudaraan: palang halus menegak dan mendatar
  kekisi:pasang({color:0x3a3c3a,roughness:.5},`{ ${muka} float l=max(gr(u,.17,.016,fw),gr(q.y,.21,.016,fw)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.58,.46),l); }`,`{ ${muka} float l=max(gr(u,.17,.016,fw),gr(q.y,.21,.016,fw)); totalEmissiveRadiance+=vec3(1.,.64,.28)*uLit*.85*(1.-l); }`,'kekisi'),
  // kubah: sisik kelabu arang. vS=(merentas panel, sepanjang lengkung, nombor panel)
  kubah:pasang({color:0x3d4347,roughness:.46,metalness:.22},`{ float fw=distance(vWP,cameraPosition)*uPix*1.2; vec2 p=vec2(vS.x/.27,vS.y/.17); float b=floor(p.y); p.x+=.5*mod(b,2.); vec2 f=vec2(fract(p.x)-.5,fract(p.y)); float d=f.y-.55*(1.-sqrt(max(1.-4.*f.x*f.x,0.))); float l=smoothstep(.0,.34,d); float h=h21(vec2(floor(p.x),b)+vS.z*7.); float j=smoothstep(.25,1.,fw/.17); diffuseColor.rgb*=mix(.58+.50*l,.90,j)*(.86+.28*mix(h,.5,j)); diffuseColor.rgb*=.90+.18*vn3(vWP*1.3); }`,`{ vec3 q=lok(vWP); vec3 nw=inverseTransformDirection(normal,viewMatrix); float naik=smoothstep(uLit*34.-2.,uLit*34.-6.,q.y); float sil=pow(1.-max(dot(normalize(vViewPosition),normal),0.),2.5); totalEmissiveRadiance+=(diffuseColor.rgb*vec3(1.,.82,.58)*(.42+.5*max(-nw.y+.35,0.))+vec3(.10,.16,.30)*sil)*uLit*naik; }`,'kubah',V_),
  arang:pasang({color:0x34393d,roughness:.5,metalness:.18},`{ diffuseColor.rgb*=.86+.22*vn3(vWP*2.); }`,`{ vec3 q=lok(vWP); float naik=smoothstep(uLit*34.-2.,uLit*34.-6.,q.y); totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.82,.58)*uLit*naik*.36; }`,'arang'),
  // bumbung dewan: genting gelap berbaris
  atap:pasang({color:0x43464a,roughness:.72,metalness:.05,side:THREE.DoubleSide},`{ ${muka} float s=max(1.-abs(n0.y),.05),c=sqrt(max(1.-n0.y*n0.y,.01)); float j=fract(q.y/(.34*c)); float l=smoothstep(.0,.35,j); float b=floor(q.y/(.34*c)); float t=gr(u+.15*mod(b,2.),.30,.012,fw); float m=smoothstep(.25,1.,fw/.30); diffuseColor.rgb*=mix((.66+.38*l)*(1.-.28*t),.88,m)*(.84+.30*mix(h21(vec2(floor(u/.3+.5*mod(b,2.)),b)),.5,m)); diffuseColor.rgb*=.86+.24*vn2(q.xz*.5); }`,`{ vec3 nw=inverseTransformDirection(normal,viewMatrix); totalEmissiveRadiance+=diffuseColor.rgb*vec3(.55,.62,.85)*uLit*.16; }`,'atap'),
  biruA:pasang({color:0x2f4f8f,roughness:.55,metalness:.1,side:THREE.DoubleSide},`{ ${muka} float s=sqrt(max(1.-n0.y*n0.y,.01)); diffuseColor.rgb*=.90+.16*vn2(q.xz*.6); float l=gr(u,.42,.03,fw),r=fract(q.y/(.36*s)); diffuseColor.rgb*=(1.-.30*l)*mix(.80+.28*smoothstep(0.,.4,r),1.,smoothstep(.3,1.,fw/.36)); }`,`{ totalEmissiveRadiance+=diffuseColor.rgb*vec3(.6,.75,1.)*uLit*.22; }`,'biruA'),
  dek:pasang({color:0x8b8782,roughness:.9},`{ vec3 q=lok(vWP); float fw=distance(vWP,cameraPosition)*uPix*1.2; diffuseColor.rgb*=.76+.26*vn2(q.xz*.4)+.10*vn2(q.xz*2.3); diffuseColor.rgb*=1.-.16*max(gr(q.x,3.,.03,fw),gr(q.z,3.,.03,fw)); }`,`{ totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.74,.44)*uLit*.15; }`,'dek'),
  gelap:pasang({color:0x1d1f20,roughness:.85},'',`{ vec3 q=lok(vWP); totalEmissiveRadiance+=vec3(1.,.50,.15)*uLit*(.95+.35*vn2(q.xy*.8)); }`,'gelap'),
  kaca:pasang({color:0x27343b,roughness:.14,metalness:.15},`{ ${muka} float k=max(gr(u,.55,.025,fw),gr(q.y,.62,.025,fw)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.72,.70,.64),k*.9); }`,`{ ${muka} float k=max(gr(u,.55,.025,fw),gr(q.y,.62,.025,fw)); totalEmissiveRadiance+=vec3(1.,.66,.32)*uLit*.95*(1.-k); }`,'kaca'),
  kacaA:kacaW(0x23476e,'.10,.32,1.','kacaA'), kacaB:kacaW(0x8a5a1c,'1.,.50,.10','kacaB'), kacaC:kacaW(0x2c6a44,'.12,.85,.34','kacaC'),
  kemuncak:pasang({color:0xd9dadb,roughness:.35,metalness:.35},'',`{ totalEmissiveRadiance+=vec3(1.,.90,.72)*uLit*.50; }`,'kemuncak'),
  lantai:pasang({gua:1,color:0xbdb3a2,roughness:.55},`{ ${muka} vec2 f=abs(fract(q.xz/.6)-.5); float j=smoothstep(.5-.02-fw*.9,.5-.005,max(f.x,f.y))/(1.+fw*4.); diffuseColor.rgb*=(.90+.14*h21(floor(q.xz/.6)))*(1.-.3*j); }`,`{ totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.72,.42)*uLit*.34; }`,'lantai'),
  bata:pasang({color:0x9c5b45,roughness:.85},`{ vec3 q=lok(vWP); diffuseColor.rgb*=.78+.30*vn2(q.xz*2.)+.12*vn2(q.xz*9.); }`,`{ totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.74,.44)*uLit*.18; }`,'bata'),
  jubinH:pasang({gua:1,color:0x26292c,roughness:.35},'',null,'jubinH'),
  konkrit:pasang({gua:1,color:0xc9c2b2,roughness:.9},`{ diffuseColor.rgb*=.82+.26*vn3(vWP*2.); }`,`{ totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.74,.44)*uLit*.20; }`,'konkrit'),
  mentol:pasang({color:0xfff4e2,roughness:.3},'',`{float n=smoothstep(.0,.25,uLamp);totalEmissiveRadiance+=vec3(1.,.78,.46)*n*6.;}`,'mentol'),
  kabel:pasang({color:0x24262a,roughness:.6},'','','kabel'),
});
