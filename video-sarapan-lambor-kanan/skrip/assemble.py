# assemble.py <v|h> <f0> <f1> <out.mp4>   atau   assemble.py <v|h> still t1,t2,.. <out.jpg>
import sys,os,subprocess
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from edl import SH,FPS,TOTAL
S='/tmp/claude-0/s/731392810342/scratchpad/'; cv2.setNumThreads(1)
mode=sys.argv[1]; W,H={'v':(1080,1920),'h':(1920,1080)}[mode]; NF=int(TOTAL*FPS)
CREAM=(252,243,226); GOLD=(226,182,108)
def font(n,size,w):
    f=ImageFont.truetype(S+'fonts/'+n+'-wght.ttf',size); f.set_variation_by_axes([w]); return f
def eo(u): u=min(max(u,0),1); return 1-(1-u)**3
def ss(u): u=min(max(u,0),1); return u*u*(3-2*u)
class Word:   # satu perkataan/garis: imej premultiplied + bayang lembut
    def __init__(s,x,y,rgb,a):
        s.x,s.y=x,y; p=26; a=np.pad(a,p); s.p=p; s.a=a; sh=cv2.GaussianBlur(a,(0,0),9)*.55+cv2.GaussianBlur(a,(0,0),2.2)*.35
        s.sh=np.clip(sh,0,1); s.c=np.float32(rgb[::-1])
def width(t,f,sp): return sum(f.getlength(c)+sp for c in t)-sp if sp else f.getlength(t)
def line(t,f,x,y,rgb,sp=0,align='l'):
    w=width(t,f,sp); x0=x if align=='l' else x-w/2 if align=='c' else x-w; out=[]; asc,desc=f.getmetrics()
    for wd in t.split(' '):
        ww=width(wd,f,sp); im=Image.new('L',(int(ww)+40,asc+desc+10)); d=ImageDraw.Draw(im); fx=x0-np.floor(x0)
        if sp:
            cx=10+fx
            for c in wd: d.text((cx,0),c,font=f,fill=255); cx+=f.getlength(c)+sp
        else: d.text((10+fx,0),wd,font=f,fill=255)
        out.append(Word(int(np.floor(x0))-10,y,rgb,np.float32(im)/255)); x0+=ww+(sp*2+f.getlength(' ') if sp else f.getlength(' '))
    return out
def put(fr,w,al,dy):
    if al<=.003: return
    h,wd=w.a.shape; x=w.x-w.p; yf=w.y-w.p+dy; y=int(np.floor(yf)); M=np.float32([[1,0,0],[0,1,yf-y]])
    a=cv2.warpAffine(w.a,M,(wd,h+1))*al; s=cv2.warpAffine(w.sh,M,(wd,h+1))*al*.8; h+=1
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+wd,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    a=a[y0-y:y1-y,x0-x:x1-x,None]; s=s[y0-y:y1-y,x0-x:x1-x,None]; r=fr[y0:y1,x0:x1]; r*=(1-s); r*=(1-a); r+=a*w.c
def rule(fr,x,y,L,al,u,c=GOLD,th=3,center=False):
    l=L*eo(u)
    if l<1 or al<=0: return
    x0=x-l/2 if center else x; a=int(x0); b=int(x0+l); r=fr[y:y+th,a:b]; r*=(1-al); r+=al*np.float32(c[::-1])
yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
xx=np.linspace(0,1,W,dtype=np.float32)[None,:,None]
def scrim(fr,al,a,b,mx=.62,xc=None,xw=.2):   # gradien gelap hangat, mula a hingga penuh b (pecahan tinggi)
    if al<=0: return
    g=np.clip((yy-a)/(b-a),0,1); g=g*g*(3-2*g); q=np.clip((yy-b)/(1-b),0,1); g=g*(1-.50*q*q*(3-2*q))*mx*al; g=g if xc is None else g*np.exp(-((xx-xc)/xw)**2); k=int(a*H); fr[k:]*=1-g[k:]; fr[k:]+=g[k:]*np.float32([10,16,26])
