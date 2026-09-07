// Branding untuk EVENT/KOMPETISI yang sedang memakai platform ini -- boleh
// diganti bebas setiap kali BlueForge dipakai lomba baru (logo, nama,
// warna, penyelenggara). Ganti nilai di bawah untuk event berikutnya.
//
// SENGAJA TIDAK ADA identitas platform (nama "BlueForge", kredit "n0xnull")
// di file ini -- itu kredit permanen yang hidup di kode layout/komponen
// (web/components/branding.tsx, web/app/layout.tsx,
// agent/ui/templates/index.html), bukan di config yang gampang
// diganti-ganti seperti file ini. Lihat NOTICE.md di root repo untuk
// penjelasan lengkap kenapa dipisah begini.

export const EVENT_BRANDING = {
  event_name: "FITCOM 4.0",
  event_full_name: "Faculty of Informatics Technology Competition",
  organizer: "Universitas Dinamika",
  logo_path: "/branding/fitcom-logo.png",
  logo_alt: "FITCOM 4.0 — Universitas Dinamika",
} as const;
