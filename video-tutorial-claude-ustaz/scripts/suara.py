"""Jana suara AI percuma (Microsoft Edge TTS) dengan masa setiap perkataan.

Guna: python suara.py <teks> <fail.mp3> <fail.json> [suara] [kadar] [nada]
"""
import asyncio, json, os, sys
import certifi

CA = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(CA):
    certifi.where = lambda: CA  # sijil proksi persekitaran; pengesahan TLS kekal hidup
import edge_tts

# Sebutan sahaja; kapsyen kekal guna ejaan asal.
SEBUTAN = {"Claude": "Klod", "Zulhafeez": "Zulhafiz", "tab Code": "tab Kod", "effort": "éffort", "e-mel": "emel"}


async def jana(teks, mp3, js, suara="ms-MY-OsmanNeural", kadar="+0%", nada="+0Hz"):
    for a, b in SEBUTAN.items():
        teks = teks.replace(a, b)
    kata = []
    with open(mp3, "wb") as f:
        async for c in edge_tts.Communicate(teks, suara, rate=kadar, pitch=nada, boundary="WordBoundary").stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                kata.append({"t": c["offset"] / 1e7, "d": c["duration"] / 1e7, "w": c["text"]})
    json.dump(kata, open(js, "w"), ensure_ascii=False)
    return len(kata)


if __name__ == "__main__":
    print(asyncio.run(jana(*sys.argv[1:])), "perkataan")
