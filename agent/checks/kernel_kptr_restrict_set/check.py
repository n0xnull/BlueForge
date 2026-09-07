"""Check: kernel.kptr_restrict >= 1 (sembunyikan alamat pointer kernel dari user biasa)."""

PATH = "/proc/sys/kernel/kptr_restrict"


def run(ctx=None):
    path = (ctx or {}).get("kptr_restrict_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        passed = val in ("1", "2")
        return {"passed": passed, "evidence": {"kptr_restrict": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
