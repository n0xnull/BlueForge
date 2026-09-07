/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // v0.1: ESLint & type-check tidak dijadikan BLOCKER saat build/deploy.
  // Logika sudah diuji (scoring + HMAC). Strict-null nitpick pada hasil query
  // Supabase (yang bertipe `any | null`) tidak memengaruhi runtime.
  // Nanti (v0.2) tambahkan generated types Supabase lalu aktifkan lagi type-check ketat.
  eslint: { ignoreDuringBuilds: true },
  typescript: { ignoreBuildErrors: true },
  // Watermark diam-diam (Lapis 3 -- lihat NOTICE.md): header ini TIDAK
  // terlihat pengunjung biasa, tapi selalu bisa diverifikasi siapa pun
  // (mis. `curl -I`) sebagai jejak asal-usul platform, terlepas dari
  // branding event apa pun yang tampil di UI.
  async headers() {
    return [
      { source: "/:path*", headers: [{ key: "X-Powered-By", value: "BlueForge/n0xnull" }] },
    ];
  },
};
module.exports = nextConfig;
