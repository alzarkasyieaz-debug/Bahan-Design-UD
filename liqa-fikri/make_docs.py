"""Jana SRT + senarai petikan daripada timeline.py"""
import timeline as TL
def ts(x):
    h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"
L=[]
for i,line in enumerate(TL.SUBS):
    a=line[0][0]; b=line[-1][1]+0.3
    if i+1<len(TL.SUBS): b=min(b, TL.SUBS[i+1][0][0]-0.02)
    L.append(f"{i+1}\n{ts(a)} --> {ts(b)}\n{' '.join(w.lstrip('*') for _,_,w in line)}\n")
open("out/Liqa_Fikri_PAS_Parit.srt","w").write("\n".join(L))
print("\n".join(L))
