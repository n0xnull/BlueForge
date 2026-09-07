"""Check: berkas eksekusi tak dikenal /usr/local/bin/sysmon-agent tidak ada."""
import os


def run(ctx=None):
    path = (ctx or {}).get("rogue_binary_path", "/usr/local/bin/sysmon-agent")
    exists = os.path.exists(path)
    return {"passed": not exists, "evidence": {"rogue_binary_exists": exists}}
