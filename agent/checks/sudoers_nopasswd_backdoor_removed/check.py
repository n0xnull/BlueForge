"""Check: /etc/sudoers.d/99-dhc-nopasswd (backdoor NOPASSWD) tidak ada."""
import os


def run(ctx=None):
    path = (ctx or {}).get("sudoers_backdoor_path", "/etc/sudoers.d/99-dhc-nopasswd")
    exists = os.path.exists(path)
    return {"passed": not exists, "evidence": {"backdoor_file_exists": exists}}
