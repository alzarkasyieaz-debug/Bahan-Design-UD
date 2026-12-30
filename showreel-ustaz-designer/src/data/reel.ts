export const FPS = 30;
export const W = 1920;
export const H = 1080;
/** Versi potret: Reels, TikTok, Shorts, status WhatsApp */
export const PW = 1080;
export const PH = 1920;
/** 120 BPM: 1 hentakan = 15 bingkai */
export const BEAT = 15;

export const SCENES = [
  { id: 'pembuka', from: 0, dur: 120 },
  { id: 'nama', from: 120, dur: 150 },
  { id: 'karusel', from: 270, dur: 120 },
  { id: 'latihan', from: 390, dur: 450 },
  { id: 'grafik', from: 840, dur: 420 },
  { id: 'umrah', from: 1260, dur: 360 },
  { id: 'video', from: 1620, dur: 540 },
  { id: 'buku', from: 2160, dur: 240 },
  { id: 'penutup', from: 2400, dur: 300 },
] as const;

export const TOTAL_FRAMES = 2700;

/** Karya reka bentuk UD Creative Empire. Bahagian harga dan telefon sudah dipotong pada fail imej. */
export const WORKS = {
  scroll: { src: 'img/ebook-scroll.jpg', w: 1000, h: 1296 },
  cikgu: { src: 'img/ebook-cikgu.jpg', w: 1000, h: 1336 },
  hari30: { src: 'img/ebook-30hari.jpg', w: 1000, h: 1400 },
  claude: { src: 'img/ebook-claude.jpg', w: 900, h: 1267 },
  coaching: { src: 'img/poster-coaching.jpg', w: 1200, h: 1033 },
  dakwah: { src: 'img/poster-dakwah.jpg', w: 1024, h: 850 },
  empat: { src: 'img/poster-empat.jpg', w: 1000, h: 1097 },
  iklan: { src: 'img/poster-iklan.jpg', w: 1000, h: 1096 },
  phd: { src: 'img/poster-phd.jpg', w: 1000, h: 1093 },
  kombo: { src: 'img/poster-kombo.jpg', w: 1100, h: 810 },
} as const;
export type WorkId = keyof typeof WORKS;

/** Bahan Darul Mubarak Travel & Tours. Nombor telefon sudah dipotong pada fail imej. */
export const UMRAH = {
  helaian: 'img/dm-slaid.jpg',
  niat: 'img/dm-niat.jpg',
  tawaf: 'img/dm-tawaf.jpg',
  saie: 'img/dm-saie.jpg',
  cukur: 'img/dm-cukur.jpg',
  tertib: 'img/dm-tertib.jpg',
  bunting: 'img/dm-bunting.jpg',
  kalendar: 'img/dm-kalendar.jpg',
  online: 'img/dm-online.jpg',
} as const;

export const PHOTOS = {
  kot: 'img/potret-kot.webp',
  biru: 'img/potret-biru.webp',
  mic: 'img/ceramah-mic.jpg',
  buku: 'img/potret-buku.jpg',
  baca: 'img/potret-baca.jpg',
  laptop: 'img/potret-laptop.jpg',
  tangan: 'img/latihan-tangan.jpg',
  kelas1: 'img/latihan-1.jpg',
  kelas2: 'img/latihan-2.jpg',
  kelas3: 'img/latihan-3.jpg',
  walid: 'img/buku-walid.webp',
} as const;

export const CLIPS = {
  tenang: 'video/tenang.mp4',
  caption: 'video/caption.mp4',
  gugup: 'video/gugup.mp4',
  jawi: 'video/jawi.mp4',
  empatA: 'video/empat-a.mp4',
  empatB: 'video/empat-b.mp4',
  empatC: 'video/empat-c.mp4',
  terapungSiang: 'video/terapung-siang.mp4',
  terapungSenja: 'video/terapung-senja.mp4',
  terapungMalam: 'video/terapung-malam.mp4',
} as const;

/** Semua fakta daripada CV dan slaid Profil Trainer pengguna. */
export const COPY = {
  brand: 'Ustaz Designer',
  fullName: 'Zulhafeez Ahmad Zahidi Al-Hafiz',
  roles: ['HRD Corp Accredited Trainer', 'Pengasas UD Creative Empire'],
  handle: '@UstazDesigner',
  categories: ['Latihan', 'Reka Grafik', 'Video', 'AI', 'Penulisan'],
  sectors: ['Kerajaan', 'Swasta', 'IPT', 'Sekolah'],
  topics: [
    ['Reka grafik', 'Photoshop & Canva'],
    ['Suntingan video', 'Premier Pro & CapCut'],
    ['Kandungan media sosial', 'Facebook, TikTok & YouTube'],
    ['Pengucapan awam', 'Ucapan & pembentangan'],
    ['Penulisan', 'Kreatif, copywriting & berita'],
    ['Kecerdasan buatan', 'AI dalam lapangan kerja'],
  ],
  accreditation: 'Akreditasi sah 7 Ogos 2024 hingga 7 Ogos 2027',
  books: [
    ['Sifat Pejuang Islam Terbilang', 'Diterbitkan di Mesir'],
    ['Suami Sehebat Rasulullah Isteri Setanding Khadijah', 'Must Read'],
    ['Antologi Bersama', 'Hamare Publication'],
    ['Nota Hati Seorang Walid', 'UD Creative Empire'],
    ['Nak Kahwin Tapi..', 'Nuktah'],
  ],
  /** Bilangan halaman fail Canva Kursus Umrah pada 30 Disember 2026 */
  umrahSlides: 106,
  umrahOrg: 'Darul Mubarak Travel & Tours',
  slogan: 'Empowering People Through Technology, Creativity & Practical Skills.',
} as const;
