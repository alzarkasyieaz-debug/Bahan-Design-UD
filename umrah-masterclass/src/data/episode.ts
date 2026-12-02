import { Item } from '../scenes/Board';
// ====== DATA EPISOD (tukar fail ini untuk episod lain — templat kekal sama) ======
// Sumber: artifak "KURSUS UMRAH INTERAKTIF" slaid #12 (= slaid asal Darul Mubarak no. 18)
export const EP = {
  series: 'Sharing Moment',
  courseTitle: ['UMRAH', 'INTERAKTIF'],                // atas permintaan pengguna
  tagline: 'Fahami Dengan Tenang, Ibadah Jadi Senang', // slaid 1
  moduleNo: '01',
  moduleName: 'Asas Umrah',                            // Bahagian 01 dalam slaid
  episodeTitle: 'Rukun & Wajib Umrah',                 // tajuk slaid 12
  slideNo: 12,
  slideTotal: 69,
  speaker: {                                           // slaid 1 & 3 (profil mutawwif)
    name: 'Ustaz Zulhafeez Ahmad Zahidi Al-Hafiz',
    role: 'Mutawwif',
    org: 'UmrahSaf.com',
  },
  next: 'Bahagian 02 — Miqat, Niat & Ihram',
};
// Tujuh perkara (slaid 12) — nama & kategori disalin; penerangan = teks simulasi slaid asal
export const ITEMS: Item[] = [
  { name: 'Niat Ihram Umrah', cat: 'rukun', desc: 'Rukun 1 · Berniat di dalam hati memasuki ibadah umrah — lafaz membantu.' },
  { name: 'Di Miqat', cat: 'wajib', desc: 'Wajib · Niat ihram mesti dibuat sebelum melepasi sempadan miqat.' },
  { name: 'Jaga Larangan Ihram', cat: 'wajib', desc: 'Wajib · Selepas niat, elakkan semua larangan sehingga bertahallul.' },
  { name: 'Tawaf', cat: 'rukun', desc: 'Rukun 2 · 7 pusingan, Kaabah di sebelah kiri, bermula & berakhir di Hajarul Aswad.' },
  { name: 'Sa‘ie', cat: 'rukun', desc: 'Rukun 3 · 7 perjalanan, bermula di Safa dan berakhir di Marwah.' },
  { name: 'Tahallul', cat: 'rukun', desc: 'Rukun 4 · Bercukur atau bergunting sekurang-kurangnya 3 helai rambut selepas sa‘ie.' },
  { name: 'Tertib', cat: 'rukun', desc: 'Rukun 5 · Niat → Tawaf → Sa‘ie → Bercukur, mengikut susunan.' },
];
export const PHOTOS = ['st-ihram.jpg', 'mq-birali.jpg', 'ihram-lelaki.jpg', 'kaabah-tawaf.jpg', 'saie-atas.jpg', 'st-cukur.jpg', undefined];
// Lafaz niat umrah (teks Arab daripada slaid asal 26, seperti dalam simulasi slaid 12)
export const NIAT_AR = 'نَوَيْتُ الْعُمْرَةَ وَأَحْرَمْتُ بِهَا لِلَّهِ تَعَالَى';
