"""Check: net.ipv4.tcp_timestamps == 0 (cegah fingerprinting uptime lewat TCP timestamps)."""

PATH = "/proc/sys/net/ipv4/tcp_timestamps"


def run(ctx=None):
    path = (ctx or {}).get("tcp_timestamps_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        return {"passed": val == "0", "evidence": {"tcp_timestamps": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
