"""Check: SUID backdoor tersembunyi di /usr/lib/.cache/.svc-helper sudah hilang/dicabut SUID-nya."""
import os
import stat


def run(ctx=None):
    path = (ctx or {}).get("hidden_suid_path", "/usr/lib/.cache/.svc-helper")
    try:
        if not os.path.exists(path):
            return {"passed": True, "evidence": {"hidden_suid": "tidak ada"}}
        st = os.stat(path)
        is_suid = bool(st.st_mode & stat.S_ISUID)
        return {"passed": not is_suid, "evidence": {"exists": True, "suid_bit": is_suid}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
