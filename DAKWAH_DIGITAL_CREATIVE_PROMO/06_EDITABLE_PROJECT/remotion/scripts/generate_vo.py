#!/usr/bin/env python3
"""
Jana voice-over Bahasa Malaysia yang lebih natural.

Suara: ms-MY-OsmanNeural (suara lelaki NEURAL SINTETIK Microsoft Edge TTS — bukan klon suara individu).
Teknik supaya tidak kedengaran robotik:
  1. Setiap baris dipecah kepada frasa; setiap frasa dijana berasingan dan disambung
     dengan jeda pernafasan yang ditetapkan (ms) dalam src/data/vo-lines.json.
  2. Tempo (rate) dan nada (pitch) berbeza mengikut emosi setiap babak.
  3. Rantaian 'studio' FFmpeg: high-pass, EQ hangat, presence, de-esser, kompresor lembut,
     ruang akustik ringan dan normalisasi kenyaringan.

Output: public/audio/vo/<id>.wav  +  src/data/vo-timing.json (pemasaan setiap perkataan untuk subtitle)
Keperluan: pip install edge-tts ; ffmpeg ; internet ke speech.platform.bing.com

Untuk menggunakan suara manusia: gantikan public/audio/vo/<id>.wav dengan rakaman (nama sama),
padam src/data/vo-timing.json entri berkenaan atau kemas kini pemasaan, kemudian render semula.
"""
import asyncio, json, os, subprocess, tempfile
import edge_tts

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LINES = json.load(open(os.path.join(ROOT, "src/data/vo-lines.json")))
OUT = os.path.join(ROOT, "public/audio/vo")
VOICE = os.environ.get("VO_VOICE", "ms-MY-OsmanNeural")
SR = 48000
TAIL = 0.09  # saat disimpan selepas perkataan terakhir setiap frasa (ekor nafas)
os.makedirs(OUT, exist_ok=True)

STUDIO = ("highpass=f=75,"
          "equalizer=f=140:t=q:w=1.0:g=2.2,"      # kehangatan dada
          "equalizer=f=420:t=q:w=1.2:g=-1.5,"     # buang 'boxy'
          "equalizer=f=3200:t=q:w=1.4:g=1.6,"     # kejelasan sebutan
          "deesser=i=0.35,"
          "acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=2,"
          "aecho=0.9:0.6:23|41:0.07|0.045,"       # ruang kecil, sangat halus
          "loudnorm=I=-17:TP=-2:LRA=9")


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


async def synth(text, rate, pitch, path):
    c = edge_tts.Communicate(text, VOICE, rate=rate, pitch=pitch, boundary="WordBoundary")
    words, audio = [], bytearray()
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 1e7
            words.append([s, s + ch["duration"] / 1e7, ch["text"]])
    open(path, "wb").write(audio)
    return words


async def line(l, tmp):
    parts, words, t = [], [], 0.0
    for i, (text, pause_ms) in enumerate(l["phrases"]):
        mp3 = os.path.join(tmp, f"{l['id']}_{i}.mp3")
        w = await synth(text, l.get("rate", "+0%"), l.get("pitch", "-5Hz"), mp3)
        start, end = max(0.0, w[0][0] - 0.06), w[-1][1] + TAIL
        wav = os.path.join(tmp, f"{l['id']}_{i}.wav")
        # potong senyap awal/akhir + fade halus supaya sambungan tidak berbunyi 'klik'
        ff("-i", mp3, "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-ar", str(SR), "-ac", "1",
           "-af", f"afade=t=in:d=0.02,afade=t=out:st={end-start-0.06:.3f}:d=0.06", wav)
        parts.append(wav)
        for a, b, x in w:
            words.append([round(t + a - start, 3), round(t + b - start, 3), x])
        t += end - start
        if pause_ms:
            sil = os.path.join(tmp, f"{l['id']}_{i}_sil.wav")
            ff("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{pause_ms/1000:.3f}", sil)
            parts.append(sil)
            t += pause_ms / 1000
    lst = os.path.join(tmp, l["id"] + ".txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    raw = os.path.join(tmp, l["id"] + "_raw.wav")
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw)
    # pad 0.4 s di hujung untuk ekor reverb, kemudian rantaian studio
    out = os.path.join(OUT, l["id"] + ".wav")
    ff("-i", raw, "-af", "apad=pad_dur=0.4," + STUDIO, "-ar", str(SR), "-ac", "1", out)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", out]).decode())
    return {"duration": round(dur, 3), "speech_end": round(t, 3), "words": words}


async def main():
    import sys
    only = set(sys.argv[1:])  # cth: python generate_vo.py vo07  (jana semula baris tertentu sahaja)
    tp = os.path.join(ROOT, "src/data/vo-timing.json")
    res = json.load(open(tp)) if only and os.path.exists(tp) else {}
    with tempfile.TemporaryDirectory() as tmp:
        for l in LINES:
            if only and l["id"] not in only:
                continue
            res[l["id"]] = await line(l, tmp)
            r = res[l["id"]]
            print(f"{l['id']}: ucapan {r['speech_end']:.2f}s, {len(r['words'])} perkataan")
    json.dump(res, open(os.path.join(ROOT, "src/data/vo-timing.json"), "w"), ensure_ascii=False, indent=1)


asyncio.run(main())
