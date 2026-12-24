import sys,os,subprocess,glob,json
import numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from edl import SH,FPS
S='/tmp/claude-0/s/731392810342/scratchpad/'; cv2.setNumThreads(1)
def ease(u): return u*u*(3-2*u)
def key(K,t):
    if t<=K[0][0]: return np.array(K[0][1:])
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); u=ease(u) if len(K)>2 else .15*ease(u)+.85*u
            return (1-u)*np.array(a[1:])+u*np.array(b[1:])
    return np.array(K[-1][1:])
def smooth_key(K,t,w=.22):   # haluskan simpulan keyframe
    ts=np.linspace(-w,w,7); g=np.exp(-(ts/w*1.3)**2); return sum(x*key(K,t+dt) for x,dt in zip(g,ts))/g.sum()
def local_lift(f,a):
    # angkat bayang tempatan (wajah membelakangkan cahaya) dengan peta gandaan terpandu-tepi
    h,w=f.shape[:2]; s=cv2.resize(f,(w//6,h//6),interpolation=cv2.INTER_AREA)
    L=.114*s[...,0]+.587*s[...,1]+.299*s[...,2]
    r=(25,25); m=cv2.blur(L,r); c=cv2.blur(L*L,r)-m*m; k=c/(c+.006); b=m-k*m
    base=cv2.blur(k,r)*L+cv2.blur(b,r)
    g=1+a*np.exp(-(np.clip(base,0,1)/.40)**2.2)
    return f*cv2.resize(g,(w,h),interpolation=cv2.INTER_LINEAR)[...,None]
def tone(f,wb,a):
    f=local_lift(f,a) if a>0 else f
    f[...,2]*=wb[0]; f[...,0]*=wb[1]
    f=np.where(f>.78,.78+.22*np.tanh((f-.78)/.27),f)      # bahu lembut, elak highlight terbakar
    return f
def enc(path,W,H):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-',
      '-vf',f'lut3d={S}build/film.cube,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-threads','1',path],stdin=subprocess.PIPE)
