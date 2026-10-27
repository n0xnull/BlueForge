"""Check: TMOUT global aktif (1..900 detik) di profil shell sistem.

Default Ubuntu = tidak diset -> GAGAL dengan sendirinya.
"""
import glob
import os
import re

DEFAULT_FILES = ["/etc/profile", "/etc/bash.bashrc"]
DEFAULT_GLOB = "/etc/profile.d/*.sh"


def run(ctx=None):
    ctx = ctx or {}
    files = list(ctx.get("profile_files", DEFAULT_FILES)) + sorted(glob.glob(ctx.get("profile_glob", DEFAULT_GLOB)))
    val = None
    try:
        for p in files:
            if not os.path.isfile(p):
                continue
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    s = line.strip()
                    if not s or s.startswith("#"):
                        continue
                    m = re.search(r"(?:^|[;\s])(?:readonly\s+|export\s+)?TMOUT=(\d+)", s)
                    if m:
                        val = int(m.group(1))
        return {"passed": val is not None and 1 <= val <= 900, "evidence": {"tmout": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
