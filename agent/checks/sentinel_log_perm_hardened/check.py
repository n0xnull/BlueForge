"""Check: /opt/dhc/audit.log tidak world-writable."""
import os


def run(ctx=None):
    path = (ctx or {}).get("audit_log_path", "/opt/dhc/audit.log")
    try:
        st = os.stat(path)
        mode = st.st_mode & 0o777
        passed = (mode & 0o002) == 0
        return {"passed": passed, "evidence": {"mode": oct(mode)}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
