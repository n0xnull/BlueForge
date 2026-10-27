"""Check: ENCRYPT_METHOD di /etc/login.defs = SHA512 atau YESCRYPT."""
import re

LOGIN_DEFS = "/etc/login.defs"


def run(ctx=None):
    path = (ctx or {}).get("login_defs", LOGIN_DEFS)
    try:
        val = None
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                m = re.match(r"(?i)^ENCRYPT_METHOD\s+(\S+)", s)
                if m:
                    val = m.group(1).upper()
        return {"passed": val in ("SHA512", "YESCRYPT"), "evidence": {"encrypt_method": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