def stab_offsets(src,a,n,strength):
    c=cv2.VideoCapture(S+f'work/proxy/IMG_{src}.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES,int(round(a*FPS)))
    prev=None; T=[(0,0,0)]
    for i in range(n):
        ok,im=c.read()
        if not ok: T.append(T[-1]); continue
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        if prev is not None:
            p=cv2.goodFeaturesToTrack(prev,300,.01,12); q,st,_=cv2.calcOpticalFlowPyrLK(prev,g,p,None,winSize=(31,31),maxLevel=4)
            ok2=st.ravel()==1; M,_=cv2.estimateAffinePartial2D(p[ok2],q[ok2],ransacReprojThreshold=2.5)
            if M is None: M=np.eye(2,3)
            T.append((T[-1][0]+M[0,2]+(M[0,0]-1)*270-M[1,0]*480*1.0, T[-1][1]+M[1,2]+M[1,0]*270+(M[0,0]-1)*480, T[-1][2]+np.arctan2(M[1,0],M[0,0])))
        prev=g
    T=np.array(T[:n]); sg=FPS*.42; k=np.arange(-60,61); G=np.exp(-k**2/(2*sg*sg)); G/=G.sum()
    sm=np.stack([np.convolve(np.pad(T[:,j],60,mode='reflect',reflect_type='odd'),G,'valid') for j in range(3)],1)
    d=(T-sm)*strength; lim=(13,22,.02)
    for j in range(3): d[:,j]=lim[j]*np.tanh(d[:,j]/lim[j])
    return d   # px pada proksi 540x960
def video(s,mode,W,H,preview=0):
    n=int(round((s['d']+s.get('tail',0))*FPS)); K=s[mode]; fmin=min(k[3] for k in K)
    dw=min(2160,int(np.ceil(W/fmin/2)*2)); dh=int(round(dw*16/9/2)*2)
    d=stab_offsets(s['src'],s['a'],n,s.get('stab',.85))
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f"{s['a']:.4f}",'-i',glob.glob(S+f"src/IMG_{s['src']}*.MOV")[0],'-an','-vf',f'fps=30,scale={dw}:{dh}:flags=lanczos,format=bgr24','-frames:v',str(n),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    last=None; q=dw/540
    for i in range(n):
        b=p.stdout.read(dw*dh*3)
        if len(b)==dw*dh*3: last=np.frombuffer(b,np.uint8).reshape(dh,dw,3)
        if preview and i%preview: continue
        cx,cy,f=smooth_key(K,i/FPS); sc=f*dw/W; ang=d[i,2]
        X=cx*dw+d[i,0]*q; Y=cy*dh+d[i,1]*q
        hw=W*sc/2+6; hh=H*sc/2+6; X=np.clip(X,hw,dw-hw) if 2*hw<dw else dw/2; Y=np.clip(Y,hh,dh-hh)
        co,si=np.cos(ang)*sc,np.sin(ang)*sc
        M=np.array([[co,-si,X-co*W/2+si*H/2],[si,co,Y-si*W/2-co*H/2]],np.float32)
        fr=cv2.warpAffine(last,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
        yield (np.clip(tone(fr.astype(np.float32)/255,s['wb'],s['lift']),0,1)*255+.5).astype(np.uint8)
    p.stdout.close(); p.wait()
def depth(src,im):
    c=S+f'build/depth_{src}.npy'
    if os.path.exists(c): return np.load(c)
    import onnxruntime as ort
    o=ort.SessionOptions(); o.intra_op_num_threads=4; m=ort.InferenceSession(S+'models/depth.onnx',o)
    h,w=im.shape[:2]; k=644/max(h,w); a,b=int(round(w*k/14)*14),int(round(h*k/14)*14)
    x=cv2.resize(im,(a,b),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    y=m.run(None,{m.get_inputs()[0].name:x})[0].squeeze()
    y=(y-np.percentile(y,2))/(np.percentile(y,98)-np.percentile(y,2)); y=np.clip(y,0,1).astype(np.float32)
    y=cv2.GaussianBlur(cv2.dilate(y,np.ones((7,7))),(0,0),4.5); np.save(c,y); return y
def photo(s,mode,W,H,preview=0):
    im=cv2.imread(sorted(glob.glob(S+f"src/IMG_{s['src']}*.JPG"))[0]); h,w=im.shape[:2]; D=depth(s['src'],im)
    n=int(round((s['d']+s.get('tail',0))*FPS)); K=s[mode]; T=n/FPS
    fmin=min(k[3] for k in K); k0=min(1.,(W/fmin)*1.05/w)
    if k0<1: im=cv2.resize(im,None,fx=k0,fy=k0,interpolation=cv2.INTER_AREA)
    h,w=im.shape[:2]; im=tone(im.astype(np.float32)/255,s['wb'],s['lift']); im=(np.clip(im,0,1)*255+.5).astype(np.uint8)
    D=cv2.resize(D,(w,h),interpolation=cv2.INTER_CUBIC)
    gx,gy=np.meshgrid(np.arange(W,dtype=np.float32)-W/2+.5,np.arange(H,dtype=np.float32)-H/2+.5); px,py=s['par']
    for i in range(n):
        if preview and i%preview: continue
        cx,cy,f=smooth_key(K,i/FPS); sc=f*w/W; u=(i/FPS)/T-.5
        ax=abs(px)*sc*.5+3; ay=abs(py)*sc*.5+3
        X=np.clip(cx*w,W*sc/2+ax,w-W*sc/2-ax) if W*sc+2*ax<w else w/2; Y=np.clip(cy*h,H*sc/2+ay,h-H*sc/2-ay) if H*sc+2*ay<h else h/2
        mx=np.float32(X+gx*sc); my=np.float32(Y+gy*sc); d=cv2.remap(D,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.5
        yield cv2.remap(im,np.float32(mx+d*px*u*sc*2),np.float32(my+d*py*u*sc*2),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
SZ={'v':(1080,1920),'h':(1920,1080)}
def prep():
    for a,b in zip(SH,SH[1:]): a['tail']=(b.get('xf',0)+1)/FPS
prep()
if __name__=='__main__':
    ids,mode=sys.argv[1].split(','),sys.argv[2]; W,H=SZ[mode]
    for s in SH:
        if s['id'] not in ids: continue
        o=S+f"build/shots/{mode}_{s['id']}.mp4"; e=enc(o+'.tmp.mp4',W,H)
        for fr in (video if s['k']=='video' else photo)(s,mode,W,H): e.stdin.write(fr.tobytes())
        e.stdin.close(); assert e.wait()==0; os.replace(o+'.tmp.mp4',o); print(mode,s['id'],flush=True)
