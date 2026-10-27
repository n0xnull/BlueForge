"""Check: SSH ClientAliveInterval diatur (1..600 detik).

PASS bila baris efektif ClientAliveInterval di /etc/ssh/sshd_config bernilai
antara 1 dan 600. Tidak diset / 0 = GAGAL (default OpenSSH = 0), jadi soal ini
tidak mungkin "terjawab sendiri".
"""
import os
import re

SSHD_CONFIG = "/etc/ssh/sshd_config"


def run(ctx=None):
    path = (ctx or {}).get("sshd_config", SSHD_CONFIG)
    if not os.path.isfile(path):
        return {"passed": False, "evidence": {"reason": "sshd_config tidak ditemukan"}}
    val = None
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                m = re.match(r"(?i)^ClientAliveInterval\s+(\d+)", s)
                if m:
                    val = int(m.group(1))
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
    passed = val is not None and 1 <= val <= 600
    return {"passed": passed, "evidence": {"client_alive_interval": val}}
