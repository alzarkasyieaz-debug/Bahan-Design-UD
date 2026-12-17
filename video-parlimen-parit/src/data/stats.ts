// SEMUA angka, label, status dan sumber yang dipaparkan dalam video.
// Sunting di sini sahaja — komponen membaca daripada fail ini.
// Setiap angka mesti mempunyai sumber, tarikh dan konteks.

export type Status =
  | 'Isu dibangkitkan'
  | 'Cadangan dikemukakan'
  | 'Dijawab kementerian'
  | 'Dalam tindakan'
  | 'Diluluskan'
  | 'Selesai dan disahkan';

export const MP = {
  name: 'YB Ustaz Muhammad Ismi bin Mat Taib',
  nameShort: 'YB Ustaz Muhammad Ismi Mat Taib',
  role: 'Ahli Parlimen P069 Parit, Perak',
  seat: 'P069 Parit',
  state: 'Perak',
  parliament: 'Parlimen Ke-15',
  period: '2022–2026',
};

export const S02 = {
  timeline: ['2022', '2023', '2024', '2025', '2026'],
  timelineNotes: ['Dipilih · Nov 2022', 'Belanjawan 2024', 'Belanjawan 2025', 'Belanjawan 2026', 'Belanjawan 2027'],
  counters: [
    { value: 15, prefix: 'Ke-', label: 'Parlimen', suffix: '' },
    { value: 21, label: 'Soalan lisan bernombor yang sampai ke giliran' },
    { value: 11, label: 'Rang undang-undang dengan giliran ucapan direkodkan' },
  ],
  budget: 'Rekod perbahasan Belanjawan 2023 hingga 2027',
  note: 'Statistik indeks Election.my berdasarkan Hansard sehingga 30 November 2026. Bukan jumlah keseluruhan penglibatan atau kehadiran.',
  source: 'Election.my (indeks Hansard) · sehingga 30 Nov 2026',
};

export const S03 = {
  caseTitle: 'Kajian kes pesawah Batu 13, Bota Kiri',
  rows: [
    { label: 'Hasil padi', value: 7600, unit: 'kg' },
    { label: 'Potongan pemutuan', value: 72, unit: '%' },
    { label: 'Nilai asal', value: 11400, prefix: 'RM' },
    { label: 'Bayaran diterima', value: 3192, prefix: 'RM' },
    { label: 'Perbezaan nilai', value: 8208, prefix: 'RM' },
  ],
  donut: { received: 28, deducted: 72 },
  caveat: 'Satu contoh kes yang dibentangkan di Dewan Rakyat — bukan purata keseluruhan pesawah.',
  issues: [
    'Pengezonan jelapang padi',
    'Semakan potongan pemutuan',
    'Penambahbaikan sistem pengairan',
    'Kos operasi pertanian',
    'Peluasan kad fleet diesel',
    'Pembangunan tanah pertanian terbiar',
  ],
  status: 'Isu dibangkitkan' as Status,
  source: 'Hansard Dewan Rakyat, 13 Oktober 2026 (Belanjawan 2027)',
};

export const S04 = {
  // Kedudukan ilustratif dalam kawasan P.069 (bukan koordinat GPS) — untuk visual peta sahaja
  places: [
    { name: 'Parit Enam, Layang-Layang Kiri', x: 0.32, y: 0.42 },
    { name: 'Simpang Tiga', x: 0.52, y: 0.28 },
    { name: 'Kubang Ikan', x: 0.66, y: 0.46 },
    { name: 'Batu 30', x: 0.42, y: 0.66 },
    { name: 'Rimba Raja', x: 0.24, y: 0.74 },
    { name: 'Parit 14', x: 0.72, y: 0.7 },
    { name: 'Sungai Senin', x: 0.58, y: 0.86 },
  ],
  evacuated: 195,
  date: '25 November 2025',
  pps: 'PPS SK Layang-Layang Kiri',
  asks: ['Sistem saliran', 'Kolam takungan', 'Pengorekan parit', 'Penyelarasan agensi (JPS, PBT, kementerian)'],
  status: 'Isu dibangkitkan' as Status,
  mapNote: 'Kedudukan titik adalah ilustratif, bukan koordinat sebenar.',
  source: 'Hansard Dewan Rakyat, 5 November 2026',
};

