"""Check: listener backdoor berkedok 'dhc-metrics-agent' (port 9999) sudah mati.

PASS bila tidak ada socket LISTEN di port 9999 (TCP). Pola identik dengan
backdoor_listener_removed/ftp_disabled -- baca /proc/net/tcp[6] tanpa
dependensi eksternal. Port 9999 = 0x270F dalam hex.
"""

LISTEN = "0A"
PORT_9999_HEX = "270F"


def _has_listen_on(path, port_hex):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            next(f, None)
            for line in f:
                parts = line.split()
                if len(parts) < 4:
                    continue
                local = parts[1]
                st = parts[3]
                if st == LISTEN and local.upper().endswith(":" + port_hex):
                    return True
    except FileNotFoundError:
        return False
    except Exception:
        return False
    return False


def run(ctx=None):
    ctx = ctx or {}
    tcp_path = ctx.get("proc_tcp", "/proc/net/tcp")
    tcp6_path = ctx.get("proc_tcp6", "/proc/net/tcp6")
    listening = _has_listen_on(tcp_path, PORT_9999_HEX) or _has_listen_on(tcp6_path, PORT_9999_HEX)
    return {
        "passed": not listening,
        "evidence": {"port_9999_listening": listening},
    }
