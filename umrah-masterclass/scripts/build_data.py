"""Bina data penyegerakan daripada transkrip Whisper (faster-whisper large-v3, word timestamps).
Input : data/whisper_raw.json (segmen + perkataan)
Output: src/data/edl.json            — julat sumber dikekalkan (jump cut jeda > GAP)
        src/data/subtitles.json      — cue sari kata (≤2 baris) dalam masa SUMBER
        deliverables/TRANSCRIPT_WITH_TIMESTAMP.json
Pembetulan ejaan istilah (bukan maksud) disenaraikan dalam FIX dan dilaporkan."""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(__file__), '..')
RAW = os.path.join(ROOT, 'data', 'whisper_raw.json')
segs = json.load(open(RAW))
GAP, PAD = 0.75, 0.22
# Julat yang TIDAK boleh dipotong walaupun Whisper tidak menangkap perkataan (cth. bacaan ayat Arab 316.3–318.6 s)
PROTECT = [(315.9, 318.9)]
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 352.4

# Pembetulan ejaan istilah lazim yang tersalah dengar oleh ASR (tidak mengubah maksud)
FIX = {
    'jumat-jumat': 'jemaah-jemaah', 'jumat': 'jemaah', 'perempuan': 'puan-puan',
    'makan ni': 'makani', "safa'i": 'Safa', "sa'i": 'sa‘ie', 'zaman ni': 'zamani', 'Mengelengi': 'Mengelilingi', 'demiqad': 'di miqat', 'miqad': 'miqat', 'haji-haja': 'haji-hajah', "Ka'bah": 'Kaabah', 'Hajar al-Aswad': 'Hajarul Aswad',
    'Nawaitul': 'Nawaitul', 'insyaAllah': 'insya-Allah',
}
KEY = ['rukun', 'wajib', 'niat', 'ihram', 'miqat', 'larangan', 'tawaf', 'saie', "sa'ie", 'sai', 'tahallul', 'tertib', 'dam', 'umrah',
       'safa', 'marwah', 'bercukur', 'bergunting', 'hajarul', 'aswad', 'tujuh', 'makani', 'zamani', 'sah', 'kaabah']

def fixtxt(s):
    for a, b in FIX.items():
        s = re.sub(r'\b' + re.escape(a) + r'\b', b, s)
    return s

words = []
for sg in segs:
    for w in sg['words']:
        t = w['w'].strip()
        if not t: continue
        # gabung token sambungan (-tuan, 'i, 'ala) dengan perkataan sebelumnya
        if words and (t[0] in "-'’" or (t in ',.?!')):
            words[-1]['w'] += t; words[-1]['e'] = w['e']; continue
        words.append({'w': t, 's': w['s'], 'e': w['e'], 'p': w['p']})
# gabung pembetulan dua-perkataan
i = 0; out = []
while i < len(words):
    w = dict(words[i])
    if i + 1 < len(words):
        pair = (w['w'] + ' ' + words[i + 1]['w']).strip(',.?')
        for a, b in FIX.items():
            if ' ' in a and pair.lower() == a:
                w = {'w': b + words[i + 1]['w'][len(words[i + 1]['w'].rstrip(',.?')):], 's': w['s'], 'e': words[i + 1]['e'], 'p': w['p']}
                i += 1; break
    w['w'] = fixtxt(w['w'])
    out.append(w); i += 1
words = out

# --- EDL: kekalkan ucapan, buang jeda > GAP ---
edl = []
for w in words:
    s, e = max(0, w['s'] - PAD), min(DUR, w['e'] + PAD)
    if edl and (s - edl[-1]['e'] < GAP or any(a <= edl[-1]['e'] + 0.3 and s <= b + 0.3 for a, b in PROTECT)):
        edl[-1]['e'] = max(edl[-1]['e'], e)
    else:
        edl.append({'s': round(s, 2), 'e': round(e, 2)})
for r in edl: r['s'] = round(r['s'], 2); r['e'] = round(r['e'], 2)
edl[0]['s'] = 0.0 if edl[0]['s'] < 1.0 else edl[0]['s']

# --- Sari kata: ≤ 2 baris × ~40 aksara, pecah pada tanda baca / jeda ---
MAXL = 40
cues = []; cur = []
def flush():
    """pecah `cur` kepada cue yang muat MAKSIMUM 2 baris (≤ MAXL aksara sebaris)"""
    while cur:
        lines, ln, n, take = [], 0, 0, 0
        for w in cur:
            L = len(w['w']) + 1
            if n + L > MAXL and n > 0:
                ln += 1; n = 0
                if ln > 1: break
            lines.append(ln); n += L; take += 1
        chunk = cur[:take]; del cur[:take]
        cues.append({'s': chunk[0]['s'], 'e': chunk[-1]['e'], 'words': [{'w': w['w'], 's': w['s'], 'e': w['e'], 'k': w['w'].lower().strip(",.?!'‘’").replace('‘', "'") in KEY or any(w['w'].lower().startswith(k) for k in ('rukun', 'wajib', 'miqat', 'tahallul', 'tawaf', 'larangan'))} for w in chunk], 'lines': lines})
for k, w in enumerate(words):
    if cur:
        tot = sum(len(x['w']) + 1 for x in cur) + len(w['w'])
        gap = w['s'] - cur[-1]['e']
        if tot > MAXL * 2 or gap > 0.6 or (cur[-1]['w'][-1] in '.?!' and tot > 22):
            flush()
    cur.append(w)
flush()
# tempoh minimum paparan
for a, b in zip(cues, cues[1:]):
    a['e'] = min(max(a['e'], a['s'] + 1.0), b['s'])

json.dump(edl, open(os.path.join(ROOT, 'src', 'data', 'edl.json'), 'w'), indent=0)
json.dump(cues, open(os.path.join(ROOT, 'src', 'data', 'subtitles.json'), 'w'), ensure_ascii=False)
os.makedirs(os.path.join(ROOT, 'deliverables'), exist_ok=True)
tr = {'source': 'IMG_4678.MOV (Google Drive: Test Power)', 'engine': 'faster-whisper large-v3 (int8, CPU), bahasa ms, word timestamps',
      'note': 'Masa = saat dalam rakaman SUMBER. Ejaan istilah dibetulkan (lihat corrections); maksud tidak diubah. Semakan manusia diperlukan.',
      'corrections': FIX,
      'segments': [{'start': s['start'], 'end': s['end'], 'text_asr': s['text'], 'text': fixtxt(s['text']),
                    'words': [{'w': fixtxt(w['w'].strip()), 'start': w['s'], 'end': w['e'], 'prob': w['p']} for w in s['words']]} for s in segs]}
json.dump(tr, open(os.path.join(ROOT, 'deliverables', 'TRANSCRIPT_WITH_TIMESTAMP.json'), 'w'), ensure_ascii=False, indent=1)
kept = sum(r['e'] - r['s'] for r in edl)
print(f'EDL {len(edl)} kepingan, dikekalkan {kept:.1f}s daripada {DUR:.1f}s; {len(cues)} cue sari kata')
