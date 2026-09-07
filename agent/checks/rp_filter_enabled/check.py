"""Check: net.ipv4.conf.all.rp_filter aktif (mencegah IP spoofing).

PASS bila nilai rp_filter >= 1 (mode 1 = strict, 2 = loose, keduanya aktif).
"""

PATH = "/proc/sys/net/ipv4/conf/all/rp_filter"


def run(ctx=None):
    path = (ctx or {}).get("rp_filter_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        passed = val in ("1", "2")
        return {"passed": passed, "evidence": {"rp_filter": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
