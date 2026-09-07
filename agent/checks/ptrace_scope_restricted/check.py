"""Check: kernel.yama.ptrace_scope >= 1 (batasi ptrace lintas-proses, modul Yama LSM)."""

PATH = "/proc/sys/kernel/yama/ptrace_scope"


def run(ctx=None):
    path = (ctx or {}).get("ptrace_scope_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        passed = val in ("1", "2", "3")
        return {"passed": passed, "evidence": {"ptrace_scope": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
