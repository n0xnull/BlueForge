// Komponen identitas — dua lapis, SENGAJA tetap terpisah sumbernya walau
// kini sama-sama tampil di header:
//
// 1. <EventBrandHeader> — logo & nama EVENT (FITCOM, dst.), diambil dari
//    web/lib/event-branding.ts yang boleh diganti tiap event, DITAMBAH logo
//    BlueForge (ikon tetap, bukan dari event-branding.ts) di sisi kanannya
//    -- jadi header selalu menampilkan identitas event & platform sekaligus.
// 2. <PoweredByBlueForge> — kredit PLATFORM tekstual (nama BlueForge +
//    pembuat n0xnull), tetap dirender manual di FOOTER tiap halaman sebagai
//    kredit permanen kedua (bukan cuma ikon di header) yang independen dari
//    config event mana pun.
//    Ikon BlueForge di EventBrandHeader TIDAK membaca event-branding.ts --
//    mengganti config event tidak boleh otomatis ikut menghapus identitas
//    platform ini, baik yang di header maupun yang di footer.
//    Lihat NOTICE.md di root repo.
import { EVENT_BRANDING } from "@/lib/event-branding";

export function PoweredByBlueForge({ align = "left" }: { align?: "left" | "center" }) {
  return (
    <div
      className="powered-by"
      style={align === "center" ? { justifyContent: "center" } : undefined}
    >
      <img src="/blueforge-icon-256.png" alt="BlueForge" />
      <span>
        Platform by <strong>BlueForge</strong> · built by{" "}
        <a href="https://github.com/n0xnull/BlueForge" target="_blank" rel="noreferrer">
          n0xnull
        </a>
      </span>
    </div>
  );
}

export function EventBrandHeader({ tag }: { tag?: string }) {
  return (
    <div className="brand">
      <div className="brand-logos">
        <img src={EVENT_BRANDING.logo_path} alt={EVENT_BRANDING.logo_alt} className="event-logo" />
        <img src="/blueforge-icon-256.png" alt="BlueForge" className="brand-logo-right" />
      </div>
      <div className="sub">
        {EVENT_BRANDING.event_full_name}
        {tag ? ` · ${tag}` : ""}
      </div>
      {/* Nama penyelenggara sengaja dipisah jadi baris sendiri, font lebih
          besar & tebal, supaya lebih menonjol dibanding sub-judul event. */}
      <div className="organizer">{EVENT_BRANDING.organizer}</div>
    </div>
  );
}