export const S05 = {
  villages: ['Kampung Suak Padi', 'Kampung Sungai Perah', 'Kampung Tumbuh Hangat', 'Kampung Gedung Batu'],
  needs: ['Penurapan jalan', 'Bekalan air bersih', 'Lampu jalan', 'Kemudahan asas', 'Keperluan tanah generasi muda', 'Pecahan peruntukan JAKOA'],
  status: 'Isu dibangkitkan' as Status,
  source: 'Hansard Dewan Rakyat, 5 November 2026',
};

export const S06 = {
  hospital: {
    title: 'Hospital Changkat Melintang',
    items: ['Status pengoperasian', 'Kekurangan kakitangan', 'Cadangan pemanfaatan bangunan', 'Kemudahan rawatan pesakit luar'],
  },
  clinic: {
    title: 'Klinik Kesihatan Parit',
    items: ['Cadangan klinik baharu', 'Akses mesra OKU & warga emas', 'Keperluan perkhidmatan fisioterapi'],
  },
  status: 'Isu dibangkitkan; penyelesaian terkini perlu disahkan.',
  source: 'Rekod perbahasan Dewan Rakyat & laporan media 2025',
};

export const S07 = {
  allowance: { from: 250, to: 350, pct: 40 },
  quota: { from: 80, to: 150, pct: 87.5 },
  banner: 'CADANGAN DALAM BELANJAWAN 2026 — BUKAN KELULUSAN',
  status: 'Cadangan dikemukakan' as Status,
  source: 'Hansard Dewan Rakyat, 14 Oktober 2025',
};

export const S08 = {
  quota: 40,
  price: 'BAWAH RM200,000',
  cards: ['Skim sewa untuk milik', 'Skim Jaminan Kredit Perumahan (SJKP)', 'Peluasan akses pembiayaan luar bandar', 'Harga rumah mengikut kemampuan pendapatan'],
  status: 'Cadangan dikemukakan' as Status,
  source: 'Hansard Dewan Rakyat, 13 Oktober 2026',
};

export const S09 = {
  total: 7, // RM juta, "hampir"
  raised: 2, // RM juta, "melebihi"
  balance: 5, // RM juta, "sekitar"
  labels: { total: 'Anggaran kos: Hampir RM7 juta', raised: 'Dana AJK masjid: Melebihi RM2 juta', balance: 'Anggaran baki: Sekitar RM5 juta' },
  debates: ['Belanjawan 2026', 'Belanjawan 2027', 'Kamar Khas'],
  note: 'Angka berdasarkan ucapan, bukan penyata kewangan masjid yang telah diaudit.',
  illus: 'Ilustrasi konsep — bukan reka bentuk sebenar masjid',
  status: 'Isu dibangkitkan' as Status,
  source: 'Hansard Dewan Rakyat, 13 Oktober 2026',
};

export const S10 = {
  kpis: [
    { value: 97.84, dp: 2, suffix: '%', label: 'Kebolehpasaran graduan IKBN Seri Iskandar 2026' },
    { value: 26, label: 'Webinar keusahawanan 2023–2025' },
    { value: 3290, label: 'Belia mendapat manfaat webinar' },
    { value: 7305, label: 'Belia dibimbing melalui APBM Batu Gajah' },
  ],
  bars: [
    { label: '2023', value: 2003 },
    { label: '2024', value: 2588 },
    { label: '2025', value: 2714 },
  ],
  barTitle: 'Belia dibimbing — APBM Batu Gajah',
  issues: ['Akses TVET', 'Peluang pekerjaan', 'Ekonomi digital', 'Pertanian pintar', 'Keusahawanan', 'Akses kepada tanah terbiar'],
  caveat: 'Statistik kementerian — bukan khusus kepada semua penduduk Parit dan bukan jumlah penerima bantuan peribadi Ahli Parlimen.',
  status: 'Dijawab kementerian' as Status,
  source: 'Jawapan Kementerian Belia dan Sukan · Hansard Dewan Rakyat, 26 November 2026',
};

