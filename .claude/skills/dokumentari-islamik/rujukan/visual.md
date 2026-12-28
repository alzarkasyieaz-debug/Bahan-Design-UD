# Rupa: struktur, cahaya, kamera, teks dan gerakan

Nilai di sini datang daripada `acuan/`. Jika berbeza, kod dalam acuan yang betul.

- [Struktur](#struktur)
- [Data peta](#data-peta)
- [Cahaya dan gred](#cahaya-dan-gred)
- [Kamera dan render](#kamera-dan-render)
- [Teks skrin](#teks-skrin)
- [Gerakan teks](#gerakan-teks)
- [Unsur bergerak](#unsur-bergerak)
- [Apa yang ditukar dalam setiap fail](#apa-yang-ditukar-dalam-setiap-fail)

## Struktur

96 BPM: 1 bar = 2.5 s = 60 bingkai. Setiap babak bermula pada bar.

| Babak Badar (120 s) | Panjang | Isi |
|---|---|---|
| Pembuka | 10 s | Pemandangan paling kuat, tajuk besar emas, tarikh, tempat. Bingkai pertama cerah kerana ia menjadi gambar kecil video |
| Tempat asal | 12.5 s | Tajuk babak, label tempat |
| Peta 3D | 15 s | Garis laluan emas dilukis bersama kiraan kilometer, kompas, kad angka |
| Tempat itu hari ini | 15 s | Bandar sebenar, label, garis jarak |
| Kemuncak fakta | 15 s | Dua angka besar yang mengira naik, nisbah |
| Malam | 7.5 s | Suasana gelap dan sunyi, satu sumber cahaya hangat |
| Fajar | 7.5 s | Peristiwa utama |
| Langit | 5 s | Rujukan ayat pertama |
| Ayat | 12.5 s | Ayat, terjemahan, rujukan, tanpa muzik |
| Kesan | 10 s | Kad angka, tempat itu hari ini |
| Penutup | 10 s | Tajuk besar, satu pesanan, kredit data |

Untuk 60 saat (24 bar), cadangan: pembuka 10 s, empat hingga lima babak 5-10 s, ayat 7.5-10 s, penutup 7.5-10 s.

## Data peta

```bash
python data/skrip/muat_turun.py kerja/mentah && mkdir -p data/olah
for s in badar laluan madinah; do python data/skrip/olah_$s.py kerja/mentah data/olah; done
```

Data mentah Badar kira-kira 850 MB dan data olahan 280 MB. Jangan simpan kedua-duanya dalam repo. Untuk tempat baharu, tukar:

- `muat_turun.py`: kotak kawasan (`KAWASAN`), titik tengah (`BX, BY`, `MX, MY`), jubin DEM dalam `dem()`, imbasan Sentinel-2 yang hampir tanpa awan, zon UTM, dan `OVERTURE` kepada keluaran terkini
- `olah_*.py`: titik asalan `K`, kemudian bahagian yang meratakan bandar moden untuk babak zaman dahulu

`eksport_nabawi.py` menyediakan model Masjid Nabawi asal daripada projek `video-masjid-nabawi-3d`, dan hanya diperlukan jika masjid itu muncul.

## Cahaya dan gred

Pilih baris mengikut suasana. `sky`, matahari dan `ev` masuk ke `SHOTS` dalam `blender/kamera.py`. Matahari ditulis `s0` (awal babak) dan `s1` (akhir): `(azimut, dongakan, tenaga, warna)`, dengan azimut 0 = selatan dan positif = timur. Gred masuk ke `GAYA` dalam `gabung.py`: tepu, kontras, dedahan, imbangan BGR, cahaya hangat (ambang, kuat).

| Suasana | `sky` | Dongakan matahari | Tenaga | Warna matahari | `ev` | `GAYA` |
|---|---|---|---|---|---|---|
| Pagi | `pagi` | 11-22° | 5.8-6.2 | (1, .75-.84, .48-.62) | .40-.42 | (1.10, .24, 1.03, (1, 1, 1), (.90, .22)) |
| Pagi untuk ayat (tenang, kontras rendah) | `pagi` | 13-16° | 5.4 | (1, .77-.81, .51-.57) | .22 | (1.06, .16, .98, (1, 1, 1), (.90, .20)) |
| Peta 3D | `angkasa` | 30° | 7.0 | (1, .90, .74) | .38 | (1.22, .34, 1.20, (.95, 1, 1.03), (.96, .10)) |
| Hari ini | `cerah` | 27-33° | 5.6 | (1, .88-.90, .69-.74) | .16-.18 | (1.12, .24, 1.05, (1, 1, 1), (.94, .16)) |
| Petang | `petang` | 14-17° | 8.4-8.8 | (1, .73-.77, .46-.51) | .80 | (1.02, .22, 1.06, (1, 1, 1), (.90, .20)) |
| Malam hujan | `hujan`, `basah=1`, `api=1` | 46° | .16 | (.56, .68, 1) | .75 | (1.08, .10, 1.24, (1.03, 1, .99), (.60, .55)) |
| Fajar, matahari dalam bingkai | `fajar` | 7-9° | 7.5-8.0 | (1, .58-.64, .31-.38) | .70 | (1.10, .22, 1.06, (.98, 1, 1.01), (.88, .40)) |
| Fajar, langit luas | `fajar2` | 7-9.5° | 6.0-6.4 | (1, .68-.74, .42-.48) | .55 | (1.10, .18, 1.02, (1, 1, 1), (.90, .26)) |
| Senja untuk penutup | `senja`, `malam=(.10, .40)` | 9-12° | 6.8-7.0 | (1, .60-.68, .33-.40) | .95 | (1.10, .24, 1.06, (.98, 1, 1.01), (.88, .34)) |

Matahari rendah dari sisi atau hadapan memberi bayang panjang dan bentuk tanah yang jelas. Tona: AgX "Medium High Contrast". Vignet .15 dan hingar halus (.6/255) dikenakan pada semua babak.

## Kamera dan render

- Lensa 25-30 mm. Laluan licin melalui 2-5 kunci `(u, kedudukan, sasaran, lensa)`, `licin` .3-.7.
- Dron sentiasa bergerak. Syot penutup menjauh dan perlahan di hujungnya.
- Kabur gerakan 144°. Peralihan larut 12-26 bingkai antara babak (`LARUT`). Pudar ke hitam pada 16 bingkai terakhir sahaja.
- Bingkai kunci dirender setiap 2 x `jk` bingkai (`jk` 4 untuk gerakan dekat dan laju, hingga 12 untuk babak tenang; `padat` merapatkan julat yang paling laju), kemudian `tera.py` membina 24 fps daripada warna dan kedalaman. Babak mesti statik; unsur bergerak ditambah dalam `gabung.py`.
- Untuk mengubah satu babak sahaja, gabungkan julat bingkainya dengan `--bahagian 1286,1634`, kemudian sambung semuanya dengan `bash sambung.sh`. Mulakan julat selepas peralihan larut.
- Rupa bumi: Copernicus DEM. Warna tanah: Sentinel-2. Bangunan dan jalan: Overture Maps dan OpenStreetMap. Kekalkan kreditnya pada penutup.

## Teks skrin

`skrip/teks_dokumentari.mjs` melukis semuanya daripada `kandungan.json`. Kedudukan dalam piksel pada 1920x1080.

| Kunci JSON | Lapisan | Rupa dan kedudukan |
|---|---|---|
| `judul_fail` | (tiada) | Tajuk dalam fail MP4 |
| `pembukaan` | `s1_*` | Tajuk Cinzel 700 emas 104 px, baris 41 px, sub Inter 33 px; kiri bawah dengan garis emas |
| `bab` | `<nama>_garis, _tajuk, _sub, _nota` | Cinzel 600 krim 50 px, Inter 31 px, nota 23 px; kiri bawah, atau kiri atas dengan `"atas": true` |
| `kad` | nama kad | Angka Cinzel 104 px emas (`"perak": true` untuk pihak lawan), Inter 28 px. Di atas langit: `y` 70 dengan `gelap_kad`. Di atas peta dengan kompas: `y` 272 dengan `gelap_unta`. Kompas menduduki x 1700-1884 dan y 46-230; jarakkan kad sekurang-kurangnya 90 px darinya |
| `digit` | `dg_0`-`dg_9`, `dp_*` | Digit 160 px berlebar tetap untuk kiraan naik |
| `label` | nama label | Plat biru malam dengan jalur emas, Cinzel 31 px, Inter 23 px |
| `km` | `km_000`... | Kiraan jarak pada plat |
| `ayat` | `ayat_ar, ayat_ms, ayat_ru` | Amiri Quran 88 px, Inter 36 px, rujukan emas 25 px; atas tengah |
| `rujukan` | nama rujukan | Surah dan nombor ayat, emas 29 px, di atas kapsyen |
| `penutup` | `s11_*` | Tajuk emas 112 px kiri atas, pesanan 37 px, nota kredit 21 px di bawah |
| `khas` | nama sendiri | HTML untuk satu video sahaja; `[y, h]` = garis emas |
| `narasi.json` `kapsyen` | `kap_01`... | Inter 600 48 px di y 954, plat biru malam, `*bintang*` = emas |
| `narasi.json` `penutup` | `s11_k1`... | Pesanan penutup, dibaca bersama suara |

Warna: emas `#f3d290`, krim `#fbf4e2`, perak `#dfe7f2`, biru malam `rgb(8,16,36)` pada kelegapan .62-.64, teks Arab `#fff6df`. Emas untuk perkara utama; perak untuk pihak lawan sahaja.

Setiap blok teks mendapat bayang di belakangnya. Jadualkan bayang itu dalam `LAY` sekali dengan teksnya:

| Bayang | Untuk |
|---|---|
| `gelap_buka` | Tajuk pembukaan |
| `gelap_kiri`, `gelap_kecil`, `gelap_atas` | Bab kiri bawah, versi kecil untuk gambar yang sudah gelap, bab kiri atas |
| `gelap_kad`, `gelap_unta`, `gelap_dua` | Kad di atas, kad di bawah kompas, dua angka besar kiri dan kanan |
| `gelap_ayat`, `gelap_kapsyen` | Ayat, rujukan surah di atas kapsyen |
| `gelap_tajuk`, `gelap_nota` | Tajuk penutup, nota kredit |

Kapsyen: paling banyak 42 aksara dan 17 aksara sesaat, dipecahkan mengikut frasa. Tiada kapsyen ketika terjemahan ayat dipaparkan, kerana paparan itulah kapsyennya.

## Gerakan teks

Dijadualkan dalam `LAY` (`gabung.py`): `(lapisan, masuk, keluar, dx, dy, tempoh, jenis)`. Masuk dengan ease-out kubik, keluar .28 s.

| Unsur | Gerakan |
|---|---|
| Bab: `bab(nama, a, z)` | `a` = .45-.85 s selepas potongan, `z` = .25-.5 s sebelum potongan berikutnya. Garis dilukis .40 s, tajuk +.15 s dan sub +.38 s meluncur 40 px dari kiri |
| Tajuk besar | Meluncur 46 px dalam .7-.8 s |
| Kad angka | Naik 22 px dalam .45 s, tepat ketika angkanya disebut: `saat(syot, masa_rakaman)` |
| Label | Garis penunjuk .35 s, kemudian plat |
| Kapsyen | Mula .05 s sebelum perkataan, naik 8 px, kekal hingga frasa berikutnya |
| Ayat | Pudar .7-.9 s tanpa gerakan |

Blok kiri bawah dinaikkan 60 px (84 px jika ada nota) supaya tidak rapat dengan kapsyen.

## Unsur bergerak

Fungsi sedia ada dalam `gabung.py`, dilukis mengikut kedalaman supaya terlindung di belakang gunung dan bangunan:

- `laluan`: garis emas di atas peta dengan kiraan kilometer
- `sambung`: garis lengkung jarak antara dua tempat
- `tentera`, `bertemu`: penanda cahaya, satu bagi setiap orang, emas dan perak
- `hujan`, `debu`: cuaca, percikan dan debu
- `label`, `kompas`, `kiraan`: label melekat pada tempat sebenar kerana kameranya sama dengan render

Masa dan kedudukan dalam fungsi `laluan`, `sambung`, `tentera`, `bertemu` dan `debu` milik Badar. Jadikan contoh, dan namakan yang dipakai dalam `EFEK`.

## Apa yang ditukar dalam setiap fail

| Fail | Tukar | Kekalkan |
|---|---|---|
| `blender/kamera.py` | `DUR`, `NF` (= `DUR` x 24), tempat, `SHOTS` | Fungsi gerakan dan kunci |
| `blender/badar.py`, `madinah.py`, `laluan.py`, `data/skrip/` | Ganti dengan model dan data topik | Pembantu yang masih berguna (unta, khemah, pokok, rupa bumi) |
| `blender/adegan.py` | Nama set dalam `setup()`, nama set dan syot dalam `at()` | `SKY`, tetapan Cycles dan AgX |
| `blender/bahan.py`, `asas.py`, `render.py`, `tera.py` | Fungsi `build_*` | Bahan, langit, jerebu, render, unjuran semula |
| `cahaya.py` | Kedudukan dan bilangan penanda | `unjur`, `kapsul`, `tompok`, `alir` |
| `gabung.py` | Semua dalam blok `TUKAR`: `LARUT`, `GAYA`, `LAY`, `TEMPAT`, `LABEL`, `KM`, `KOMPAS`, `KIRAAN`, `EFEK` | Semua di bawah garisan `KEKAL` |
| `suara/muzik.py` | Lagu dan semua masa; senarai penuh di atas fail | Bunyi koir, rebana, dram, loceng dan gema koir |
| `kandungan.json`, `suara/narasi.json` | Semua kandungan | Bentuk JSON |
