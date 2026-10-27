"""Check: net.ipv4.conf.all.log_martians == 1.

Default kernel/Ubuntu = 0 (GAGAL), jadi soal ini TIDAK mungkin "terjawab
sendiri". Parameter ini juga tidak terpengaruh ip_forward (sudah diuji).
"""

PATH = "/proc/sys/net/ipv4/conf/all/log_martians"


def run(ctx=None):
    path = (ctx or {}).get("log_martians_path", PATH)
    try:
        with open(path, "r") as f:
            val = f.read().strip()
        return {"passed": val == "1", "evidence": {"log_martians": val}}
    except Exception as e:
        return {"passed": False, "evidence": {"error": str(e)}}
