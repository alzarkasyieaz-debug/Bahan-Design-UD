#!/usr/bin/env python3
"""
Bina subtitle daripada pemasaan perkataan VO sebenar (src/data/vo-timing.json) + timeline.
Output:
  src/data/subtitles.json  (digunakan oleh Remotion untuk subtitle atas skrin)
  out/DAKWAH_DIGITAL_CREATIVE_PROMO.srt
"""
import json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TL = json.load(open(os.path.join(ROOT, "src/data/timeline.json")))
LINES = {l["id"]: l for l in json.load(open(os.path.join(ROOT, "src/data/vo-lines.json")))}
TIM = json.load(open(os.path.join(ROOT, "src/data/vo-timing.json")))

KEYWORDS = {"ilmu", "dakwah", "amanah", "kreatif", "profesional", "jangkauan", "link", "kuliah", "mudah",
            "rm399", "rujukan", "kitab", "kandungan", "berdakwah", "mengalir", "percubaan", "creative", "konteks"}
DISPLAY_SUBS = [("tiga ratus sembilan puluh sembilan ringgit", "RM399"), ("tiga video", "3 video")]
MAX_CHARS = 30  # aksara maksimum setiap baris (2 baris setiap kad)

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def timed_tokens(line_id):
    text = " ".join(p[0] for p in LINES[line_id]["phrases"])
    words = TIM[line_id]["words"]
    out, wi = [], 0
    for tok in text.split():
        target, acc, st, en = norm(tok), "", None, None
        while wi < len(words) and len(acc) < len(target):
            if st is None:
                st = words[wi][0]
            acc += norm(words[wi][2]); en = words[wi][1]; wi += 1
        if st is None:  # tiada padanan (cth. tanda baca sahaja) — guna masa sebelumnya
            st = en = out[-1][1] if out else 0
        out.append([st, en, tok])
    # gantian paparan (cth. nombor -> RM399)
    for spoken, shown in DISPLAY_SUBS:
        n = len(spoken.split())
        i = 0
        while i <= len(out) - n:
            if " ".join(norm(x[2]) for x in out[i:i + n]) == " ".join(norm(w) for w in spoken.split()):
                trail = re.sub(r"[A-Za-z0-9]", "", out[i + n - 1][2])
                out[i:i + n] = [[out[i][0], out[i + n - 1][1], shown + trail]]
            i += 1
    return out


def chunk(tokens):
    """Pecah kepada kad 1–2 baris; utamakan pecahan selepas tanda baca."""
    cards, cur = [], []
    for i, t in enumerate(tokens):
        cur.append(t)
        txt = " ".join(x[2] for x in cur)
        nxt = tokens[i + 1][2] if i + 1 < len(tokens) else ""
        end_punct = t[2][-1] in ".?!"
        comma = t[2][-1] == ","
        too_long = len(txt + " " + nxt) > MAX_CHARS * 2 - 4
        if end_punct or too_long or (comma and len(txt) > 22) or not nxt:
            cards.append(cur); cur = []
    return cards


def lines2(words):
    txt = " ".join(w[2] for w in words)
    if len(txt) <= MAX_CHARS:
        return [words]
    best, bi = 1e9, 1
    for i in range(1, len(words)):
        a = len(" ".join(w[2] for w in words[:i])); b = len(" ".join(w[2] for w in words[i:]))
        if max(a, b) < best:
            best, bi = max(a, b), i
    return [words[:bi], words[bi:]]


subs = []
for cue in TL["vo"]:
    toks = timed_tokens(cue["id"])
    for card in chunk(toks):
        st = cue["at"] + card[0][0]
        en = cue["at"] + card[-1][1] + 0.25
        subs.append({
            "start": round(st, 3), "end": round(en, 3), "vo": cue["id"], "hide": bool(cue.get("hideSubtitle")),
            "lines": [[{"w": w[2], "s": round(cue["at"] + w[0], 3), "k": norm(w[2]) in KEYWORDS} for w in ln] for ln in lines2(card)],
        })
# elak pertindihan
for a, b in zip(subs, subs[1:]):
    if a["end"] > b["start"] - 0.02:
        a["end"] = round(b["start"] - 0.02, 3)

json.dump(subs, open(os.path.join(ROOT, "src/data/subtitles.json"), "w"), ensure_ascii=False, indent=1)


def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
with open(os.path.join(ROOT, "out/DAKWAH_DIGITAL_CREATIVE_PROMO.srt"), "w") as f:
    for i, s in enumerate(subs, 1):
        f.write(f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n" + "\n".join(" ".join(w['w'] for w in ln) for ln in s["lines"]) + "\n\n")
print(len(subs), "kad subtitle")
