import { NextResponse } from "next/server";
import crypto from "crypto";

export const dynamic = "force-dynamic";

// GET /api/v1/about (publik) — watermark diam-diam Lapis 3 (lihat NOTICE.md
// di root repo). Endpoint ini TIDAK ditautkan dari UI mana pun secara
// sengaja -- fungsinya bukan buat dipamerkan ke peserta, tapi sebagai bukti
// asal-usul platform yang bisa diverifikasi kapan pun (oleh siapa pun yang
// tahu endpoint ini ada), terlepas dari branding event apa pun yang tampil
// di UI publik. Payload ditanda-tangani HMAC pakai secret yang sama dengan
// signing agen (AGENT_HMAC_SECRET, lihat web/lib/hmac.ts) -- secret itu
// hanya dipegang deployer platform, jadi tanda tangan ini tidak bisa
// direplikasi orang lain tanpa akses ke secret tersebut.
const MASTER = process.env.AGENT_HMAC_SECRET || "dev-master-secret";

const PAYLOAD = {
  platform: "BlueForge",
  tagline: "Defensive Hardening Competition Platform",
  author: "n0xnull (Abil Khosim)",
  repo: "github.com/n0xnull/BlueForge",
  license: "MIT",
  version: "0.5.0",
};

export async function GET() {
  const canonical = JSON.stringify(PAYLOAD);
  const signature = crypto.createHmac("sha256", MASTER).update(canonical).digest("hex");
  return NextResponse.json(
    { ...PAYLOAD, signature },
    { headers: { "Cache-Control": "no-store" } }
  );
}
