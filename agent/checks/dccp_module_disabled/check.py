"""Check: modul kernel DCCP dicegah dimuat lewat /etc/modprobe.d/*.conf.

Default Ubuntu = tidak ada konfigurasi -> GAGAL dengan sendirinya.
"""
import glob
import os
import re

PATTERN = re.compile(r"^\s*(install\s+dccp\s+/bin/(true|false)|blacklist\s+dccp)\s*$")


def run(ctx=None):
    d = (ctx or {}).get("modprobe_dir", "/etc/modprobe.d")
    try:
        for p in sorted(glob.glob(os.path.join(d, "*.conf"))):
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if line.strip().startswith("#"):
                        continue
                    if PATTERN.match(line):
                        return {"passed": True, "evidence": {"file": os.path.basename(p)}}
        return {"passed": False, "evidence": {"dccp": "tidak dinonaktifkan"}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
