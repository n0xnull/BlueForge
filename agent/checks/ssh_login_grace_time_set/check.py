"""Check: SSH LoginGraceTime 1..60 detik.

Default OpenSSH = 120 detik -> GAGAL dengan sendirinya. Nilai 0 = tanpa batas = GAGAL.
"""
import os
import re

SSHD_CONFIG = "/etc/ssh/sshd_config"


def _seconds(val, unit):
    n = int(val)
    unit = (unit or "s").lower()
    return n * {"s": 1, "m": 60, "h": 3600}.get(unit, 1)


def run(ctx=None):
    path = (ctx or {}).get("sshd_config", SSHD_CONFIG)
    if not os.path.isfile(path):
        return {"passed": False, "evidence": {"reason": "sshd_config tidak ditemukan"}}
    secs = None
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                m = re.match(r"(?i)^LoginGraceTime\s+(\d+)([smh]?)", s)
                if m:
                    secs = _seconds(m.group(1), m.group(2))
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
    return {"passed": secs is not None and 1 <= secs <= 60, "evidence": {"login_grace_time_sec": secs}}
