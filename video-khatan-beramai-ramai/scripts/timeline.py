"""Master edit decision list (EDL). Shared by base render, overlay render, audio mix and docs.
Source timecodes refer to the original files in the Drive folder."""
FPS = 30
P = 'photo'; V = 'video'

# (kind, source, duration_s, extra)
#  photo extra: z=(zoom_start, zoom_end), c=((cx0,cy0),(cx1,cy1)) normalised focus, x=crossfade-in
#  video extra: ss=source in, speed, audio gain, x=crossfade-in
SHOTS = [
    # ---------- OPENING HOOK 0:00-0:12
    (P, 'IMG_5191', 4.2, dict(z=(1.18, 1.05), c=((.55, .35), (.5, .42)), x=0)),
    (P, 'IMG_5208', 3.2, dict(z=(1.0, 1.12), c=((.4, .4), (.35, .35)), x=.4)),
    (P, 'IMG_5101', 3.0, dict(z=(1.12, 1.0), c=((.55, .45), (.5, .5)), x=.4)),
    (P, 'IMG_5099', 2.6, dict(z=(1.0, 1.1), c=((.5, .4), (.45, .38)), x=.4)),
    # ---------- SEG 1  MENYANTUNI MASYARAKAT 0:12-0:40
    (V, 'IMG_5041', 6.0, dict(ss=0.0, speed=0.8, gain=0, x=.5)),
    (P, 'IMG_5042', 3.0, dict(z=(1.0, 1.1), c=((.5, .45), (.55, .4)), x=.4)),
    (P, 'IMG_5044', 3.0, dict(z=(1.1, 1.0), c=((.5, .4), (.5, .45)), x=.4)),
    (P, 'IMG_5054', 3.2, dict(z=(1.0, 1.12), c=((.5, .45), (.5, .4)), x=.4)),
    (P, 'IMG_5057', 3.0, dict(z=(1.08, 1.0), c=((.5, .45), (.5, .5)), x=.4)),
    (P, 'IMG_5058', 2.8, dict(z=(1.0, 1.08), c=((.5, .45), (.5, .45)), x=.4)),
    (P, 'IMG_5043', 3.0, dict(z=(1.12, 1.0), c=((.55, .35), (.5, .45)), x=.4)),
    # ---------- SEG 2  MOMEN MESRA & SPONTAN 0:40-1:20
    (V, 'IMG_5087', 9.6, dict(ss=6.6, speed=1.0, gain=.45, x=.5)),
    (P, 'IMG_5088', 2.2, dict(z=(1.0, 1.06), c=((.5, .4), (.5, .4)), x=.25)),
    (P, 'IMG_5089', 2.2, dict(z=(1.03, 1.09), c=((.5, .4), (.5, .4)), x=.25)),
    (P, 'IMG_5090', 2.2, dict(z=(1.06, 1.12), c=((.5, .4), (.5, .4)), x=.25)),
    (P, 'IMG_5091', 2.6, dict(z=(1.0, 1.1), c=((.45, .45), (.45, .45)), x=.25)),
    (V, 'IMG_5145', 15.7, dict(ss=0.0, speed=1.0, gain=1.0, x=.4)),
    (P, 'IMG_5188', 2.6, dict(z=(1.0, 1.08), c=((.5, .4), (.55, .35)), x=.4)),
    (P, 'IMG_5189', 2.6, dict(z=(1.08, 1.0), c=((.6, .3), (.55, .35)), x=.4)),
    # ---------- SEG 3  NILAI SEBUAH KEHADIRAN (editorial kinetic text) 1:20-1:55
    (P, 'IMG_5179', 5.6, dict(z=(1.0, 1.14), c=((.55, .45), (.5, .42)), x=.6)),
    (P, 'IMG_5178', 4.0, dict(z=(1.12, 1.02), c=((.5, .45), (.5, .45)), x=.5)),
    (P, 'IMG_5203', 4.0, dict(z=(1.0, 1.1), c=((.5, .35), (.5, .35)), x=.5)),
    (P, 'IMG_5205', 4.0, dict(z=(1.1, 1.0), c=((.5, .35), (.5, .4)), x=.5)),
    (P, 'IMG_5206', 4.0, dict(z=(1.0, 1.1), c=((.4, .35), (.4, .35)), x=.5)),
    (P, 'IMG_5224', 4.0, dict(z=(1.0, 1.1), c=((.5, .45), (.5, .5)), x=.5)),
    (P, 'IMG_5225', 4.0, dict(z=(1.1, 1.0), c=((.5, .45), (.5, .45)), x=.5)),
    (P, 'IMG_5226', 4.0, dict(z=(1.0, 1.08), c=((.5, .4), (.5, .4)), x=.5)),
    # ---------- SEG 4  PENGHARGAAN & PENUTUP 1:55-2:28
    (P, 'IMG_5093', 2.8, dict(z=(1.0, 1.08), c=((.45, .4), (.45, .4)), x=.4)),
    (P, 'IMG_5096', 2.8, dict(z=(1.08, 1.0), c=((.45, .45), (.45, .45)), x=.4)),
    (P, 'IMG_5098', 2.8, dict(z=(1.0, 1.08), c=((.5, .45), (.5, .4)), x=.4)),
    (P, 'IMG_5214', 2.8, dict(z=(1.08, 1.0), c=((.5, .4), (.5, .45)), x=.4)),
    (P, 'IMG_5215', 2.8, dict(z=(1.0, 1.08), c=((.45, .4), (.45, .4)), x=.4)),
    (P, 'IMG_5204', 2.8, dict(z=(1.08, 1.0), c=((.5, .4), (.5, .4)), x=.4)),
    (P, 'IMG_5192', 10.5, dict(z=(1.0, 1.16), c=((.6, .3), (.62, .25)), x=.5)),
    (P, 'IMG_5207', 6.5, dict(z=(1.05, 1.12), c=((.5, .4), (.5, .4)), x=.8, endcard=True)),
]

def layout():
    """Return list of (start, dur, shot) with crossfade overlaps applied."""
    out, t = [], 0.0
    for kind, src, dur, ex in SHOTS:
        x = ex.get('x', 0)
        start = max(0.0, t - x) if out else 0.0
        out.append((start, dur, (kind, src, dur, ex)))
        t = start + dur
    return out, t

if __name__ == '__main__':
    L, total = layout()
    for s, d, (k, src, _, ex) in L:
        print(f"{s:7.2f} {s+d:7.2f}  {k:5s} {src}")
    print('TOTAL', total)
