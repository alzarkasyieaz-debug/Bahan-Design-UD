"""Eksport deliverables daripada data penyegerakan:
 - deliverables/UMRAH_MASTERCLASS_SUBTITLE.srt   (masa OUTPUT video akhir)
 - deliverables/SLIDE_CONTENT_MAPPING.json
 - deliverables/MOTION_GRAPHIC_TIMELINE.json
 - deliverables/VISUAL_STORYBOARD.html (menggunakan out/storyboard/*.jpg jika ada)
"""
import json, os, html
ROOT = os.path.join(os.path.dirname(__file__), '..')
D = lambda *p: os.path.join(ROOT, *p)
FPS, COVER = 30, 3 * 30
OPEN = COVER + 12 * 30
edl = json.load(open(D('src/data/edl.json')))
subs = json.load(open(D('src/data/subtitles.json')))
tl = json.load(open(D('src/data/timeline.json')))
items = tl['items']

pieces, acc = [], OPEN
for r in edl:
    sf = round(r['s'] * FPS); fr = round(r['e'] * FPS) - sf
    pieces.append((r['s'], r['e'], acc, fr)); acc += fr
SPEECH_END = acc; TOTAL = SPEECH_END + 20 * FPS

def s2o(t):
    for s, e, o, fr in pieces:
        if t < s: return o
        if t <= e: return o + round((t - s) * FPS)
    return SPEECH_END
def tc(fr, sep=','):
    ms = round(fr / FPS * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02}{sep}{ms:03}'
def mmss(fr): s = fr / FPS; return f'{int(s // 60):02}:{s % 60:05.2f}'
os.makedirs(D('deliverables'), exist_ok=True)

# --- SRT ---
out = []
for i, c in enumerate(subs, 1):
    a, b = s2o(c['s']), s2o(c['e'])
    if b <= a: b = a + 15
    rows = {}
    for w, ln in zip(c['words'], c['lines']): rows.setdefault(ln, []).append(w['w'])
    out.append(f"{i}\n{tc(a)} --> {tc(b)}\n" + '\n'.join(' '.join(rows[k]) for k in sorted(rows)) + '\n')
open(D('deliverables/UMRAH_MASTERCLASS_SUBTITLE.srt'), 'w').write('\n'.join(out))

# transkrip per segmen untuk pemetaan
tr = json.load(open(D('deliverables/TRANSCRIPT_WITH_TIMESTAMP.json')))['segments']
def said(a, b): return ' '.join(s['text'] for s in tr if s['end'] > a and s['start'] < b)

LAYOUT = {'A': 'A — Full Speaker', 'B': 'B — Speaker 35% + Slaid 65%', 'C': 'C — Full Screen Slide Motion (voice-over)', 'D': 'D — Picture-in-Picture', 'E': 'E — Cinematic B-Roll', 'F': 'F — Doa & Dalil (teks Arab)'}
def mg(sc):
    k = sc['kind']
    if k == 'board': return 'Animated Slide Reveal + Progressive Card Reveal + Dynamic Highlight' + (' + Focus Panel (simulasi mini)' if sc.get('active', -1) >= 0 else '') + (' + Legenda rukun/wajib' if 'legend' in sc else '')
    if k == 'item': return f"Kinetic Typography + Simulasi SVG animasi ({items[sc['idx']]['name']}) + foto slaid (Ken Burns)"
    if k == 'compare': return 'Animated Comparison (kad 3D berputar) Rukun vs Wajib'
    if k == 'miqat': return 'Info Miqat: radar animasi 5 lokasi (pin pop + gelombang), kad Makani/Zamani, foto masjid miqat'
    if k == 'dalil': return 'Kinetic Typography terjemahan dalil + penanda bacaan ayat + Islamic Geometric Background'
    if k == 'niat': return 'Elegant Arabic Typography + Word Highlight mengikut bacaan + Islamic Geometric Background'
    return 'Cinematic framing, punch-in pada jump cut, color grade ringan'

mapping = []
for i, sg in enumerate(tl['segs']):
    sc = sg['scene']; a, b = s2o(sg['s']), s2o(sg['e'])
    act = sc.get('idx', sc.get('active', -1))
    mapping.append({
        'segment': i + 1, 'slide_number': 12, 'slide_title': 'Rukun & Wajib Umrah — Tujuh perkara utama',
        'source_start_s': sg['s'], 'source_end_s': sg['e'], 'output_start': mmss(a), 'output_end': mmss(b),
        'speaker_transcript': said(sg['s'], sg['e']),
        'matching_slide_content': (items[act]['name'] + ' — ' + items[act]['desc']) if isinstance(act, int) and act >= 0 else sg.get('note', 'Papan 7 perkara: ' + ', '.join(x['name'] for x in items)),
        'highlight_keywords': sg.get('keywords', []), 'visual_layout': LAYOUT[sg['layout']], 'motion_graphic_type': mg(sc),
        'animation_trigger': sg.get('trigger', f"Ucapan pada {sg['s']:.1f}s sumber"), 'transition_type': 'Peralihan susun atur lancar 12 bingkai (morph bingkai penceramah) + Light Sweep + whoosh lembut',
        'review_flag': sg.get('review'),
    })
json.dump({'source_slide': 'https://claude.ai/artifact/8S4WyvfLMJq73Moahs98oE#s12 (slaid asal Darul Mubarak no. 18)', 'fps': FPS, 'segments': mapping},
          open(D('deliverables/SLIDE_CONTENT_MAPPING.json'), 'w'), ensure_ascii=False, indent=1)

