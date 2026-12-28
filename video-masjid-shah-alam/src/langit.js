import * as THREE from 'three';
import {interp,ss,clamp,lerp,T,jam,matahari} from './masa.js';
const V3=THREE.Vector3;
export const U={ uT:{value:0},uSun:{value:new V3(0,1,0)},uZen:{value:new V3()},uHor:{value:new V3()},uGlow:{value:new V3()},uDisk:{value:1},uNight:{value:0},uCloud:{value:0.5},uCloudT:{value:0},uCloudLit:{value:new V3()},uCloudDark:{value:new V3()},
  uFog:{value:0.00012},uMist:{value:0.0},uScan:{value:1},uWC:{value:new V3()},uWR:{value:-50},uReveal:{value:0},uRC:{value:new V3()},uPix:{value:0.001},uSkyMix:{value:0},uLamp:{value:0},uFlood:{value:0},uPulse:{value:0},uEnvGain:{value:1} };
export const COMMON=/*glsl*/`
uniform float uT,uDisk,uNight,uCloud,uCloudT,uFog,uMist,uScan,uWR,uReveal,uPix,uSkyMix,uLamp,uFlood,uPulse; uniform vec3 uSun,uZen,uHor,uGlow,uCloudLit,uCloudDark,uWC,uRC;
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm2(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
vec3 skyBase(vec3 d){ float h=max(d.y,0.),mu=max(dot(d,uSun),0.); vec3 c=mix(uHor,uZen,1.-exp(-h*3.6)); float low=exp(-h*4.5);
  c+=uGlow*(pow(mu,5.)*.38*low+pow(mu,28.)*.55*(.35+.65*low)+pow(mu,300.)*1.1); return c; }
`;
const FOGV=/*glsl*/`
#ifndef NOWP
  vec4 wp4_=vec4(transformed,1.);
  #ifdef USE_INSTANCING
    wp4_=instanceMatrix*wp4_;
  #endif
  vWP=(modelMatrix*wp4_).xyz;
#endif`;
const FOGF=/*glsl*/`
{ vec3 toC=vWP-cameraPosition; float D=length(toC); vec3 rd=toC/max(D,1e-3);
  if(uScan<.5||distance(vWP,uWC)<uWR+30.){
    float k=.0022; float a=k*rd.y; float hf=exp(-max(cameraPosition.y,0.)*k)*(abs(a*D)>1e-4?(1.-exp(-a*D))/a:D);
    float km=.055; float am=km*rd.y; float cy=exp(-max(cameraPosition.y-1.,0.)*km); float mf=cy*(abs(am*D)>1e-4?(1.-exp(-clamp(am*D,-20.,50.)))/am:D);
    float f=1.-exp(-(hf*uFog+min(mf,4000.)*uMist)); vec3 fd=normalize(vec3(rd.x,max(rd.y,.015),rd.z));
    gl_FragColor.rgb=mix(gl_FragColor.rgb,skyBase(fd)*.92,clamp(f,0.,1.)); }
  if(uScan>.5){
    float wv=distance(vWP,uWC)-uWR; 
    vec3 n=normalize(cross(dFdx(vWP),dFdy(vWP))); if(dot(n,rd)>0.)n=-n; vec3 an=abs(n);
    vec2 uv=an.y>max(an.x,an.z)?vWP.xz:(an.x>an.z?vWP.zy:vWP.xy);
    float px=max(D*uPix/max(.35,abs(dot(n,rd))),1e-4); float lv=log2(max(px*4.6,.10)); float l0=floor(lv),lf=fract(lv); float pts=0.;
    for(int i=0;i<2;i++){ float cs=exp2(l0+float(i)); vec2 g=uv/cs; vec2 id=floor(g); vec2 h=h22(id+float(i)*17.); float d=length((fract(g)-.5-.32*(h-.5))*cs)/px; pts+=smoothstep(1.5,.45,d)*step(.18,h.x)*(.45+.75*h.y)*(i==0?1.-lf:lf);} 
    float hn=clamp((vWP.y-6.)/70.,0.,1.); vec3 col=mix(vec3(.02,.16,.75),vec3(.08,.62,1.),smoothstep(0.,.5,hn)); col=mix(col,vec3(.30,.92,1.15),smoothstep(.40,1.,hn)); 
#ifdef CORAK_KUBAH
    col=mix(vec3(.015,.16,.95),vec3(.85,1.25,1.4),bp_); pts=mix(pts*.45,pts*1.0+.16,bp_);
#endif
#ifdef CORAK_SIKU
    col=mix(vec3(.015,.16,.95),vec3(.70,1.2,1.4),sk_); pts=mix(pts*.5,pts+.18,sk_);
#endif

    float shade=.42+.58*max(dot(n,normalize(vec3(-.5,.62,.4))),0.); float fr=pow(1.-abs(dot(n,rd)),3.);
    float ct=abs(fract(vWP.y/2.5+.5)-.5)*2.5/max(px*max(an.x+an.z,.03),1e-4); float line=smoothstep(1.3,.2,ct)*step(.03,an.x+an.z);
    float rr=distance(vWP,uRC); float ring=exp(-pow((rr-uPulse)/14.,2.))*1.4*smoothstep(1300.,1080.,uPulse);
    float rv=smoothstep(uReveal,uReveal-60.,rr); float edge=exp(-abs(rr-uReveal+18.)/16.);
    float at=exp(-D/1500.);
    vec3 s=col*(pts*1.9*shade+line*.16+fr*.32+.035)*(1.+.55*step(.62,col.g)*step(.5,col.r))*at*rv+vec3(.12,.55,1.)*(edge*(.25+pts*2.4)+ring*(.10+pts*1.3))*at; s+=vec3(.002,.006,.02);
    float dn=h21(floor(uv/max(px*3.,.35))); float m=smoothstep(2.,-14.,wv+dn*14.);
    vec3 c=mix(s,gl_FragColor.rgb,m);
    c+=vec3(1.,.78,.42)*exp(-abs(wv+6.)/5.5)*(1.1+pts*2.)*min(1.,uWR*.05)+vec3(.15,.6,1.)*exp(-max(wv,0.)/45.)*step(0.,wv)*(.12+pts*1.1)*step(0.,uWR);
    gl_FragColor.rgb=c; }
}`;
export function patchChunks(){ const C=THREE.ShaderChunk; C.fog_pars_vertex='varying vec3 vWP;'; C.fog_vertex=FOGV; C.fog_pars_fragment='varying vec3 vWP;\n'+COMMON; C.fog_fragment=FOGF; }
// setiap bahan mesti melalui M() supaya menerima uniform bersama
export function M(mat,extra,kunci=''){ mat.onBeforeCompile=sh=>{ Object.assign(sh.uniforms,U); extra&&extra(sh); }; mat.customProgramCacheKey=()=>(extra?extra.toString():'')+mat.type+kunci; mat.fog=false; return mat; }
const K=(...a)=>a;
const SKY=[ // elevasi matahari -> zenit, ufuk, sinar, awan cerah, awan gelap, warna matahari, kuasa matahari, kuasa ambien
 K(-18,[.0040,.0095,.036],[.012,.024,.062],[0,0,0],[.018,.022,.04],[.006,.008,.018],[.35,.45,.8],.10,.16),
 K(-10,[.008,.016,.056],[.045,.040,.075],[.10,.03,.02],[.05,.04,.07],[.014,.015,.035],[.4,.45,.8],.12,.24),
 K(-5,[.030,.046,.145],[.36,.150,.130],[.55,.16,.05],[.36,.13,.14],[.045,.040,.085],[1,.35,.15],.05,.42),
 K(-1,[.070,.105,.27],[.88,.35,.17],[1.5,.50,.13],[1.15,.40,.24],[.13,.09,.14],[1,.38,.13],.9,.62),
 K(3,[.10,.16,.37],[1.05,.54,.26],[1.8,.80,.28],[1.5,.72,.42],[.24,.18,.22],[1,.50,.21],2.3,.75),
 K(10,[.105,.22,.50],[.86,.68,.50],[1.35,.85,.45],[1.35,1.0,.78],[.38,.36,.42],[1,.71,.43],3.6,.88),
 K(20,[.10,.255,.60],[.66,.72,.74],[.9,.72,.50],[1.3,1.18,1.05],[.46,.50,.58],[1,.86,.66],4.3,.98),
 K(45,[.085,.25,.66],[.50,.68,.88],[.5,.5,.45],[1.35,1.33,1.3],[.52,.58,.68],[1,.95,.86],4.8,1.05),
 K(90,[.075,.23,.66],[.48,.68,.92],[.35,.38,.4],[1.4,1.4,1.4],[.55,.62,.72],[1,.97,.92],5.0,1.08)];
