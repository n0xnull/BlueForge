"""Check: PASS_WARN_AGE >= 7 di /etc/login.defs (peringatan dini sebelum password expired)."""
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
                m = re.match(r"PASS_WARN_AGE\s+(\d+)", s)
                if m:
                    val = int(m.group(1))
        passed = val is not None and val >= 7
        return {"passed": passed, "evidence": {"pass_warn_age": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