class Block:
    def __init__(s,t0,t1,lines,rules=(),scr=None,stag=.09,ld=.16,tin=.6,tout=.45,rise=20): s.__dict__.update(locals())
    def draw(s,fr,t):
        if t<s.t0 or t>s.t1: return
        out=1-ss((t-(s.t1-s.tout))/s.tout)
        if s.scr: scrim(fr,ss((t-s.t0)/.7)*out,*s.scr)
        for (x,y,L,d,c) in s.rules: rule(fr,x,y,L,.95*out*ss((t-s.t0-d)/.3),(t-s.t0-d)/.8,center=c)
        for i,l in enumerate(s.lines):
            for j,w in enumerate(l):
                u=(t-s.t0-i*s.ld-j*s.stag)/s.tin; put(fr,w,ss(u)*out,s.rise*(1-eo(u)))
PF,PI,CI,JO='PlayfairDisplay','PlayfairDisplay-Italic','CormorantGaramond-Italic','Jost'
if mode=='v':
    X=84
    B=[Block(.75,4.35,[line('Sarapan Pagi',font(PF,104,560),X,1244,CREAM),line('Bersama Masyarakat',font(PF,84,480),X,1372,CREAM),line('Lambor Kanan, Parit',font(JO,42,420),X+2,1508,CREAM,3)],[(X+2,1492,150,.5,False)],(.52,.76,.64)),
       Block(5.15,10.1,[line('Gerai Lambor Kanan',font(PF,82,540),X,1366,CREAM),line('Belakang Masjid Lambor',font(JO,42,420),X+2,1500,CREAM,3)],[(X+2,1484,150,.4,False)],(.56,.78,.68)),
       Block(10.65,13.75,[line('YB Ustaz Muhammad',font(PF,70,560),X,1330,CREAM),line('Ismi Mat Taib',font(PF,70,560),X,1412,CREAM),line('Ahli Parlimen Parit',font(JO,40,420),X+2,1538,CREAM,3)],[(X+2,1520,150,.35,False)],(.54,.78,.70),stag=.07,ld=.12),
       Block(60.9,66.1,[line('Secawan minuman,',font(PI,74,440),W/2,1236,CREAM,0,'c'),line('sepiring sarapan dan',font(PI,74,440),W/2,1334,CREAM,0,'c'),line('secebis cerita kehidupan.',font(PI,74,440),W/2,1432,CREAM,0,'c')],[],(.48,.76,.70),stag=.16,ld=.55,tin=.8,tout=.6),
       Block(67.0,71.7,[line('YB USTAZ',font(JO,40,450),W/2,742,GOLD,12,'c'),line('MUHAMMAD ISMI',font(PF,96,560),W/2,806,CREAM,3,'c'),line('MAT TAIB',font(PF,96,560),W/2,924,CREAM,3,'c'),line('Ahli Parlimen Parit',font(JO,46,400),W/2,1094,CREAM,4,'c')],[(W/2,1070,190,.7,True)],None,stag=.12,ld=.2,tin=.8,tout=.7)]
else:
    X=120
    B=[Block(.6,4.1,[line('Sarapan Pagi',font(PF,84,560),772,758,CREAM),line('Bersama Masyarakat',font(PF,68,480),772,862,CREAM),line('Lambor Kanan, Parit',font(JO,36,420),774,980,CREAM,3)],[(774,964,150,.4,False)],(.50,.80,.80,.585,.26),stag=.07,ld=.12),
       Block(5.15,10.1,[line('Gerai Lambor Kanan',font(PF,78,540),X,828,CREAM),line('Belakang Masjid Lambor',font(JO,38,420),X+2,954,CREAM,3)],[(X+2,940,150,.4,False)],(.56,.88,.72)),
       Block(10.65,13.75,[line('YB Ustaz Muhammad Ismi Mat Taib',font(PF,62,560),X,850,CREAM),line('Ahli Parlimen Parit',font(JO,38,420),X+2,960,CREAM,3)],[(X+2,944,150,.35,False)],(.58,.88,.72),stag=.07,ld=.12),
       Block(60.9,66.1,[line('Secawan minuman, sepiring sarapan',font(PI,64,440),W/2,812,CREAM,0,'c'),line('dan secebis cerita kehidupan.',font(PI,64,440),W/2,900,CREAM,0,'c')],[],(.54,.84,.74),stag=.16,ld=.8,tin=.8,tout=.6),
       Block(67.0,71.7,[line('YB USTAZ',font(JO,34,450),W/2,392,GOLD,12,'c'),line('MUHAMMAD ISMI MAT TAIB',font(PF,82,560),W/2,446,CREAM,3,'c'),line('Ahli Parlimen Parit',font(JO,40,400),W/2,600,CREAM,4,'c')],[(W/2,578,190,.7,True)],None,stag=.12,ld=.25,tin=.8,tout=.7)]