const sk=(i,el)=>{const f=c=>interp(SKY.map(k=>[k[0],Array.isArray(k[i])?k[i][c]:k[i]]),el);return Array.isArray(SKY[0][i])?[f(0),f(1),f(2)]:f(0)};
export function setLangit(t){ const j=jam(t),m=matahari(j); U.uT.value=t; U.uSun.value.set(...m.dir); U.uZen.value.set(...sk(1,m.el)); U.uHor.value.set(...sk(2,m.el)); U.uGlow.value.set(...sk(3,m.el));
  U.uCloudLit.value.set(...sk(4,m.el)); U.uCloudDark.value.set(...sk(5,m.el)); U.uNight.value=ss(-3,-13,m.el); U.uDisk.value=ss(-1.2,.5,m.el);
  U.uCloudT.value=t*.006+(j-7.95)*.42; U.uFog.value=lerp(.00026,.00016,ss(8,40,m.el)); U.uMist.value=.00040*ss(26,12,m.el)*ss(-6,4,m.el)*(j<12?1:.35)+.00018*U.uNight.value;
  U.uLamp.value=ss(2,-6,m.el);
  return {...m,jam:j,sunCol:sk(6,m.el),sunI:sk(7,m.el),amb:sk(8,m.el)}; }
export function buatLangit(){ const g=new THREE.SphereGeometry(30000,48,32); const m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:U,
  vertexShader:`varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99998;}`,
  fragmentShader:COMMON+/*glsl*/`varying vec3 vD;
  void main(){ vec3 d=normalize(vD); vec3 c=skyBase(d); 
   if(d.y>-.02){ float y=max(d.y,0.)+.09; vec2 p=d.xz/y*1.15; vec2 q=p+vec2(uCloudT*1.0,uCloudT*.35);
    float n=fbm2(q*1.1+fbm2(q*.55)*.9); float dens=smoothstep(.50-.10*uCloud,.80,n); float n2=fbm2((q+uSun.xz*.22)*1.1+fbm2(q*.55)*.9); float lit=clamp(.62+(n-n2)*2.6,0.,1.); float mu=max(dot(d,uSun),0.);
    float ci=fbm2(vec2(q.x*.35+q.y*.2,q.y*1.9)+31.+1.3*vec2(vn2(q*.7+5.),vn2(q*.7+19.))); float cir=smoothstep(.48,.85,ci)*.38;
    vec3 cl=mix(uCloudDark,uCloudLit,lit)*(1.+pow(mu,10.)*.9*uDisk); float fa=smoothstep(.0,.16,d.y);
    c=mix(c,mix(uHor,uCloudLit,.75),cir*fa); c=mix(c,cl,dens*fa*.9);
    c+=vec3(1.,.86,.62)*smoothstep(.99988,.99996,dot(d,uSun))*26.*uDisk*(1.-dens*.85);
    { float jr=1.-mu; c+=vec3(1.,.90,.74)*(exp(-jr*1500.)*2.6+exp(-jr*170.)*.50)*uDisk*(1.-dens*.45)*smoothstep(.10,.28,uSun.y); } // silau di sekeliling matahari siang
    if(uNight>.01){ vec3 sp=d*230.; vec3 id=floor(sp); float r=h31(id); float st=step(.9950,r)*smoothstep(.42,.05,length(fract(sp)-.5)); c+=vec3(.75,.85,1.)*st*uNight*(.25+.9*h31(id+3.))*(1.-dens)*smoothstep(.02,.3,d.y); } }
   if(uSkyMix<1.){ // langit mod imbasan: gelap dengan grid azimut
    float az=atan(d.z,d.x)*180./3.14159,el=asin(clamp(d.y,-1.,1.))*180./3.14159; vec2 g=vec2(az*max(.2,cos(el*.01745)),el)/10.; vec2 fw=max(fwidth(vec2(az,el)/10.),1e-4); vec2 l=abs(fract(vec2(az,el)/10.+.5)-.5)/fw; float gr=1.-min(min(l.x,l.y),1.);
    vec3 s=mix(vec3(.004,.016,.055),vec3(.001,.003,.012),smoothstep(0.,.5,d.y))+vec3(.03,.2,.55)*gr*.045*step(0.,d.y); vec3 sp=d*150.; s+=vec3(.2,.6,1.)*step(.996,h31(floor(sp)))*smoothstep(.4,.05,length(fract(sp)-.5))*.35*step(0.02,d.y);
    float a=max(d.y,0.); float e=uSkyMix*1.35-a-.15*vn2(d.xz*9.); float m=smoothstep(0.,.10,e); c=mix(s,c,m)+vec3(1.,.8,.45)*exp(-abs(e-.03)/.035)*1.1*step(.001,uSkyMix); }
   gl_FragColor=vec4(c,1.); }`}); const o=new THREE.Mesh(g,m); o.frustumCulled=false; o.renderOrder=-10; return o; }
