/* =========================================================================
   KONFIGURASI PROFIL — kemas kini maklumat di sini sahaja.
   Medan yang dibiarkan kosong ("") akan dipaparkan sebagai placeholder
   dan butang berkaitan akan memaparkan notis "pautan belum dikemas kini".
   ========================================================================= */
window.PROFILE_CONFIG = {
  // Maklumat perhubungan (isi dengan maklumat sebenar)
  contact: {
    phoneDisplay: "",            // cth: "+60 12-345 6789"
    whatsappNumber: "",          // format antarabangsa tanpa + / ruang, cth: "60123456789"
    whatsappMessage: "Assalamualaikum Ustaz Designer, saya berminat untuk menempah sesi latihan.",
    email: "",                   // cth: "hello@domain.com"
    website: "",                 // cth: "https://udcreativeempire.com"
    facebook: "",                // URL penuh
    instagram: "",               // URL penuh
    tiktok: ""                   // URL penuh
  },

  // Pautan tempahan latihan (borang Google / laman tempahan). Jika kosong,
  // butang "Book a Training" akan menggunakan WhatsApp (jika nombor diisi).
  bookingUrl: "",

  // Logo UD Creative Empire (letak fail di assets/img/, cth "assets/img/logo-ud.png").
  // Jika kosong, wordmark tipografi digunakan.
  logo: "",

  // Galeri sijil & testimoni SEBENAR. Bahagian galeri hanya dipaparkan
  // jika senarai ini mempunyai item. Jangan masukkan sijil rekaan.
  // cth: { image: "assets/img/sijil-hrdcorp.jpg", title: "HRD Corp Accredited Trainer", note: "" }
  certificates: [],

  // cth: { quote: "....", name: "Nama Peserta", role: "Jawatan, Organisasi" }
  testimonials: []
};
