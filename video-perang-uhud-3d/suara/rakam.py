"""Rakam narasi sementara dengan suara percuma ms-MY-OsmanNeural (edge-tts) dan tulis masa setiap ayat serta kapsyen ke suara/narasi.json.
python suara/rakam.py          (perlu: pip install edge-tts, ffmpeg dan internet)
Skrip di bawah sama dengan skrip-elevenlabs.txt. '|' memisahkan kapsyen; teks kapsyen ditulis di sebelahnya. Masa mula (saat dalam video) ditetapkan dengan tangan."""
import asyncio
import json
import os
import re
import subprocess
import tempfile
import edge_tts
import numpy as np
from scipy.io import wavfile

SINI = os.path.dirname(os.path.abspath(__file__))
SR, JEDA = 48000, .55
SUARA, KADAR, NADA = 'ms-MY-OsmanNeural', '-6%', '-24Hz'
# (syot, mula, aras, ucapan dengan '|', [kapsyen])
SKRIP = [
    (1, 1.60, -15, 'Di kaki gunung inilah,| pada bulan Syawal, tahun ketiga Hijrah,| tentera Islam diuji.', ['Di kaki gunung inilah', '*Syawal*, tahun ketiga Hijrah', 'tentera Islam *diuji*']),
    (2, 11.00, -15, 'Setahun selepas Badar,| Quraisy kembali untuk membalas dendam.', ['Setahun selepas *Badar*', 'Quraisy kembali untuk membalas dendam']),
    (2, 15.60, -15, 'Kira-kira tiga ribu orang,| mara dari Makkah.', ['Kira-kira *3,000 orang*', 'mara dari *Makkah*']),
    (3, 20.60, -15, 'Nabi Muhammad, sallallahu alaihi wasallam,| keluar bersama kira-kira seribu orang.', ['Nabi Muhammad ﷺ', 'keluar bersama kira-kira *1,000 orang*']),
    (3, 26.70, -15, 'Di pertengahan jalan,| tiga ratus berpatah balik.', ['Di pertengahan jalan', '*300* berpatah balik']),
    (3, 30.35, -15, 'Tinggal tujuh ratus.', ['Tinggal *700 orang*']),
    (4, 33.60, -15, 'Inilah Uhud, hari ini.', ['Inilah *Uhud*, hari ini']),
    (4, 37.00, -15, 'Di selatan gunung, sebuah bukit kecil.| Bukit Pemanah.', ['Di selatan gunung, sebuah bukit kecil', '*Bukit Pemanah*']),
    (5, 43.40, -15, 'Lima puluh pemanah| ditempatkan di sini.', ['*50 pemanah*', 'ditempatkan di sini']),
    (5, 46.90, -15, 'Pesan Rasulullah, sallallahu alaihi wasallam:| jangan tinggalkan tempat ini.', ['Pesan Rasulullah ﷺ', '“*Jangan tinggalkan* tempat ini”']),
    (6, 53.30, -15, 'Tujuh ratus,| berdepan tiga ribu.', ['*700 orang*', 'berdepan *3,000*']),
    (6, 58.20, -15, 'Dengan izin Allah,| barisan Quraisy berundur.', ['Dengan izin Allah', 'barisan Quraisy *berundur*']),
    (7, 63.20, -15, 'Menyangka kemenangan sudah di tangan,| kebanyakan pemanah turun dari bukit.', ['Menyangka kemenangan sudah di tangan', 'kebanyakan pemanah *turun dari bukit*']),
    (8, 70.70, -15, 'Pasukan berkuda Quraisy,| memusing dari belakang bukit.', ['Pasukan berkuda Quraisy', 'memusing dari *belakang bukit*']),
    (8, 75.20, -15, 'Keadaan berubah.', ['Keadaan berubah']),
    (9, 78.30, -15.5, 'Rasulullah, sallallahu alaihi wasallam, cedera.', ['Rasulullah ﷺ cedera']),
    (9, 82.40, -15.5, 'Tujuh puluh sahabat gugur syahid,| antaranya Saidina Hamzah.', ['*70 sahabat* gugur syahid', 'antaranya *Saidina Hamzah r.a.*']),
    (10, 88.30, -16, 'Firman Allah:', []),
    (10, 89.90, -16, 'Dan janganlah kamu merasa lemah, dan janganlah kamu berdukacita, padahal kamulah orang-orang yang tertinggi, jika kamu orang-orang yang beriman.', []),
    (11, 100.35, -15.5, 'Para syuhada dimakamkan di sini.', ['Para *syuhada* dimakamkan di sini']),
    (11, 103.00, -15.5, 'Sabda Rasulullah, sallallahu alaihi wasallam:| Uhud, gunung yang mencintai kita| dan kita mencintainya.', ['Sabda Rasulullah ﷺ', '“Uhud, gunung yang *mencintai kita*', 'dan kita *mencintainya*”']),
    (12, 111.00, -15, 'Perang Uhud.', None),
    (12, 112.60, -15, 'Taat ketika menang.| Sabar ketika diuji.', None),
]
LAJU = {20: '-3%'}                                            # ayat yang dibaca sedikit lebih laju supaya muat dalam babaknya
PENUTUP = {22: ['Taat ketika menang.', 'Sabar ketika diuji.']}


