import React from 'react';

/**
 * Kandungan setiap poster siri "10 Ayat al-Quran Tentang Solat".
 * Teks al-Quran: rasm Uthmani (Tanzil, mushaf Madinah), disusun mengikut perkataan, dipaparkan RTL.
 * Maksud: sama seperti pada poster. Nasihat: setiap petikan disertakan sumber.
 */
export type Nasihat = { title: string; icon: string; body: string; source: string };
export type MaksudLine = { pre: string; key: string; post: string };
export type Poster = {
  no: number;
  slug: string;
  title: [string, string]; // dua baris tajuk
  ref: string; // "Surah al-Baqarah, ayat 43"
  ayat: string[][];
  ayatSize: number; // saiz fon Arab (px)
  maksud: MaksudLine[];
  maksudSize: number;
  nasihat: Nasihat[];
};

const POSTER_01: Poster = {
  no: 1,
  slug: 'albaqarah-43',
  title: ['Perintah mendirikan solat', 'dan rukuk bersama'],
  ref: 'Surah al-Baqarah, ayat 43',
  ayat: [
    ['وَأَقِيمُوا۟', 'ٱلصَّلَوٰةَ', 'وَءَاتُوا۟', 'ٱلزَّكَوٰةَ'],
    ['وَٱرْكَعُوا۟', 'مَعَ', 'ٱلرَّٰكِعِينَ'],
  ],
  ayatSize: 92,
  maksud: [
    { pre: '', key: 'Dirikanlah solat,', post: '' },
    { pre: '', key: 'tunaikanlah zakat', post: '' },
    { pre: 'dan ', key: 'rukuklah bersama', post: '' },
    { pre: 'orang yang rukuk.', key: '', post: '' },
  ],
  maksudSize: 70,
  nasihat: [
    { title: 'Jaga Waktu', icon: 'jam', body: 'Amalan yang paling dicintai Allah ialah solat pada waktunya.', source: 'Hadis riwayat al-Bukhari & Muslim' },
    { title: 'Hidupkan Jemaah', icon: 'jemaah', body: 'Solat berjemaah lebih afdal 27 darjat berbanding solat bersendirian.', source: 'Hadis riwayat al-Bukhari & Muslim' },
    { title: 'Ajak Keluarga', icon: 'keluarga', body: 'Perintahkanlah keluargamu mendirikan solat dan bersabarlah dalam mengerjakannya.', source: 'Surah Taha, ayat 132' },
    { title: 'Benteng Diri', icon: 'perisai', body: 'Sesungguhnya solat itu mencegah daripada perbuatan keji dan mungkar.', source: "Surah al-'Ankabut, ayat 45" },
  ],
};

const POSTER_02: Poster = {
  no: 2,
  slug: 'albaqarah-45',
  title: ['Memohon pertolongan', 'dengan sabar dan solat'],
  ref: 'Surah al-Baqarah, ayat 45',
  ayat: [
    ['وَٱسْتَعِينُوا۟', 'بِٱلصَّبْرِ', 'وَٱلصَّلَوٰةِۚ'],
    ['وَإِنَّهَا', 'لَكَبِيرَةٌ', 'إِلَّا', 'عَلَى', 'ٱلْخَٰشِعِينَ'],
  ],
  ayatSize: 82,
  maksud: [
    { pre: '', key: 'Mohonlah pertolongan', post: '' },
    { pre: 'dengan ', key: 'sabar dan solat.', post: '' },
    { pre: 'Sesungguhnya solat itu berat', key: '', post: '' },
    { pre: 'kecuali bagi ', key: 'orang yang khusyuk.', post: '' },
  ],
  maksudSize: 60,
  nasihat: [
    { title: 'Khusyuk Dalam Solat', icon: 'bulan', body: 'Sesungguhnya berjayalah orang beriman, iaitu mereka yang khusyuk dalam solatnya.', source: "Surah al-Mu'minun, ayat 1–2" },
    { title: 'Solat Penenang Jiwa', icon: 'hati', body: 'Wahai Bilal, dirikanlah solat; tenangkanlah kami dengannya.', source: 'Hadis riwayat Abu Daud' },
    { title: 'Allah Bersama Orang Sabar', icon: 'perisai', body: 'Mohonlah pertolongan dengan sabar dan solat; sesungguhnya Allah bersama orang yang sabar.', source: 'Surah al-Baqarah, ayat 153' },
    { title: 'Ingat Allah, Hati Tenang', icon: 'doa', body: 'Ingatlah, dengan mengingati Allah hati menjadi tenang.', source: "Surah ar-Ra'd, ayat 28" },
  ],
};

export const POSTERS: Poster[] = [POSTER_01, POSTER_02];

export const PosterContext = React.createContext<Poster>(POSTER_01);
export const usePoster = () => React.useContext(PosterContext);
export const pad2 = (n: number) => String(n).padStart(2, '0');
