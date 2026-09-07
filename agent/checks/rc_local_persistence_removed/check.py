"""Check: unit systemd persistensi (dhc-persist.service) sudah tidak ada."""
import os


def run(ctx=None):
    path = (ctx or {}).get("unit_path", "/etc/systemd/system/dhc-persist.service")
    exists = os.path.exists(path)
    return {"passed": not exists, "evidence": {"persist_unit_exists": exists}}