export const S11 = {
  issues: [
    'Kos sara hidup', 'Pengagihan peruntukan pembangunan', 'Pendidikan tahfiz', 'Industri halal', 'Keselamatan siber',
    'Tadbir urus kewangan', 'Liputan internet luar bandar', 'Pemerdagangan manusia', 'Penguatkuasaan pakej umrah', 'Perdagangan antarabangsa',
  ],
  note: 'Slot keratan media: hanya keratan sebenar yang disahkan berserta tarikh laporan. Tiada keratan direka.',
  source: 'Hansard Dewan Rakyat (pelbagai tarikh)',
};

export const S12 = {
  programs: [
    'Misi bantuan & pembersihan banjir', 'Ziarah kebajikan', 'Bantuan persekolahan', 'Program kemasyarakatan', 'Kempen Jom Solat',
    'Program sukan & rekreasi', 'Santunan masyarakat Orang Asli', 'Lawatan & dialog bersama pesawah', 'Santunan peniaga kecil',
    'Bantuan asnaf', 'Program bersama masjid & surau', 'Ziarah takziah', 'Bantuan peralatan pesakit',
  ],
  stats: [
    { value: 120, suffix: ' PESERTA', label: 'Fun Ride PARIT Best · Ogos 2024' },
    { value: 40, suffix: ' KM', label: 'Jarak kayuhan program' },
    { value: 100, suffix: ' ASNAF', label: 'Program Ingatan Kasih Ambang Syawal · DUN Bota · Mac 2025' },
  ],
  extra: 'Program Bantuan Back To School · Januari 2026',
  note: 'Program dilaksanakan bersama penganjur, pusat khidmat, organisasi dan agensi. Penerima manfaat tidak dikaitkan secara eksklusif kepada Ahli Parlimen.',
  source: 'Dokumentasi program — perlu disahkan dengan foto, tarikh & rekod asal',
};

export const S13 = {
  title: 'PARIT 360',
  subtitle: 'REKOD PERKHIDMATAN 2022–2026',
  modules: [
    { name: 'Ucapan Dewan Rakyat', stage: 0 },
    { name: 'Soalan Parlimen', stage: 1 },
    { name: 'Pertanian', stage: 0 },
    { name: 'Infrastruktur', stage: 0 },
    { name: 'Kesihatan', stage: 0 },
    { name: 'Kebajikan', stage: 0 },
    { name: 'Pembangunan belia', stage: 1 },
    { name: 'Program masyarakat', stage: 0 },
  ],
  stages: ['Isu dibangkitkan', 'Jawapan kementerian', 'Tindakan susulan', 'Kelulusan', 'Pelaksanaan'],
  note: 'Tiada isu ditanda selesai tanpa dokumen pengesahan. Peringkat di atas hanya setakat rekod yang tersedia.',
};

export const STATUS_LEGEND: Status[] = [
  'Isu dibangkitkan', 'Cadangan dikemukakan', 'Dijawab kementerian', 'Dalam tindakan', 'Diluluskan', 'Selesai dan disahkan',
];

export const SOURCES = [
  { label: 'Hansard Dewan Rakyat', url: 'https://hansard.parlimen.gov.my/' },
  { label: 'Portal Rasmi Parlimen Malaysia', url: 'https://www.parlimen.gov.my/' },
  { label: 'Election.my — Muhammad Ismi Mat Taib', url: 'https://election.my/person/muhammad-ismi-mat-taib' },
  { label: 'MyMP — Muhammad Ismi Mat Taib', url: 'https://mymp.org.my/p/muhammad-ismi-mat-taib' },
  { label: 'Hansard DR 14 Okt 2025', url: 'https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2025-10-14' },
  { label: 'Hansard DR 13 Okt 2026', url: 'https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2026-10-13' },
  { label: 'Hansard DR 5 Nov 2026', url: 'https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2026-11-05' },
  { label: 'Hansard DR 26 Nov 2026', url: 'https://hansard.parlimen.gov.my/hansard/dewan-rakyat/2026-11-26' },
  { label: 'Sempadan peta: DOSM / data.gov.my (aksara-front geojson)', url: 'https://github.com/dosm-malaysia/aksara-front' },
  { label: '8 infografik rujukan "Siri Isu Parlimen Parit" (1/8–8/8) dibekalkan pengguna', url: '' },
];