# --- Motion graphic timeline ---
ev = [{'t_out': mmss(0), 'layer': 'Cover', 'event': 'Cover video (reka bentuk thumbnail) 3 s, pudar + whoosh', 'dur_s': 3},
      {'t_out': mmss(COVER), 'layer': 'Opening', 'event': 'Pembukaan sinematik: Kaabah Ken Burns, partikel emas, tajuk 3D, light sweep', 'dur_s': 12}]
for i, t in enumerate(tl['reveal']):
    if t < 9000: ev.append({'t_out': mmss(s2o(t)), 't_src': t, 'layer': 'Board', 'event': f"Kad {i + 1} '{items[i]['name']}' muncul (spring pop) + chime"})
for sg in tl['segs']:
    ev.append({'t_out': mmss(s2o(sg['s'])), 't_src': sg['s'], 'layer': 'Layout', 'event': f"{LAYOUT[sg['layout']]} · {mg(sg['scene'])}"})
for t in tl['niat_words']: ev.append({'t_out': mmss(s2o(t)), 't_src': t, 'layer': 'Arabic', 'event': 'Serlah perkataan lafaz niat'})
ev.append({'t_out': mmss(s2o(tl['lower_third'][0])), 'layer': 'Lower third', 'event': 'Nama penceramah & organisasi'})
for k, p in enumerate(pieces[1:], 1): ev.append({'t_out': mmss(p[2]), 'layer': 'Edit', 'event': f'Jump cut #{k} (punch-in berselang)'})
ev.append({'t_out': mmss(SPEECH_END), 'layer': 'Closing', 'event': 'Rumusan animasi (senarai semak 7 perkara) + outro'})
ev.sort(key=lambda e: e['t_out'])
json.dump({'fps': FPS, 'total_frames': TOTAL, 'total': mmss(TOTAL), 'speech_end': mmss(SPEECH_END), 'events': ev},
          open(D('deliverables/MOTION_GRAPHIC_TIMELINE.json'), 'w'), ensure_ascii=False, indent=1)

# --- Storyboard HTML ---
rows = []
for m, sg in zip(mapping, tl['segs']):
    a = s2o(sg['s']); b = s2o(sg['e']); mid = (a + b) // 2
    img = f'storyboard/seg{m["segment"]:02}.jpg'
    has = os.path.exists(D('deliverables', img))
    flag = f'<div class="flag">⚠ {html.escape(m["review_flag"])}</div>' if m['review_flag'] else ''
    rows.append(f'<tr><td class="n">{m["segment"]}</td><td>{("<img src=" + chr(34) + img + chr(34) + ">") if has else "—"}<div class="tc">{m["output_start"]} → {m["output_end"]}<br><small>sumber {sg["s"]:.1f}–{sg["e"]:.1f}s · bingkai {mid}</small></div></td>'
                f'<td><b>{html.escape(m["visual_layout"])}</b><br>{html.escape(m["motion_graphic_type"])}</td><td>{html.escape(m["matching_slide_content"])}</td><td class="tr">{html.escape(m["speaker_transcript"])}{flag}</td></tr>')
page = f'''<!DOCTYPE html><html lang="ms"><head><meta charset="utf-8"><title>Visual Storyboard — Umrah Masterclass · Rukun & Wajib Umrah</title>
<style>body{{margin:0;background:#040818;color:#f4f1e8;font:15px/1.5 Inter,system-ui,sans-serif}}header{{padding:32px 40px;background:linear-gradient(120deg,#081131,#0b3b4a)}}h1{{margin:0;font:800 32px Poppins,sans-serif;color:#f2c46d}}
p{{color:#b6c2dc;margin:6px 0 0}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid rgba(120,170,255,.18);padding:14px;vertical-align:top;text-align:left}}th{{background:#0d1a45;color:#2ef2b0;font:700 13px Rajdhani,sans-serif;letter-spacing:.15em;text-transform:uppercase;position:sticky;top:0}}
img{{width:384px;border-radius:10px;border:1px solid rgba(242,196,109,.45);display:block}}.tc{{color:#f2c46d;font-weight:700;margin-top:6px}}.tc small{{color:#b6c2dc;font-weight:400}}.n{{font:800 28px Poppins,sans-serif;color:#2ef2b0}}.tr{{color:#d7deeb;max-width:520px}}.flag{{margin-top:8px;color:#fb7185;font-weight:700}}</style></head><body>
<header><h1>Visual Storyboard — UMRAH MASTERCLASS · Slaid 12: Rukun & Wajib Umrah</h1><p>{len(mapping)} segmen · jumlah {mmss(TOTAL)} · 1920×1080 · 30 fps · Sumber slaid: KURSUS UMRAH INTERAKTIF (slaid #12). Masa output selepas jump cut.</p></header>
<table><tr><th>#</th><th>Bingkai & masa</th><th>Susun atur / motion</th><th>Kandungan slaid</th><th>Ucapan penceramah</th></tr>{''.join(rows)}</table></body></html>'''
open(D('deliverables/VISUAL_STORYBOARD.html'), 'w').write(page)
print('SRT', len(subs), 'cue; segmen', len(mapping), '; jumlah', mmss(TOTAL))
print('MIDFRAMES', ' '.join(str((s2o(sg['s']) + s2o(sg['e'])) // 2) for sg in tl['segs']))
