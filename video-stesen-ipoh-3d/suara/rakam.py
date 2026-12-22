"""Rakam narasi Bahasa Melayu: satu MP3 bagi setiap ayat dalam narasi.json.
python suara/rakam.py [folder_keluar] [kadar] [nada]     (perlu: pip install edge-tts, dan internet)"""
import asyncio, json, os, sys
import edge_tts

SINI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(f'{SINI}/narasi.json', encoding='utf-8'))
KELUAR = sys.argv[1] if len(sys.argv) > 1 else f'{SINI}/rakaman'
KADAR = sys.argv[2] if len(sys.argv) > 2 else D['kadar']
NADA = sys.argv[3] if len(sys.argv) > 3 else D['nada']


async def ayat(i, teks):
    for cuba in range(4):
        try:
            c = edge_tts.Communicate(teks, D['suara'], rate=KADAR, pitch=NADA, proxy=os.environ.get('HTTPS_PROXY'))
            buf = b''.join([x['data'] async for x in c.stream() if x['type'] == 'audio'])
            open(f'{KELUAR}/ayat-{i}.mp3', 'wb').write(buf)
            return f'>> ayat {i}: {len(buf) // 1024} KB'
        except Exception as e:                               # pelayan kadangkala menutup sambungan
            ralat = e
            await asyncio.sleep(2 + 3 * cuba)
    raise SystemExit(f'ayat {i} gagal: {ralat}')


async def main():
    os.makedirs(KELUAR, exist_ok=True)
    for i, a in enumerate(D['ayat'], 1):
        print(await ayat(i, a['ucapan']))
asyncio.run(main())
