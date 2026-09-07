// Komponen identitas — dua lapis yang SENGAJA dipisah:
//
// 1. <EventBrandHeader> — logo & nama EVENT (FITCOM, dst.), diambil dari
//    web/lib/event-branding.ts yang boleh diganti tiap event. Hanya berisi
//    identitas event -- TIDAK memuat kredit platform (lihat poin 2).
// 2. <PoweredByBlueForge> — kredit PLATFORM yang permanen (nama BlueForge +
//    pembuat n0xnull). Sengaja dipisah dari EventBrandHeader dan dirender
//    manual di FOOTER tiap halaman (bukan di header dekat logo event),
//    supaya branding event tetap yang paling menonjol di atas, sementara
//    kredit platform tetap ada & konsisten di bagian bawah setiap halaman.
//    Ini TIDAK membaca event-branding.ts secara sengaja: mengganti config
//    event tidak boleh otomatis ikut menghapus kredit ini.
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
      <img src={EVENT_BRANDING.logo_path} alt={EVENT_BRANDING.logo_alt} className="event-logo" />
      <div>
        <div className="sub">
          {EVENT_BRANDING.event_full_name}
          {tag ? ` · ${tag}` : ""}
        </div>
        {/* Nama penyelenggara sengaja dipisah jadi baris sendiri, font lebih
            besar & tebal, supaya lebih menonjol dibanding sub-judul event. */}
        <div className="organizer">{EVENT_BRANDING.organizer}</div>
      </div>
    </div>
  );
}
