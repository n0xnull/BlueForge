"""Check: INACTIVE >= 1 di /etc/default/useradd (kunci akun pasca-password expired)."""
import re


def run(ctx=None):
    path = (ctx or {}).get("useradd_defaults_path", "/etc/default/useradd")
    try:
        val = None
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                m = re.match(r"INACTIVE=(-?\d+)", s)
                if m:
                    val = int(m.group(1))
        passed = val is not None and val >= 1
        return {"passed": passed, "evidence": {"inactive": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
