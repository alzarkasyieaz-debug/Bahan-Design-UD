// Semua masa dalam saat pada garis masa induk (vo-master.wav, 125.08 s).
// Masa diambil daripada cap masa perkataan ElevenLabs + ofset segmen.
export const FPS = 30;
export const DURATION_S = 125.08;
export const TOTAL_FRAMES = Math.ceil(DURATION_S * FPS);

export type Cue = { start: number; end: number; lines: [string, string?] };

export const SUBS: Cue[] = [
  { start: 2.14, end: 5.68, lines: ['Kadangkala kita merasakan', 'rezeki kita terlalu sedikit.'] },
  { start: 6.0, end: 8.8, lines: ['Tetapi pernahkah kita bertanya', 'kepada diri sendiri,'] },
  { start: 9.04, end: 11.96, lines: ['adakah rezeki itu hanya', 'berupa wang dan harta?'] },
  { start: 13.72, end: 16.12, lines: ['Rezeki adalah pemberian', 'daripada Allah,'] },
  { start: 16.2, end: 19.96, lines: ['yang diagihkan kepada setiap makhluk', 'menurut kadar tertentu,'] },
  { start: 20.04, end: 22.56, lines: ['berdasarkan hikmah', 'kebijaksanaan Allah.'] },
  { start: 24.34, end: 26.1, lines: ['Rezeki bukan hanya harta.'] },
  { start: 26.34, end: 29.14, lines: ['Jasad yang sihat,', 'anak dan cucu,'] },
  { start: 29.18, end: 31.7, lines: ['makanan dan minuman', 'yang dapat dinikmati,'] },
  { start: 31.74, end: 34.9, lines: ['pakaian yang dipakai,', 'kenderaan yang dinaiki,'] },
  { start: 35.02, end: 37.46, lines: ['bahkan tempat berteduh', 'yang kita diami,'] },
  { start: 37.62, end: 39.78, lines: ['semuanya adalah', 'rezeki daripada Allah.'] },
  { start: 41.66, end: 43.86, lines: ['Rezeki hanya datang', 'daripada Allah.'] },
  { start: 44.06, end: 46.94, lines: ['Tanggungjawab manusia adalah', 'memakmurkan dunia,'] },
  { start: 46.98, end: 50.78, lines: ['dengan memperhambakan diri kepada Allah', 'melalui pelbagai usaha.'] },
  { start: 52.79, end: 57.02, lines: ['Setelah kita berusaha, berdoalah', 'dan bertawakallah kepada Allah.'] },
  { start: 57.22, end: 60.9, lines: ['Kerana Allah jualah yang menentukan', 'dan mengurniakan rezeki'] },
  { start: 60.98, end: 62.74, lines: ['kepada setiap makhluk-Nya.'] },
  { start: 86.74, end: 93.06, lines: ['"Dan tidaklah Aku ciptakan jin dan manusia', 'melainkan untuk mereka memperhambakan diri kepada-Ku.'] },
  { start: 93.38, end: 96.38, lines: ['Tidaklah Aku mahukan daripada mereka', 'sebarang rezeki,'] },
  { start: 96.58, end: 100.1, lines: ['dan tidaklah Aku mahu', 'mereka memberi makan kepada-Ku.'] },
  { start: 100.14, end: 104.26, lines: ['Sesungguhnya Allah, Dialah sebenar-benar', 'Maha Pemberi Rezeki,'] },
  { start: 104.34, end: 107.14, lines: ['lagi memiliki kekuatan,', 'lagi Maha Kukuh."'] },
  { start: 109.67, end: 112.96, lines: ['Jangan terlalu sibuk menghitung', 'rezeki yang belum kita miliki,'] },
  { start: 113.2, end: 118.16, lines: ['sehingga kita terlupa mensyukuri segala rezeki', 'yang telah Allah kurniakan kepada kita.'] },
];

// Babak: julat masa untuk gerakan kamera & latar
export const SCENES = [
  { id: 1, start: 0, end: 12.9 },
  { id: 2, start: 12.9, end: 23.4 },
  { id: 3, start: 23.4, end: 40.6 },
  { id: 4, start: 40.6, end: 51.6 },
  { id: 5, start: 51.6, end: 64.66 },
  { id: 6, start: 64.66, end: 108.3 },
  { id: 7, start: 108.3, end: 118.4 },
  { id: 8, start: 118.4, end: DURATION_S },
];

// Kata kunci kinetik emas
export type Kw = { start: number; end: number; text: string; num?: string; big?: boolean };
export const KEYWORDS: Kw[] = [
  { start: 9.0, end: 12.6, text: 'REZEKI BUKAN SEKADAR HARTA', big: true },
  { start: 14.63, end: 22.9, text: 'PEMBERIAN ALLAH' },
  { start: 18.84, end: 22.9, text: 'KETENTUAN ALLAH' },
  { start: 20.68, end: 22.9, text: 'HIKMAH ALLAH' },
  { start: 41.66, end: 51.2, text: 'ALLAH MAHA PEMBERI REZEKI', big: true },
  { start: 44.06, end: 51.2, text: 'USAHA ADALAH TANGGUNGJAWAB' },
  { start: 53.3, end: 63.6, text: 'USAHA', num: '01' },
  { start: 54.26, end: 63.6, text: 'DOA', num: '02' },
  { start: 55.42, end: 63.6, text: 'TAWAKAL', num: '03' },
];

// Senarai nikmat (Babak 03) — muncul satu demi satu
export const BLESSINGS = [
  { t: 26.34, text: 'KESIHATAN' },
  { t: 27.86, text: 'KELUARGA' },
  { t: 29.18, text: 'MAKANAN DAN MINUMAN' },
  { t: 31.74, text: 'PAKAIAN' },
  { t: 33.34, text: 'KENDERAAN' },
  { t: 35.02, text: 'TEMPAT TINGGAL' },
];
export const BLESSING_END = 40.2;
export const BLESSING_SUMMARY = { start: 37.62, text: 'SETIAP NIKMAT ADALAH REZEKI' };

// Ayat al-Quran (Rasm Uthmani, disahkan dengan Tanzil) — paparan senyap
export const AYAT = [
  { no: 56, start: 65.0, end: 71.6, text: 'وَمَا خَلَقۡتُ ٱلۡجِنَّ وَٱلۡإِنسَ إِلَّا لِيَعۡبُدُونِ' },
  { no: 57, start: 71.8, end: 78.4, text: 'مَآ أُرِيدُ مِنۡهُم مِّن رِّزۡقٖ وَمَآ أُرِيدُ أَن يُطۡعِمُونِ' },
  { no: 58, start: 78.6, end: 86.3, text: 'إِنَّ ٱللَّهَ هُوَ ٱلرَّزَّاقُ ذُو ٱلۡقُوَّةِ ٱلۡمَتِينُ' },
];
export const RAZZAQ = { start: 100.14, end: 107.6, ar: 'ٱلرَّزَّاقُ', ms: 'ALLAH MAHA PEMBERI REZEKI' };
export const QURAN_SECTION = { start: 64.66, end: 108.0 };
