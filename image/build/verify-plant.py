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

    print("   Dicek: %d soal biasa. Sudah PASS (SEHARUSNYA GAGAL): %d" % (total, len(already_pass)))
    for code, ev in already_pass:
        print("   [SUDAH PASS] %-38s %s" % (code, ev))
    for code, e in errors:
        print("   [ERROR]      %-38s %s" % (code, e))
    if not already_pass and not errors:
        print("   OK -- semua celah tertanam (semua soal berstatus gagal). Aman export.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
