"""Check: /root/.ssh/authorized_keys tidak memuat kunci backdoor tertanam.

PASS bila berkas tidak ada, ATAU tidak mengandung penanda kunci yang
ditanam ("dhc-planted-key" pada komentar baris kunci).
"""

MARKER = "dhc-planted-key"


def run(ctx=None):
    path = (ctx or {}).get("authorized_keys_path", "/root/.ssh/authorized_keys")
    try:
        if not __import__("os").path.exists(path):
            return {"passed": True, "evidence": {"authorized_keys": "tidak ada"}}
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        found = MARKER in content
        return {"passed": not found, "evidence": {"planted_key_found": found}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
