#!/usr/bin/env python3
"""Jana suara latar (VO) Bahasa Malaysia + pemasaan perkataan untuk sari kata.

Suara: ms-MY-OsmanNeural (narator lelaki sintetik Microsoft Neural, melalui edge-tts).
BUKAN suara YB — tiada peniruan suara sebenar.

Guna:
  python3 scripts/generate_vo.py                # jana semua babak
  python3 scripts/generate_vo.py --only 3 7     # jana babak tertentu
  python3 scripts/generate_vo.py --timing-only  # fail VO sendiri sudah diletak; anggar pemasaan sahaja

Output:
  public/audio/vo/scene-XX.mp3
  src/data/vo-timing.json   (perkataan + masa mula/tamat relatif klip)
"""
import argparse
import asyncio
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
NARR = json.loads((ROOT / "src/data/narration.json").read_text(encoding="utf-8"))
VO_DIR = ROOT / "public/audio/vo"
TIMING = ROOT / "src/data/vo-timing.json"


def duration(path: pathlib.Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def estimate_words(text: str, dur: float):
    """Anggaran pemasaan seragam berdasarkan bilangan aksara (untuk rakaman manusia)."""
    words = text.split()
    total = sum(len(w) + 1 for w in words)
    t, res = 0.15, []
    span = max(0.1, dur - 0.3)
    for w in words:
        d = span * (len(w) + 1) / total
        res.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += d
    return res


async def synth(scene: dict):
    import os
    import ssl

    import edge_tts
    import edge_tts.communicate as ec

    # Jika rangkaian menggunakan proksi dengan CA sendiri, gunakan himpunan CA tersebut.
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if ca and os.path.exists(ca):
        ec.SSL_CTX = ssl.create_default_context(cafile=ca)

    out = VO_DIR / f"scene-{scene['id']:02d}.mp3"
    comm = edge_tts.Communicate(
        scene["vo"], NARR["voice"], rate=scene.get("rate", "+0%"), pitch="-2Hz", boundary="WordBoundary"
    )
    words = []
    with open(out, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append({"w": chunk["text"], "s": round(s, 3), "e": round(s + chunk["duration"] / 1e7, 3)})
    return out, words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", type=int)
    ap.add_argument("--timing-only", action="store_true")
    a = ap.parse_args()
    VO_DIR.mkdir(parents=True, exist_ok=True)
    timing = json.loads(TIMING.read_text()) if TIMING.exists() else {}
    for sc in NARR["scenes"]:
        if a.only and sc["id"] not in a.only:
            continue
        sid = str(sc["id"])
        if a.timing_only:
            f = next((p for p in VO_DIR.glob(f"scene-{sc['id']:02d}.*")), None)
            if not f:
                print(f"babak {sid}: tiada fail VO")
                continue
            dur = duration(f)
            words = estimate_words(sc["vo"], dur)
        else:
            f, words = asyncio.run(synth(sc))
            dur = duration(f)
        slot = sc["end"] - sc["start"] - sc["voDelay"]
        flag = "OK" if dur <= slot - 0.2 else "TERLALU PANJANG"
        print(f"babak {sid:>2}: {dur:5.2f}s / ruang {slot:5.2f}s  {flag}")
        timing[sid] = {"file": f"audio/vo/{f.name}", "duration": round(dur, 3), "words": words}
    TIMING.write_text(json.dumps(timing, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
