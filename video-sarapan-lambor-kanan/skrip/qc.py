# qc.py <v|h>: semakan fail akhir (hitam, beku, pengulangan, wajah vs teks)
import sys,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/731392810342/scratchpad/build'); cv2.setNumThreads(1)
S='/tmp/claude-0/s/731392810342/scratchpad/'; m=sys.argv[1]; f=sys.argv[2]
W,H=(1080,1920) if m=='v' else (1920,1080)
TX=({'v':[(.75,4.35,84,1250,925,1570),(5.15,10.1,84,1375,880,1560),(10.65,13.75,84,1340,790,1590),(60.9,66.1,140,1245,945,1540),(67,71.7,90,745,990,1160)],
     'h':[(.6,4.1,772,775,1490,1030),(5.15,10.1,120,835,880,1010),(10.65,13.75,120,855,1180,1010),(60.9,66.1,400,815,1520,1000),(67,71.7,300,395,1620,660)]})[m]
c=cv2.VideoCapture(f); n=int(c.get(7)); print(f.split('/')[-1],int(c.get(3)),int(c.get(4)),c.get(5),n)
k=.5; det=cv2.FaceDetectorYN.create(S+'models/yunet.onnx','',(int(W*k),int(H*k)),.72,.3,200); prev=None; fr_=[];blk=[];sig=[];hit=[];cut=[];run=0
for i in range(n):
    ok,im=c.read()
    if not ok: print('GAGAL baca',i); break
    g=cv2.cvtColor(cv2.resize(im,(W//12,H//12),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32); t=i/30
    if g.mean()<6: blk.append(i)
    if prev is not None:
        d=np.abs(g-prev).mean(); run=run+1 if d<.05 else 0
        if run==6: fr_.append(round(t,2))
    prev=g
    if i%6==0:
        im2=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); _,F=det.detect(im2); F=[] if F is None else F
        for a,b,x0,y0,x1,y1 in TX:
            if a<=t<=b and t<66.5:
                for q in F:
                    x,y,w,h=q[:4]/k
                    if min(x+w,x1)-max(x,x0)>0 and min(y+h,y1)-max(y,y0)>0: hit.append((round(t,1),int(x),int(y),int(w),int(h),round(float(q[14]),2)))
        s=cv2.resize(g,(16,16) ,interpolation=cv2.INTER_AREA); s=(s-s.mean())/(s.std()+1e-3); sig.append((t,s.ravel()))
print('hitam:',(blk[0]/30,blk[-1]/30,len(blk)) if blk else None,'| beku:',fr_,'| wajah bertindih teks:',hit[:12])
A=np.array([s for _,s in sig]); C=A@A.T/A.shape[1]; T=np.array([t for t,_ in sig]); r=[]
for i in range(len(T)):
    for j in range(i+1,len(T)):
        if T[j]-T[i]>13 and T[j]<70 and C[i,j]>.93: r.append((round(T[i],1),round(T[j],1),round(C[i,j],3)))
print('mirip (>13 s jarak):',sorted(r,key=lambda x:-x[2])[:8])
