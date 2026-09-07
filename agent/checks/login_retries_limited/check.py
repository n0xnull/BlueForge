"""Check: LOGIN_RETRIES <= 5 di /etc/login.defs (batasi brute force login konsol)."""
import re


def run(ctx=None):
    path = (ctx or {}).get("login_defs", "/etc/login.defs")
    try:
        val = None
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                m = re.match(r"LOGIN_RETRIES\s+(\d+)", s)
                if m:
                    val = int(m.group(1))
        passed = val is not None and val <= 5
        return {"passed": passed, "evidence": {"login_retries": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
