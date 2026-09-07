import "./globals.css";
import type { Metadata } from "next";
import { EVENT_BRANDING } from "@/lib/event-branding";

export const metadata: Metadata = {
  title: `${EVENT_BRANDING.event_name} — powered by BlueForge`,
  description: "Defend. Harden. Compete. — papan skor lomba hardening realtime.",
  icons: {
    icon: "/blueforge-icon-256.png",
    shortcut: "/blueforge-icon-256.png",
    apple: "/blueforge-icon-256.png",
  },
};

// Watermark diam-diam (Lapis 3, lihat NOTICE.md): banner kecil di console
// browser tiap halaman dimuat. Tidak mengganggu tampilan sama sekali --
// tujuannya cuma jejak bukti asal-usul platform yang tetap ada walau
// tampilan/branding event di atasnya berganti-ganti.
const CONSOLE_BANNER = `
console.log(
  "%cBlueForge%c — Defensive Hardening Competition Platform\n%cdibuat oleh n0xnull (Abil Khosim) · github.com/n0xnull/BlueForge",
  "font-weight:bold;font-size:14px;color:#5b8cff", "color:inherit", "color:#8a97b4;font-size:11px"
);
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="id">
      <body>
        {children}
        <script dangerouslySetInnerHTML={{ __html: CONSOLE_BANNER }} />
      </body>
    </html>
  );
}
