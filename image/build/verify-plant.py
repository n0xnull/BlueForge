#!/usr/bin/env python3
"""BlueForge -- verifikasi hasil provision.sh (jalankan SEBELUM export OVA).

Menjalankan SEMUA check agen di VM master dan memastikan tiap soal biasa
berstatus GAGAL (= celah benar-benar tertanam). Soal yang sudah PASS di sini
akan tampil "tercentang sendiri" di VM peserta -- itu tanda celahnya gagal
ditanam atau tertimpa (mis. bug urutan ip_forward vs accept_redirects).

Pakai (sebagai root, di VM master, SETELAH provision.sh selesai):
    sudo python3 image/build/verify-plant.py
    sudo python3 image/build/verify-plant.py --checks-dir /opt/blueforge-agent/checks

Exit code 0 = semua rentan (aman export), 1 = ada soal yang sudah PASS.
Soal bertipe penalti / must_stay_passing (layanan wajib hidup) diabaikan --
memang seharusnya PASS.
"""
import argparse
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "agent", "checks"))


def read_flag(text, key):
    m = re.search(r"^%s:\s*(\S+)" % re.escape(key), text, re.M)
    return bool(m) and m.group(1).strip().lower() in ("true", "yes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checks-dir", default=DEFAULT_DIR)
    args = ap.parse_args()

    if os.geteuid() != 0:
        print("PERINGATAN: jalankan sebagai root (sudo) -- tanpa root hasil check tidak valid.")

    already_pass, errors, total = [], [], 0
    for name in sorted(os.listdir(args.checks_dir)):
        d = os.path.join(args.checks_dir, name)
        mf, cp = os.path.join(d, "manifest.yaml"), os.path.join(d, "check.py")
        if not (os.path.isfile(mf) and os.path.isfile(cp)):
            continue
        text = open(mf, encoding="utf-8").read()
        if read_flag(text, "must_stay_passing") or read_flag(text, "is_penalty"):
            continue
        code_m = re.search(r"^code:\s*(\S+)", text, re.M)
        code = code_m.group(1).strip("\"'") if code_m else name
        try:
            spec = importlib.util.spec_from_file_location("chk_" + name, cp)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            res = mod.run({})
        except Exception as e:  # noqa
            errors.append((code, str(e)))
            continue
        total += 1
        if res.get("passed"):
            already_pass.append((code, res.get("evidence")))

    # --- sinkron agent: agent membaca check dari /opt/blueforge-agent/checks ---
    sync_problems = []
    opt = "/opt/blueforge-agent/checks"
    repo_codes = {n for n in os.listdir(args.checks_dir)
                  if os.path.isfile(os.path.join(args.checks_dir, n, "manifest.yaml"))}
    if os.path.abspath(args.checks_dir) != os.path.abspath(opt) and os.path.isdir("/opt/blueforge-agent"):
        if not os.path.isdir(opt):
            sync_problems.append("FOLDER %s TIDAK ADA -> agent tidak punya check sama sekali (judul=kode, hint kosong, tidak ada centang). "
                                 "Perbaiki: sudo cp -r <repo>/agent/checks %s && sudo systemctl restart blueforge-agent" % (opt, opt))
        else:
            opt_codes = {n for n in os.listdir(opt) if os.path.isfile(os.path.join(opt, n, "manifest.yaml"))}
            if opt_codes != repo_codes:
                sync_problems.append("ISI %s BEDA dari repo. Kurang: %s | Lebih: %s. Salin ulang lalu restart blueforge-agent." % (
                    opt, sorted(repo_codes - opt_codes), sorted(opt_codes - repo_codes)))
    try:
        import subprocess
        ps = subprocess.run(["ps", "-eo", "user,cmd"], capture_output=True, text=True, timeout=10).stdout
        agent_lines = [l for l in ps.splitlines() if "blueforge-agent/main.py" in l or l.rstrip().endswith("agent/main.py")]
        if agent_lines and not any(l.split()[0] == "root" for l in agent_lines):
            sync_problems.append("Agent TIDAK berjalan sebagai root (%s) -> banyak check tidak bisa membaca berkas sistem." % agent_lines[0].split()[0])
    except Exception:
        pass

    print("   Dicek: %d soal biasa. Sudah PASS (SEHARUSNYA GAGAL): %d" % (total, len(already_pass)))
    for sp in sync_problems:
        print("   [SINKRON AGENT] " + sp)
    for code, ev in already_pass:
        print("   [SUDAH PASS] %-38s %s" % (code, ev))
    for code, e in errors:
        print("   [ERROR]      %-38s %s" % (code, e))
    if not already_pass and not errors and not sync_problems:
        print("   OK -- semua celah tertanam (semua soal berstatus gagal). Aman export.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
