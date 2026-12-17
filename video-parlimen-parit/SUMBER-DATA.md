# Sumber Data & Status Pengesahan

Semua angka yang dipaparkan disimpan di `src/data/stats.ts` (satu tempat untuk dikemas kini).
Kategori status yang digunakan: **Isu dibangkitkan · Cadangan dikemukakan · Dijawab kementerian · Dalam tindakan · Diluluskan · Selesai dan disahkan.**
Tiada isu ditanda “Diluluskan” atau “Selesai dan disahkan” kerana tiada dokumen pengesahan dibekalkan.

| Babak | Data dipaparkan | Sumber dinyatakan | Status dalam video | Perlu disemak sebelum terbit |
|---|---|---|---|---|
| 02 | 21 soalan lisan bernombor yang sampai ke giliran; 11 RUU dengan giliran ucapan; perbahasan Belanjawan 2023–2027 | Election.my (indeks Hansard) sehingga 30 Nov 2026 | Nota: bukan jumlah keseluruhan penglibatan/kehadiran | Semak angka terkini di election.my |
| 03 | Kes Batu 13, Bota Kiri: 7,600 kg; potongan 72%; RM11,400 → RM3,192; beza RM8,208 | Hansard DR 13 Okt 2026 (Belanjawan 2027) | Isu dibangkitkan; nota “satu contoh kes, bukan purata” | Semak Hansard 2026-10-13 |
| 04 | 7 kawasan banjir; 195 penduduk dipindahkan, 25 Nov 2025, PPS SK Layang-Layang Kiri | Hansard DR 5 Nov 2026 | Isu dibangkitkan; titik peta ilustratif | Semak Hansard 2026-11-05 |
| 05 | 4 kampung Orang Asli; keperluan jalan, air, lampu, tanah, pecahan peruntukan JAKOA | Hansard DR 5 Nov 2026 | Isu dibangkitkan | Semak Hansard 2026-11-05 |
| 06 | Hospital Changkat Melintang; Klinik Kesihatan Parit | Rekod perbahasan DR & laporan media 2025 (infografik Siri 4/8) | “Isu dibangkitkan; penyelesaian terkini perlu disahkan” | **Tarikh Hansard khusus belum dinyatakan dalam brief** |
| 07 | Elaun RM250 → RM350 (+40%); kuota 80 → 150 (+87.5%); subsidi bahan api | Hansard DR 14 Okt 2025 (Belanjawan 2026) | Cadangan dikemukakan — “BUKAN KELULUSAN” | Semak Hansard 2025-10-14 |
| 08 | Kuota 40% rumah bawah RM200,000; SJKP; sewa-untuk-milik | Hansard DR 13 Okt 2026 | Cadangan dikemukakan | Semak Hansard 2026-10-13 |
| 09 | Masjid Al-Ghufraniah: hampir RM7 juta; dana melebihi RM2 juta; baki sekitar RM5 juta | Hansard DR 13 Okt 2026 | Isu dibangkitkan; nota “bukan penyata kewangan diaudit”; ilustrasi konsep sahaja | Sahkan dengan AJK masjid |
| 10 | 97.84%; 26 webinar; 3,290 belia; 7,305 belia APBM (2,003 / 2,588 / 2,714) | Jawapan KBS, Hansard DR 26 Nov 2026 | Dijawab kementerian; nota “bukan khusus penduduk Parit” | Semak Hansard 2026-11-26 |
| 11 | 10 topik dasar nasional | Hansard DR (pelbagai tarikh) | Kad topik sahaja — **tiada keratan berita direka** | Bekalkan keratan sebenar + tarikh |
| 12 | 120 peserta & 40 km (Fun Ride PARIT Best, Ogos 2024); 100 asnaf (DUN Bota, Mac 2025); Back To School Jan 2026 | Dokumentasi program | Nota penganjur bersama | **Perlu foto, tarikh & rekod asal** |
| 13 | Dashboard PARIT 360 — peringkat status | Rangka dokumentasi | Hanya “Isu dibangkitkan” / “Jawapan kementerian” | — |

## Pautan rujukan
- https://hansard.parlimen.gov.my/
- https://www.parlimen.gov.my/
- https://election.my/person/muhammad-ismi-mat-taib
- https://mymp.org.my/p/muhammad-ismi-mat-taib
- https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2025-10-14
- https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2026-10-13
- https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2026-11-05
- https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2026-11-26
- 8 infografik “Siri Isu Parlimen Parit” (1/8–8/8) — folder Google Drive pengguna. Angka dalam video sepadan dengan teks infografik.
- Sempadan peta: DOSM / data.gov.my — repo `dosm-malaysia/aksara-front` (`packages/datagovmy-ui/src/lib/geojson`), ditukar oleh `scripts/build-geo.mjs`.

> Pautan Hansard di atas tidak dapat dicapai dari persekitaran pembinaan (rangkaian terhad). Angka diambil daripada brief dan infografik pengguna, dan **mesti disemak dengan Hansard asal sebelum diterbitkan**.

## Visual
- **ILUSTRASI GRAFIK**: semua landskap, sawah, banjir, kampung, hospital, perumahan, masjid dan bangunan Parlimen ialah ilustrasi SVG asli — ditag dalam video.
- **RAKAMAN DOKUMENTASI**: hanya dipaparkan apabila fail sebenar dibekalkan (lihat README → Aset).
- **PLACEHOLDER**: slot berlabel merah untuk gambar rasmi YB, foto program dan keratan media.
- Muzik & kesan bunyi: disintesis secara prosedur (`scripts/generate_audio.py`) — bebas royalti.
