"""Check: baris 'Defaults secure_path=' aktif (tidak dikomentari) di /etc/sudoers."""
import re


def run(ctx=None):
    path = (ctx or {}).get("sudoers_path", "/etc/sudoers")
    try:
        found = False
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if re.match(r"(?i)^Defaults\s+secure_path\s*=", s):
                    found = True
                    break
        return {"passed": found, "evidence": {"secure_path_active": found}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
