import json,sys
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[2],device="cpu",compute_type="int8",cpu_threads=4)
import wave,numpy as np
wf=wave.open(sys.argv[1]);a=np.frombuffer(wf.readframes(wf.getnframes()),dtype=np.int16).astype(np.float32)/32768.0
segs,info=m.transcribe(a,language="ms",word_timestamps=True,vad_filter=True,beam_size=5,
  initial_prompt="Kursus umrah. Rukun umrah, wajib umrah, niat ihram, miqat, larangan ihram, tawaf, saie, tahallul, tertib, dam, Hajarul Aswad, Safa, Marwah.")
out=[]
for s in segs:
    out.append({"start":round(s.start,2),"end":round(s.end,2),"text":s.text.strip(),"words":[{"w":w.word,"s":round(w.start,2),"e":round(w.end,2),"p":round(w.probability,2)} for w in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}",flush=True)
json.dump(out,open(sys.argv[3],"w"),ensure_ascii=False,indent=1)
