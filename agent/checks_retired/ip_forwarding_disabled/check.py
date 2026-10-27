"""Check: net.ipv4.ip_forward == 0 (sistem bukan router, tidak boleh forward paket)."""

PATH = "/proc/sys/net/ipv4/ip_forward"


def run(ctx=None):
    path = (ctx or {}).get("ip_forward_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        return {"passed": val == "0", "evidence": {"ip_forward": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
