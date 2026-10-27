"""Check: /etc/cron.allow ada dan hanya memuat 'root'.

PASS bila berkas /etc/cron.allow ADA dan semua baris aktif (bukan komentar)
hanya 'root'. Berkas TIDAK ada = GAGAL (default sistem), jadi soal ini tidak
mungkin "terjawab sendiri" walau penanaman celah di provision.sh gagal.
"""
import os

PATH = "/etc/cron.allow"


def run(ctx=None):
    path = (ctx or {}).get("cron_allow_path", PATH)
    try:
        if not os.path.isfile(path):
            return {"passed": False, "evidence": {"cron_allow": "tidak ada"}}
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            users = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
        extra = [u for u in users if u != "root"]
        return {"passed": len(extra) == 0, "evidence": {"allowed_users": users, "extra": extra}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
