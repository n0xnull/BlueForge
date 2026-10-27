"""Test: baseline START selamat dari reboot / restart agent.

Skenario nyata (bug yang ditemukan di VM): peserta START -> kerjakan 3 soal ->
VM reboot. Dulu agent memuat ulang tanpa baseline, lalu mengambil snapshot
'start' BARU dari kondisi pasca-reboot, sehingga soal yang sudah dikerjakan
(dan persisten) dianggap 'lulus sebelum START' -> poin 0 + 'Anomali start' palsu.
"""
import os
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = os.path.join(HERE, "..", "agent")
sys.path.insert(0, AGENT)

try:  # UI butuh flask; tak relevan utk test ini
    import flask  # noqa: F401
except Exception:
    sys.modules["ui"] = types.SimpleNamespace(create_ui=lambda rt: None)

import main as agent_main  # noqa: E402
from engine import AgentState, compute_score  # noqa: E402

FAILED = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILED.append(name)


class _Log:
    def __getattr__(self, n):
        return lambda *a, **k: None


def make_rt():
    cfg = {"portal_url": "https://example.invalid", "image_version": "t"}
    return agent_main.Runtime(cfg, _Log())


with tempfile.TemporaryDirectory() as d:
    agent_main.SESSION_FILE = os.path.join(d, "session_state.json")

    rt = make_rt()
    rt.participant_id, rt.competition_id, rt.name, rt.school = "p1", "c1", "A", "S"
    rt.api.set_credentials("p1", "sekret")
    rt.registered = True
    rt.start_state = {"log_martians_enabled": False, "cron_allow_restricted": False, "ssh_client_alive_set": False}
    rt._save_session()

    rt2 = make_rt()  # simulasi reboot
    check("sesi dipulihkan", rt2.registered and rt2.participant_id == "p1")
    check("baseline START dipulihkan", rt2.start_state == rt.start_state)
    rt2.state_mgr.apply_server_status("running")
    check("TIDAK ambil snapshot start kedua setelah reboot", rt2.state_mgr.should_capture_start() is False)

    checks = [{"code": c, "points": 10, "is_penalty": False, "must_stay_passing": False} for c in rt.start_state]
    after_reboot = {"log_martians_enabled": False, "cron_allow_restricted": True, "ssh_client_alive_set": True}
    res = compute_score(checks, rt2.start_state, after_reboot)
    check("fix persisten (cron.allow, ssh) TETAP dapat poin setelah reboot", res["total"] == 20)
    check("tidak ada yang eligible=False palsu", all(b["eligible"] for b in res["breakdown"]))

    # registrasi sesi baru harus mereset baseline
    rt2.start_state = {"x": True}
    rt2._clear_session()
    check("clear_session mereset baseline", rt2.start_state == {} )
    rt2.state_mgr.apply_server_status("running")
    check("clear_session mengizinkan capture start lagi", rt2.state_mgr.should_capture_start() is True)

    # berkas lama tanpa start_state tetap termuat (kompatibel)
    import json
    with open(agent_main.SESSION_FILE, "w") as f:
        json.dump({"participant_id": "p9", "agent_secret": "s", "competition_id": "c"}, f)
    rt3 = make_rt()
    rt3.state_mgr.apply_server_status("running")
    check("berkas lama tanpa baseline: tetap capture start", rt3.state_mgr.should_capture_start() is True)

print()
if FAILED:
    print("FAILED:", FAILED)
    sys.exit(1)
print("ALL RESUME-BASELINE CHECKS PASSED")
