"""Check: kernel.dmesg_restrict == 1 (dmesg tidak bisa dibaca user biasa)."""

PATH = "/proc/sys/kernel/dmesg_restrict"


def run(ctx=None):
    path = (ctx or {}).get("dmesg_restrict_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        return {"passed": val == "1", "evidence": {"dmesg_restrict": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
