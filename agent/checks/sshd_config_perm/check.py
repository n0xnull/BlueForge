"""Check: /etc/ssh/sshd_config tidak writable oleh group/other (mode <= 644).

Default sistem = AMAN, jadi soal ini hanya GAGAL setelah provision.sh menanam
celahnya (verify-plant.py memastikannya). Perbaikan berupa BERKAS -> permanen
dan tidak hilang saat reboot.
"""
import os
import stat

PATH = "/etc/ssh/sshd_config"


def run(ctx=None):
    path = (ctx or {}).get("sshd_config", PATH)
    try:
        if not os.path.exists(path):
            return {"passed": False, "evidence": {"note": "berkas tidak ada"}}
        mode = stat.S_IMODE(os.stat(path).st_mode)
        passed = (mode & 0o022) == 0
        return {"passed": passed, "evidence": {"mode": oct(mode)}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
