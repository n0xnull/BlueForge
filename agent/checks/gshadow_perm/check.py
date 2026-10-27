"""Check: /etc/gshadow tidak bisa diakses other dan tidak writable group (mode <= 640).

Default sistem = AMAN, jadi soal ini hanya GAGAL setelah provision.sh menanam
celahnya (verify-plant.py memastikannya). Perbaikan berupa BERKAS -> permanen
dan tidak hilang saat reboot.
"""
import os
import stat

PATH = "/etc/gshadow"


def run(ctx=None):
    path = (ctx or {}).get("gshadow_path", PATH)
    try:
        if not os.path.exists(path):
            return {"passed": False, "evidence": {"note": "berkas tidak ada"}}
        mode = stat.S_IMODE(os.stat(path).st_mode)
        passed = (mode & 0o027) == 0
        return {"passed": passed, "evidence": {"mode": oct(mode)}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
