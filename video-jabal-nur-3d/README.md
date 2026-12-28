# Kedudukan Jabal Nur dan Gua Hira', Makkah (animasi 3D)

Video 3D **60 saat, 1920×1080 (16:9), 24 fps, H.264 + AAC**: pandangan dron dari Masjidil Haram, merentasi bandar Makkah, hingga ke Jabal Nur dan Gua Hira', tempat wahyu pertama diterima Nabi Muhammad ﷺ.

| Fail | Kandungan |
|---|---|
| `out/jabal-nur-gua-hira-60s-suara.mp4` | Suara latar Bahasa Melayu (Shahrul, ElevenLabs) dan kapsyen pendek |
| `out/jabal-nur-gua-hira-60s.mp4` | Teks skrin, muzik dan bunyi suasana. Tiada suara latar |

Semua bentuk dimodelkan dan dianimasikan dengan kod Python dalam [Blender](https://www.blender.org/) (Cycles). "Dron" ialah kamera maya: tiada rakaman, gambar stok atau video AI digunakan.

**Adab:** Rasulullah ﷺ dan Malaikat Jibril tidak digambarkan. Babak 610 M hanya menunjukkan gunung, gua dan lampu kecil Makkah di kejauhan, tanpa manusia; cahayanya cahaya bulan biasa. Orang yang kelihatan dalam syot lain ialah jemaah dan pendaki masa kini, dilihat dari jauh dan tanpa wajah. Tiada azan atau bacaan al-Quran dijadikan muzik, dan muzik berhenti sepenuhnya ketika ayat dipaparkan. Dalam versi bersuara, hanya terjemahan ayat itu dibaca.

| Syot | Masa | Teks skrin | Apa yang berlaku |
|---|---|---|---|
| 1 | 00.0–07.5 | JABAL NUR & GUA HIRA' | Pagi di Makkah, dron menghampiri Menara Jam dan Masjidil Haram |
| 2 | 07.5–12.5 | Masjidil Haram | Kaabah dan jemaah bertawaf |
| 3 | 12.5–20.0 | Kedudukan Jabal Nur | Pandangan tinggi. Garis emas dilukis dari Kaabah ke Jabal Nur dengan kiraan jarak 0.0 hingga ±5.2 km, dan kompas |
| 4 | 20.0–27.5 | Merentasi bandar Makkah | Dron menyusuri garis itu ke timur laut, baki jarak dipaparkan |
| 5 | 27.5–35.0 | Jabal Nur | Mengelilingi gunung, kedudukan Gua Hira' ditanda |
| 6 | 35.0–42.5 | Laluan ke puncak | Waktu senja, tangga pendaki, Masjidil Haram kelihatan di ufuk |
| 7 | 42.5–52.5 | 610 M · Gua Hira' · Ramadan | Bandar hilang, malam 610 M. Kamera turun dari puncak ke pintu gua. Ayat pertama surah al-'Alaq |
| 8 | 52.5–60.0 | JABAL NUR | Matahari terbit di belakang gunung |

**Muzik:** ciptaan asal untuk video ini, 96 BPM, warna maqam Hijaz pada D yang bertukar D major ketika fajar. Hanya vokal koir tanpa kata, rebana dan dram bingkai. Koir memakai bunyi FluidR3 GM (lesen MIT).
Bunyi garis dan nada setiap kilometer dikira daripada data yang sama dengan gambar (`data/jejak.json`).

## Suara latar dan kapsyen

| Syot | Mula | Narasi |
|---|---|---|
| 1 | 01.0 | Dari kota suci Makkah, kita menuju ke sebuah gunung yang penuh sejarah. |
| 2 | 08.1 | Perjalanan bermula di sini, di Baitullah. |
| 3 | 13.0 | Kira-kira lima kilometer ke timur laut. Di hujung garis ini, Jabal Nur. |
| 4 | 21.0 | Kini, rumah dan bangunan memenuhi lembah, hingga ke kaki gunung. |
| 5 | 28.1 | Puncaknya menyerupai bonggol unta. Tidak jauh di bawahnya, Gua Hira'. |
| 6 | 37.0 | Dari atas sini, Masjidil Haram kelihatan di kejauhan. |
| 7 | 42.3 | Ramadan, 610 Masihi. Malam yang mengubah sejarah. |
| 7 | 48.8 | Bacalah, dengan nama Tuhanmu yang menciptakan. |
| 8 | 53.0 | Di sinilah, Nabi Muhammad, sallallahu alaihi wasallam, menerima wahyu pertama. |

Suara AI: "Shahrul - Resonant Documentary Narrator", ElevenLabs `eleven_v4`. Kapsyen segerak dengan masa setiap perkataan daripada ElevenLabs. Suara AI tidak membaca ayat al-Quran dalam bahasa Arab; hanya terjemahannya dibaca, dan paparan terjemahan di skrin menjadi kapsyennya. Teks penutup syot 8 ditukar supaya sama dengan ucapan. Gambar, muzik dan masa syot sama dengan versi tanpa suara.

**Adunan:** suara dikekalkan kering seperti rakaman asal, tanpa gema tambahan: hanya pelarasan nada ringan dan mampatan lembut 1.5:1. Koir, rebana dan bunyi suasana berada 10–12 LU di bawah suara dan bergerak perlahan antara ayat; angin, burung dan deru bandar kekal di bawah suara sepanjang babak supaya narasi sebati dengan gambar. Kelantangan akhir −15 LUFS. Audio ini diadun semula pada 28 Disember 2026; gambar tidak diubah.

**Lesen suara: bukan untuk kegunaan komersial.** Rakaman ini dijana dengan pelan percuma ElevenLabs. Pelan itu tidak membenarkan kegunaan komersial dan meminta kredit kepada ElevenLabs apabila hasilnya dikongsi ([ElevenLabs](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)). Untuk iklan, promosi pakej atau kerja klien, jana semula suara dengan pelan berbayar, atau guna versi tanpa suara.

**Ganti suara:** letakkan rakaman baharu dalam `suara/rakaman/`, kemudian ubah `rakaman`, `dari` dan `hingga` dalam `suara/narasi.json`. Kapsyen bergerak bersama `mula`.

## Ayat dalam video

> ٱقْرَأْ بِٱسْمِ رَبِّكَ ٱلَّذِى خَلَقَ
>
> “Bacalah (wahai Muhammad) dengan nama Tuhanmu yang menciptakan (sekalian makhluk),”
> Surah al-'Alaq, 96:1

- Terjemahan Abdullah Muhammad Basmeih: [Quran.com](https://quran.com/vi/al-alaq/translation/ms-abdullah).
- Kisah wahyu pertama di Gua Hira', riwayat Aisyah r.a.: [Sahih al-Bukhari 3](https://sunnah.com/bukhari:3).
- Minta ustaz atau pihak berautoriti agama menyemak teks ayat dan terjemahan sebelum video diterbitkan. Untuk menukarnya, ubah `ayat_ar`, `ayat_ms` dan `ayat_ru` dalam `teks.mjs`, kemudian ulang langkah 3 dan 5 di bawah.

## Fakta dan sumber

Fakta di bawah diambil daripada petikan hasil carian; kebanyakan halaman penuh tidak dapat dibuka dari persekitaran kerja ini.

| Perkara | Yang digunakan dalam video | Sumber |
|---|---|---|
| Kedudukan | ±5.2 km ke timur laut Kaabah. Dikira daripada koordinat peta: 5,157 m garis lurus dari Kaabah ke gua, arah 41° dari utara | Koordinat OpenStreetMap. [Saudipedia](https://saudipedia.com/en/jabal-al-nour) dan [Al Arabiya](https://english.alarabiya.net/en/variety/2017/02/07/The-Cave-of-Hira-in-photos-Islam-s-starting-point-to-the-universe-) menyebut 4 km dari Masjidil Haram |
| Ketinggian | Puncak ±640 m dari aras laut | 642 m: [Wikipedia](https://en.wikipedia.org/wiki/Jabal_al-Nour). 634 m: [Saudipedia](https://saudipedia.com/en/article/745/history/landmarks-and-monuments/ghar-hira), [Al Arabiya](https://english.alarabiya.net/en/variety/2017/02/07/The-Cave-of-Hira-in-photos-Islam-s-starting-point-to-the-universe-) |
| Bentuk | Puncak seperti bonggol unta, cerun curam di bahagian atas | [Saudipedia](https://saudipedia.com/en/jabal-al-nour) |
| Pemandangan | Masjidil Haram kelihatan dari atas | [Accor Makkah](https://makkah-madinah.accor.com/?p=96) |
| Tangga | "Lebih 1,000 anak tangga" | 1,750: [Wikipedia](https://en.wikipedia.org/wiki/Jabal_al-Nour). ±1,200: [Grokipedia](https://grokipedia.com/page/Cave_of_Hira) |
| Kedudukan gua | ±20 m di bawah puncak | [Saudipedia](https://saudipedia.com/en/ghar-hira) |
| Gua | Panjang ±3.7 m, lebar ±1.6 m, mulut menghadap utara, orang di dalam menghadap ke arah Kaabah | [Wikipedia](https://en.wikipedia.org/wiki/Jabal_al-Nour) · [showcaves](https://www.showcaves.com/english/other/showcaves/Hira.html) · [Wikishia](https://en.wikishia.net/view/Hira_cave) · [Saudipedia (Arab)](https://saudipedia.com/غار-حراء) · [mawdoo3](https://mawdoo3.com/معلومات_عن_غار_حراء) |
| Wahyu pertama | Ramadan, 610 M, permulaan surah al-'Alaq | [Sahih al-Bukhari 3](https://sunnah.com/bukhari:3) · [Wikipedia](https://en.wikipedia.org/wiki/Muhammad%27s_first_revelation) |

**Sumber tidak sepakat** tentang beberapa perkara. Jarak disebut 4 km, tetapi koordinat peta memberi 5.2 km garis lurus dari Kaabah ke gua; video memakai kiraan koordinat. Ukuran gua disebut 3.7 × 1.6 m atau 4 × 1 m. Tarikh tepat wahyu pertama dalam Ramadan juga berbeza mengikut riwayat, jadi video hanya menyebut "Ramadan".

**Tafsiran kreatif.** Yang berikut ialah ilustrasi, bukan ukuran:

- susunan batu di puncak dan di mulut gua. Gua dalam model terletak ±38 m di bawah puncak, sedangkan sumber menyebut ±20 m;
- bentuk halus puncak. Data rupa bumi 30 m meratakan puncak tajam (±584 m), jadi model dinaikkan kepada 639 m mengikut sumber;
- suasana Makkah pada 610 M: bilangan dan kedudukan rumah serta lampu;
- butiran seni bina Masjidil Haram, Menara Jam dan bangunan bandar. Hanya ±230 bangunan mempunyai ketinggian atau bilangan tingkat dalam data; selebihnya anggaran;
- warna langit, awan, kereta dan bilangan orang.

## Data sebenar

- **Bangunan** (±81,000 tapak): [Overture Maps](https://overturemaps.org/), keluaran 2026-12-16.0 (ODbL). Kira-kira 85% berasal daripada [Microsoft ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints) dan 15% daripada © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- **Jalan, laluan pendaki, kedudukan Kaabah dan gua:** © OpenStreetMap contributors (ODbL), melalui Overture Maps.
- **Warna tanah:** mengandungi data Copernicus Sentinel 2026 yang diubah suai (Sentinel-2 L2A, imbasan 20 Mei 2026).
- **Rupa bumi:** Copernicus DEM GLO-30. © DLR e.V. 2010–2014 dan © Airbus Defence and Space GmbH 2014–2018, disediakan di bawah COPERNICUS oleh Kesatuan Eropah dan ESA; semua hak terpelihara.

Kredit ringkas dipaparkan pada penutup video. Kekalkan kredit itu jika video diterbitkan.

## Struktur projek

```
blender/
  asas.py        Fungsi pembantu: mesh, lengkung pergerakan, orang dari jauh
  bahan.py       Tanah, batu, marmar, bangunan, langit, awan, jerebu, bintang
  bandar.py      Rupa bumi, bangunan, jalan, kereta dan pokok
  haram.py       Masjidil Haram, Kaabah, jemaah tawaf dan Menara Jam
  nur.py         Jabal Nur, laluan pendaki, Gua Hira', Makkah 610 M, garis kedudukan
  poligon.py     Alat bentuk 2D
  adegan.py      Kamera, cahaya dan masa setiap syot
  render.py      Render bingkai (boleh disambung semula jika terhenti)
  jejak.py       Eksport kedudukan skrin, arah kompas dan jarak untuk label
data/
  skrip/         Muat turun dan olah data peta (data olahan ±175 MB tidak disimpan di sini)
  jejak.json     Keluaran jejak.py
teks.mjs         Lapisan teks dan label (PNG lutsinar)
suara/
  muzik.py       Koir, rebana dan kesan bunyi
  narasi.json    Skrip suara, kapsyen dan masa mula setiap ayat
  adun.py        Adunan akhir, dengan suara latar atau tanpa suara (-14 LUFS)
  adun_dokumentari.py  Enjin adunan: suara kering, muzik dan bunyi suasana di bawahnya (-15 LUFS)
  rakaman/       Rakaman suara Shahrul (ElevenLabs)
gabung.py        Kabur gerakan, gred warna, label, kompas, teks dan audio -> MP4
fon/             Cinzel, Inter, Amiri dan Amiri Quran (OFL)
out/             Video akhir
```

## Bina semula

Perlu: Python 3.13, Node.js dengan Playwright, ffmpeg, dan FluidSynth (`apt install fluidsynth fluid-soundfont-gm`). Setiap proses render memakai ±4.5 GB memori.

```bash
pip install bpy==5.3.1 numpy scipy shapely pillow opencv-python-headless mido pyproj rasterio pyarrow numba

# 1. Data peta (sekali sahaja)
python data/skrip/muat_turun.py kerja/mentah && mkdir -p data/olah
for s in bumi bandar haram nur; do python data/skrip/olah_$s.py kerja/mentah data/olah; done
# 2. Render 1,440 bingkai (3 proses serentak; CPU 4 teras mengambil kira-kira 3 jam 25 minit)
for m in 0 1 2; do python blender/render.py --out kerja/bingkai --w 1920 --spp 2 --threads 2 --mod $m --of 3 & done; wait
# 3. Teks, label dan kedudukannya
node teks.mjs kerja/teks && python blender/jejak.py data/jejak.json
# 4. Muzik dan kesan bunyi
python suara/muzik.py data/jejak.json kerja/stem && python suara/adun.py kerja/stem kerja/muzik.wav
# 5. Gabung (kira-kira 10 minit)
KERJA=4 python gabung.py kerja/bingkai kerja/teks kerja/muzik.wav out/jabal-nur-gua-hira-60s.mp4
# 6. Versi bersuara dengan kapsyen
python suara/adun.py kerja/stem kerja/suara.wav --suara
KERJA=4 python gabung.py kerja/bingkai kerja/teks kerja/suara.wav out/jabal-nur-gua-hira-60s-suara.mp4 --kapsyen
```

Batu di pintu Gua Hira' dipusing selepas render pertama kerana bayangnya boleh disalah lihat sebagai wajah. Dalam video akhir, hanya bingkai 1066–1259 dirender semula. Dalam syot lain batu itu terlalu jauh (beza kurang daripada 120 piksel), jadi bingkai asal dikekalkan.
