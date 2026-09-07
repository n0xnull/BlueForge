"""Check: /etc/crontab tidak group/other-writable (mode <= 644)."""
import os


def run(ctx=None):
    path = (ctx or {}).get("crontab_path", "/etc/crontab")
    try:
        st = os.stat(path)
        mode = st.st_mode & 0o777
        passed = (mode & 0o022) == 0
        return {"passed": passed, "evidence": {"mode": oct(mode)}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
