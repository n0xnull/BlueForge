"""Check: user 'auditor' tidak lagi anggota grup 'disk' (privesc lewat akses block device mentah)."""


def run(ctx=None):
    rogue = (ctx or {}).get("rogue_user", "auditor")
    path = (ctx or {}).get("group_path", "/etc/group")
    try:
        members = []
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                p = line.strip().split(":")
                if len(p) >= 4 and p[0] == "disk":
                    members = [m for m in p[3].split(",") if m]
        return {"passed": rogue not in members, "evidence": {"disk_group_members": members}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