gx,gy=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); VIG=(1-.17*np.clip((gx**2+gy**2)/2-.18,0,1)**1.2)[...,None]
rng=np.random.default_rng(7); GR=[cv2.GaussianBlur(rng.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),.75)*2.3 for _ in range(3)]
def finish(fr,t,i):
    s=cv2.resize(fr,(W//8,H//8),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(np.clip(s-178,0,None),(0,0),9)       # bloom halus
    fr+=cv2.resize(s,(W,H))*np.float32([.10,.13,.16]); fr*=VIG
    if t>66.0:                                  # pudar fokus perlahan untuk kad identiti
        u=ss((t-66.0)/1.3)
        if u>0:
            k=.5; sm=cv2.resize(fr,(int(W*k)//2,int(H*k)//2),interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),.6+6.2*u); fr=fr*(1-min(1,u*2.2))+cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC)*min(1,u*2.2)
            fr*=1-.60*u; fr+=np.float32([4,7,11])*u
    for b in B: b.draw(fr,t)
    g=GR[i%3]; a,b_=(i*37)%64,(i*53)%64; fr+=g[a:a+H,b_:b_+W,None]
    fr*=1-ss((t-71.0)/1.2)
    return (np.clip(fr,0,255)+.5).astype(np.uint8)
class Rd:
    def __init__(s,id,k): s.k=k; s.p=subprocess.Popen(['ffmpeg','-v','quiet','-threads','1','-ss',f'{max(0,(k-.3)/FPS):.5f}','-i',S+f'build/shots/{mode}_{id}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); s.last=None
    def get(s,k):
        while s.k<=k:
            b=s.p.stdout.read(W*H*3)
            if len(b)<W*H*3: assert s.last is not None and k-s.k<2,('bingkai habis',s.k,k); break
            s.last=b; s.k+=1
        return np.frombuffer(s.last,np.uint8).reshape(H,W,3).astype(np.float32)
    def close(s): s.p.stdout.close(); s.p.terminate(); s.p.wait()
def frames(f0,f1):
    R={}; st=[round(s['t']*FPS) for s in SH]
    for i in range(f0,f1):
        n=max(j for j,a in enumerate(st) if a<=i); k=i-st[n]; xf=SH[n].get('xf',0) if n else 0
        need={n}|({n-1} if k<xf else set())
        for j in list(R):
            if j not in need: R.pop(j).close()
        for j in need:
            if j not in R: R[j]=Rd(SH[j]['id'],i-st[j])
        fr=R[n].get(k)
        if k<xf: u=ss((k+1)/(xf+1)); fr=R[n-1].get(i-st[n-1])*(1-u)+fr*u
        yield finish(fr,i/FPS,i)
    for r in R.values(): r.close()
if __name__=='__main__':
    if sys.argv[2]=='still':
        C=[next(frames(round(float(t)*FPS),round(float(t)*FPS)+1)) for t in sys.argv[3].split(',')]
        h=700 if mode=='v' else 430; C=[cv2.resize(c,(int(W*h/H),h),interpolation=cv2.INTER_AREA) for c in C]; n=5 if mode=='v' else 3
        while len(C)%n: C.append(C[0]*0)
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack(C[i:i+n]) for i in range(0,len(C),n)]),[1,90])
    else:
        a,b=int(sys.argv[2]),min(int(sys.argv[3]),NF)
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','9','-threads','2',sys.argv[4]],stdin=subprocess.PIPE)
        for fr in frames(a,b): e.stdin.write(fr.tobytes())
        e.stdin.close(); assert e.wait()==0; print('ok',mode,a,b,flush=True)
