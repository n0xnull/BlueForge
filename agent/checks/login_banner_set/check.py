"""Check: /etc/issue.net memuat peringatan akses resmi (login banner).

Default Ubuntu = hanya nama distro -> GAGAL dengan sendirinya.
"""
import os
import re

PATH = "/etc/issue.net"
PATTERN = re.compile(r"(?i)(authori[sz]ed|unauthori[sz]ed|restricted|dilarang|berwenang|resmi)")


def run(ctx=None):
    path = (ctx or {}).get("issue_net_path", PATH)
    try:
        if not os.path.isfile(path):
            return {"passed": False, "evidence": {"banner": "tidak ada"}}
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        return {"passed": bool(PATTERN.search(text)), "evidence": {"banner_chars": len(text.strip())}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
