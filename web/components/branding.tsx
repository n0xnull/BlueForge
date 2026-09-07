// Komponen identitas — dua lapis yang SENGAJA dipisah:
//
// 1. <EventBrandHeader> — logo & nama EVENT (FITCOM, dst.), diambil dari
//    web/lib/event-branding.ts yang boleh diganti tiap event.
// 2. <PoweredByBlueForge> — kredit PLATFORM yang permanen (nama BlueForge +
//    pembuat n0xnull). Ini TIDAK membaca event-branding.ts secara sengaja:
//    mengganti config event tidak boleh otomatis ikut menghapus kredit ini.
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
        Platform by <strong>BlueForge</strong> · dibuat oleh{" "}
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
          {tag ? ` · ${tag}` : ""} · {EVENT_BRANDING.organizer}
        </div>
        <PoweredByBlueForge />
      </div>
    </div>
  );
}