async def ayat(teks, kadar=KADAR):
    for cuba in range(5):
        try:
            c = edge_tts.Communicate(teks, SUARA, rate=kadar, pitch=NADA, boundary='WordBoundary', proxy=os.environ.get('HTTPS_PROXY'))
            b, w = b'', []
            async for x in c.stream():
                if x['type'] == 'audio':
                    b += x['data']
                elif x['type'] == 'WordBoundary':
                    w.append((x['offset'] / 1e7, (x['offset'] + x['duration']) / 1e7, x['text']))
            assert b and w
            return b, w
        except Exception as e:                               # pelayan kadangkala menutup sambungan
            ralat = e
            await asyncio.sleep(2 + 3 * cuba)
    raise SystemExit(f'gagal: {teks[:40]}: {ralat}')


async def main():
    os.makedirs(f'{SINI}/rakaman', exist_ok=True)
    x, F, t = [np.zeros(int(.3 * SR), np.float32)], [], .3
    with tempfile.TemporaryDirectory() as td:
        for n, (syot, mula, aras, ucap, kap) in enumerate(SKRIP):
            bersih = ucap.replace('|', '')
            b, w = await ayat(bersih, LAJU.get(n, KADAR))
            open(f'{td}/a.mp3', 'wb').write(b)
            y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{td}/a.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
            e = 20 * np.log10(np.sqrt(np.mean(y[:len(y) // 480 * 480].reshape(-1, 480) ** 2, 1)) + 1e-9)
            ada = np.flatnonzero(e > e.max() - 42)
            p, q = max(0, ada[0] / 100 - .02), min(len(y) / SR, ada[-1] / 100 + .05)
            y = y[int(p * SR):int(q * SR)].copy()
            # masa mula setiap frasa: cari perkataan pertama frasa dalam senarai WordBoundary
            pos, i, awal = 0, 0, []
            for s, _, tx in w:
                k = bersih.lower().find(tx.lower(), pos)
                if k >= 0:
                    awal.append((k, s)); pos = k + len(tx)
            M = []
            c = 0
            for fr in ucap.split('|'):
                k0 = c + len(fr) - len(fr.lstrip())
                M.append(next((s for k, s in awal if k >= k0 - 1), awal[-1][1]))
                c += len(fr)
            M = [round(max(0.0, m - p) + t, 2) for m in M]
            M[0] = round(t, 2)
            v = dict(syot=syot, mula=mula, dari=round(t, 2), hingga=round(t + len(y) / SR, 2), aras=float(aras), ucapan=bersih)
            tp = [k for k in range(len(bersih)) if bersih[k] != ' ' and (k == 0 or bersih[k - 1] == ' ')]      # masa mula setiap perkataan, untuk kata() dalam gabung.py
            v['kata'] = [round(max(0.0, next((s for k, s in awal if k >= u), awal[-1][1]) - p) + t, 2) for u in tp]
            if kap:
                v['kapsyen'] = [[m, k] for m, k in zip(M, kap)]
            if n in PENUTUP:
                v['penutup'] = [[m, k] for m, k in zip(M, PENUTUP[n])]
            F.append(v)
            x += [y, np.zeros(int(JEDA * SR), np.float32)]
            t += len(y) / SR + JEDA
            print(f'>> syot {syot:2d}  {mula:6.2f}-{mula + v["hingga"] - v["dari"]:6.2f}  {v["hingga"] - v["dari"]:5.2f}s  {bersih[:60]}', flush=True)
        x = np.concatenate(x)
        wavfile.write(f'{td}/a.wav', SR, (np.clip(x / np.abs(x).max() * .89, -1, 1) * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{td}/a.wav', '-c:a', 'libmp3lame', '-b:a', '192k', f'{SINI}/rakaman/osman.mp3'], check=True)
    D = dict(enjin='edge-tts', suara=SUARA, rakaman='rakaman/osman.mp3', nota='mula = saat dalam video. dari/hingga = keratan dalam rakaman. kapsyen = [saat dalam rakaman, teks]; *bintang* = warna emas. aras = LUFS. Dijana oleh suara/rakam.py. Syot 10: terjemahan ayat sudah dipaparkan, jadi tiada kapsyen tambahan.',
             tanpa_muzik=[[87.5, 100.0]], ayat=F)
    json.dump(D, open(f'{SINI}/narasi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for a, b in zip(F, F[1:]):
        j = b['mula'] - (a['mula'] + a['hingga'] - a['dari'])
        if j < .52:
            print(f"!! jeda {j:.2f}s sebelum: {b['ucapan'][:50]}")
asyncio.run(main())
