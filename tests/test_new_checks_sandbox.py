"""Sandbox test — 15 check baru v0.4 (TDD §25 gaya sama dgn test_score_engine).

Karena tidak ada akses ke VM Ubuntu lomba yang sesungguhnya, test ini
memverifikasi LOGIKA tiap check.py terhadap fixture sintetis (file/dir
sementara) yang meniru kondisi "masih rentan" (harus FAIL) dan "sudah
diperbaiki" (harus PASS) -- lewat parameter `ctx` yang sudah didukung tiap
check.py (override path, bukan path asli /etc/... /proc/...).

Jalankan: cd tests && python3 test_new_checks_sandbox.py
"""
import importlib.util
import os
import stat
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS_DIR = os.path.join(HERE, "..", "agent", "checks")


def load_check(code):
    path = os.path.join(CHECKS_DIR, code, "check.py")
    spec = importlib.util.spec_from_file_location(f"check_{code}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _proc_net_tcp(port_hex, listening=True):
    header = "  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode\n"
    if not listening:
        return header
    row = f"   0: 00000000:{port_hex} 00000000:0000 0A 00000000:00000000 00:00000000 00000000     0        0 12345 1 0000000000000000 100 0 0 10 0\n"
    return header + row


FAILED = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"{status} {name}" + (f" -- {detail}" if detail and not condition else ""))
    if not condition:
        FAILED.append(name)


def with_tmp(fn):
    with tempfile.TemporaryDirectory() as d:
        fn(d)


# ---------------------------------------------------------------------
def test_ftp_disabled():
    mod = load_check("ftp_disabled")
    with tempfile.TemporaryDirectory() as d:
        tcp = os.path.join(d, "tcp")
        tcp6 = os.path.join(d, "tcp6")
        _write(tcp, _proc_net_tcp("0015", listening=True))
        _write(tcp6, _proc_net_tcp("0015", listening=False))
        r = mod.run({"proc_tcp": tcp, "proc_tcp6": tcp6})
        check("ftp_disabled: vulnerable(listening) -> FAIL", r["passed"] is False)

        _write(tcp, _proc_net_tcp("0015", listening=False))
        r = mod.run({"proc_tcp": tcp, "proc_tcp6": tcp6})
        check("ftp_disabled: fixed(not listening) -> PASS", r["passed"] is True)


def test_backdoor_listener_removed():
    mod = load_check("backdoor_listener_removed")
    with tempfile.TemporaryDirectory() as d:
        tcp = os.path.join(d, "tcp")
        tcp6 = os.path.join(d, "tcp6")
        _write(tcp, _proc_net_tcp("115C", listening=True))
        _write(tcp6, _proc_net_tcp("115C", listening=False))
        r = mod.run({"proc_tcp": tcp, "proc_tcp6": tcp6})
        check("backdoor_listener_removed: vulnerable -> FAIL", r["passed"] is False)

        _write(tcp, _proc_net_tcp("115C", listening=False))
        r = mod.run({"proc_tcp": tcp, "proc_tcp6": tcp6})
        check("backdoor_listener_removed: fixed -> PASS", r["passed"] is True)


def test_ssh_x11_forwarding_disabled():
    mod = load_check("ssh_x11_forwarding_disabled")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "sshd_config")
        _write(p, "Port 22\nX11Forwarding yes\n")
        r = mod.run({"sshd_config": p})
        check("ssh_x11: vulnerable(yes) -> FAIL", r["passed"] is False)

        _write(p, "Port 22\nX11Forwarding no\n")
        r = mod.run({"sshd_config": p})
        check("ssh_x11: fixed(no) -> PASS", r["passed"] is True)

        _write(p, "Port 22\n#X11Forwarding yes\n")
        r = mod.run({"sshd_config": p})
        check("ssh_x11: commented out (unset) -> FAIL (butuh eksplisit no)", r["passed"] is False)


def test_ssh_max_auth_tries_limited():
    mod = load_check("ssh_max_auth_tries_limited")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "sshd_config")
        _write(p, "MaxAuthTries 10\n")
        r = mod.run({"sshd_config": p})
        check("ssh_max_auth_tries: vulnerable(10) -> FAIL", r["passed"] is False)

        _write(p, "MaxAuthTries 4\n")
        r = mod.run({"sshd_config": p})
        check("ssh_max_auth_tries: fixed(4) -> PASS", r["passed"] is True)

        _write(p, "MaxAuthTries 3\n")
        r = mod.run({"sshd_config": p})
        check("ssh_max_auth_tries: fixed(3) -> PASS", r["passed"] is True)


def test_default_umask_set():
    mod = load_check("default_umask_set")
    with tempfile.TemporaryDirectory() as d:
        target = os.path.join(d, "login.defs")
        with open(target, "w") as f:
            f.write("UMASK 000\n")
        r = mod.run({"login_defs_path": target})
        check("default_umask_set: vulnerable(000) -> FAIL", r["passed"] is False)

        with open(target, "w") as f:
            f.write("UMASK 027\n")
        r = mod.run({"login_defs_path": target})
        check("default_umask_set: fixed(027) -> PASS", r["passed"] is True)


def test_password_min_days_set():
    mod = load_check("password_min_days_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "login.defs")
        _write(p, "PASS_MIN_DAYS\t0\n")
        r = mod.run({"login_defs": p})
        check("password_min_days: vulnerable(0) -> FAIL", r["passed"] is False)

        _write(p, "PASS_MIN_DAYS\t1\n")
        r = mod.run({"login_defs": p})
        check("password_min_days: fixed(1) -> PASS", r["passed"] is True)


def test_unsafe_path_removed():
    mod = load_check("unsafe_path_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "99-dhc-path.sh")
        _write(p, '# comment\nexport PATH=".:$PATH"\n')
        r = mod.run({"dhc_path_file": p})
        check("unsafe_path: vulnerable(.:$PATH) -> FAIL", r["passed"] is False)

        _write(p, '# export PATH=".:$PATH"  -- dikomentari peserta\n')
        r = mod.run({"dhc_path_file": p})
        check("unsafe_path: baris dikomentari -> PASS", r["passed"] is True)

        # file dihapus total
        r = mod.run({"dhc_path_file": os.path.join(d, "tidak-ada.sh")})
        check("unsafe_path: file dihapus -> PASS", r["passed"] is True)


def test_cron_allow_restricted():
    mod = load_check("cron_allow_restricted")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "cron.allow")
        r = mod.run({"cron_allow_path": p})
        check("cron_allow: berkas tidak ada (default) -> FAIL", r["passed"] is False)
        _write(p, "root\nsvc-backup\n")
        r = mod.run({"cron_allow_path": p})
        check("cron_allow: ada user selain root -> FAIL", r["passed"] is False)
        _write(p, "# komentar\nroot\n")
        r = mod.run({"cron_allow_path": p})
        check("cron_allow: hanya root -> PASS", r["passed"] is True)


def test_cron_writable_script_removed():
    mod = load_check("cron_writable_script_removed")
    with tempfile.TemporaryDirectory() as d:
        script = os.path.join(d, "backup.sh")
        cron = os.path.join(d, "dhc-backup")
        _write(script, "#!/bin/bash\n/bin/true\n")
        os.chmod(script, 0o777)
        _write(cron, "* * * * * root /opt/dhc/backup.sh\n")
        r = mod.run({"script_path": script, "cron_path": cron})
        check("cron_writable_script: vulnerable(0777 + cron ada) -> FAIL", r["passed"] is False)

        os.chmod(script, 0o444)
        r = mod.run({"script_path": script, "cron_path": cron})
        check("cron_writable_script: script dibetulkan(0750) -> PASS", r["passed"] is True)

        os.chmod(script, 0o777)
        r = mod.run({"script_path": script, "cron_path": os.path.join(d, "tidak-ada")})
        check("cron_writable_script: cron dihapus (meski script msh 777) -> PASS", r["passed"] is True)


def test_duplicate_uid_removed():
    mod = load_check("duplicate_uid_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "passwd")
        _write(p, "root:x:0:0:root:/root:/bin/bash\ndhcspy1:x:1500:1500::/nonexistent:/usr/sbin/nologin\ndhcspy2:x:1500:1500::/nonexistent:/usr/sbin/nologin\n")
        r = mod.run({"passwd_path": p})
        check("duplicate_uid: vulnerable(uid kembar 1500) -> FAIL", r["passed"] is False)

        _write(p, "root:x:0:0:root:/root:/bin/bash\ndhcspy2:x:1501:1501::/nonexistent:/usr/sbin/nologin\n")
        r = mod.run({"passwd_path": p})
        check("duplicate_uid: fixed(salah satu dihapus) -> PASS", r["passed"] is True)




# =========================================================================
# v0.5 -- 20 check baru (soal ke-31 s.d. ke-50). Sama gaya sandbox test di
# atas: fixture sintetis lewat ctx override, bukan akses VM sungguhan.
# =========================================================================

def test_password_warn_age_set():
    mod = load_check("password_warn_age_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "login.defs")
        _write(p, "PASS_WARN_AGE\t0\n")
        r = mod.run({"login_defs": p})
        check("password_warn_age: vulnerable(0) -> FAIL", r["passed"] is False)

        _write(p, "PASS_WARN_AGE\t7\n")
        r = mod.run({"login_defs": p})
        check("password_warn_age: fixed(7) -> PASS", r["passed"] is True)


def test_login_retries_limited():
    mod = load_check("login_retries_limited")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "login.defs")
        _write(p, "LOGIN_RETRIES\t9999\n")
        r = mod.run({"login_defs": p})
        check("login_retries: vulnerable(9999) -> FAIL", r["passed"] is False)

        _write(p, "LOGIN_RETRIES\t5\n")
        r = mod.run({"login_defs": p})
        check("login_retries: fixed(5) -> PASS", r["passed"] is True)


def test_inactive_lock_policy_set():
    mod = load_check("inactive_lock_policy_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "useradd")
        _write(p, "INACTIVE=-1\n")
        r = mod.run({"useradd_defaults_path": p})
        check("inactive_lock: vulnerable(-1) -> FAIL", r["passed"] is False)

        _write(p, "INACTIVE=30\n")
        r = mod.run({"useradd_defaults_path": p})
        check("inactive_lock: fixed(30) -> PASS", r["passed"] is True)


def test_cron_dir_perm_hardened():
    mod = load_check("cron_dir_perm_hardened")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "crontab")
        _write(p, "* * * * * root /bin/true\n")
        os.chmod(p, 0o666)
        r = mod.run({"crontab_path": p})
        check("cron_dir_perm: vulnerable(0666) -> FAIL", r["passed"] is False)

        os.chmod(p, 0o644)
        r = mod.run({"crontab_path": p})
        check("cron_dir_perm: fixed(0644) -> PASS", r["passed"] is True)


def test_sentinel_log_perm_hardened():
    mod = load_check("sentinel_log_perm_hardened")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "audit.log")
        _write(p, "log\n")
        os.chmod(p, 0o666)
        r = mod.run({"audit_log_path": p})
        check("sentinel_log_perm: vulnerable(0666) -> FAIL", r["passed"] is False)

        os.chmod(p, 0o640)
        r = mod.run({"audit_log_path": p})
        check("sentinel_log_perm: fixed(0640) -> PASS", r["passed"] is True)


def test_sudoers_secure_path_set():
    mod = load_check("sudoers_secure_path_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "sudoers")
        _write(p, "root ALL=(ALL:ALL) ALL\n# Defaults secure_path=\"/usr/bin\"\n")
        r = mod.run({"sudoers_path": p})
        check("sudoers_secure_path: dikomentari -> FAIL", r["passed"] is False)

        _write(p, "root ALL=(ALL:ALL) ALL\nDefaults        secure_path=\"/usr/bin:/bin\"\n")
        r = mod.run({"sudoers_path": p})
        check("sudoers_secure_path: aktif -> PASS", r["passed"] is True)


def test_sudoers_nopasswd_backdoor_removed():
    mod = load_check("sudoers_nopasswd_backdoor_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "99-dhc-nopasswd")
        _write(p, "svc-deploy ALL=(ALL) NOPASSWD:ALL\n")
        r = mod.run({"sudoers_backdoor_path": p})
        check("sudoers_nopasswd: file ada -> FAIL", r["passed"] is False)

        r = mod.run({"sudoers_backdoor_path": os.path.join(d, "tidak-ada")})
        check("sudoers_nopasswd: file dihapus -> PASS", r["passed"] is True)


def test_ssh_client_alive_set():
    mod = load_check("ssh_client_alive_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "sshd_config")
        _write(p, "#ClientAliveInterval 0\n")
        r = mod.run({"sshd_config": p})
        check("ssh_client_alive: hanya komentar -> FAIL", r["passed"] is False)
        _write(p, "ClientAliveInterval 0\n")
        r = mod.run({"sshd_config": p})
        check("ssh_client_alive: 0 -> FAIL", r["passed"] is False)
        _write(p, "ClientAliveInterval 9999\n")
        r = mod.run({"sshd_config": p})
        check("ssh_client_alive: 9999 -> FAIL", r["passed"] is False)
        _write(p, "ClientAliveInterval 300\n")
        r = mod.run({"sshd_config": p})
        check("ssh_client_alive: 300 -> PASS", r["passed"] is True)
        r = mod.run({"sshd_config": os.path.join(d, "tidak-ada")})
        check("ssh_client_alive: file tidak ada -> FAIL", r["passed"] is False)


def test_rogue_binary_removed():
    mod = load_check("rogue_binary_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "sysmon-agent")
        _write(p, "#!/bin/bash\nexit 0\n")
        r = mod.run({"rogue_binary_path": p})
        check("rogue_binary: ada -> FAIL", r["passed"] is False)

        r = mod.run({"rogue_binary_path": os.path.join(d, "tidak-ada")})
        check("rogue_binary: dihapus -> PASS", r["passed"] is True)


def test_rc_local_persistence_removed():
    mod = load_check("rc_local_persistence_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "dhc-persist.service")
        _write(p, "[Service]\nExecStart=/usr/bin/touch /tmp/x\n")
        r = mod.run({"unit_path": p})
        check("rc_local_persistence: unit ada -> FAIL", r["passed"] is False)

        r = mod.run({"unit_path": os.path.join(d, "tidak-ada")})
        check("rc_local_persistence: unit dihapus -> PASS", r["passed"] is True)


def test_hidden_suid_backdoor_removed():
    mod = load_check("hidden_suid_backdoor_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, ".svc-helper")
        _write(p, "fake bash\n")
        os.chmod(p, 0o4755)
        r = mod.run({"hidden_suid_path": p})
        check("hidden_suid: ada + SUID -> FAIL", r["passed"] is False)

        os.chmod(p, 0o755)
        r = mod.run({"hidden_suid_path": p})
        check("hidden_suid: SUID dicabut -> PASS", r["passed"] is True)

        r = mod.run({"hidden_suid_path": os.path.join(d, "tidak-ada")})
        check("hidden_suid: file dihapus total -> PASS", r["passed"] is True)


def test_disguised_listener_removed():
    mod = load_check("disguised_listener_removed")
    with tempfile.TemporaryDirectory() as d:
        tcp = os.path.join(d, "tcp")
        tcp6 = os.path.join(d, "tcp6")
        _write(tcp, _proc_net_tcp("270F", listening=True))
        _write(tcp6, _proc_net_tcp("270F", listening=False))
        r = mod.run({"proc_tcp": tcp, "proc_tcp6": tcp6})
        check("disguised_listener: vulnerable(listening) -> FAIL", r["passed"] is False)

        _write(tcp, _proc_net_tcp("270F", listening=False))
        r = mod.run({"proc_tcp": tcp, "proc_tcp6": tcp6})
        check("disguised_listener: fixed(not listening) -> PASS", r["passed"] is True)


def test_unauthorized_group_membership_removed():
    mod = load_check("unauthorized_group_membership_removed")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "group")
        _write(p, "disk:x:6:auditor\n")
        r = mod.run({"group_path": p})
        check("unauthorized_group: auditor masih di grup disk -> FAIL", r["passed"] is False)

        _write(p, "disk:x:6:\n")
        r = mod.run({"group_path": p})
        check("unauthorized_group: sudah dicabut -> PASS", r["passed"] is True)

def test_perm_checks_v06():
    import stat as _st
    for code, key, bad, good, missing_ok in (
        ("group_file_perm", "group_path", 0o666, 0o644, False),
        ("gshadow_perm", "gshadow_path", 0o644, 0o640, False),
        ("sshd_config_perm", "sshd_config", 0o666, 0o644, False),
        ("shadow_backup_perm", "shadow_backup_path", 0o644, 0o640, True),
    ):
        mod = load_check(code)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "f")
            _write(p, "x\n")
            os.chmod(p, bad)
            check(f"{code}: rentan({oct(bad)}) -> FAIL", mod.run({key: p})["passed"] is False)
            os.chmod(p, good)
            check(f"{code}: aman({oct(good)}) -> PASS", mod.run({key: p})["passed"] is True)
            check(f"{code}: berkas tidak ada -> {'PASS' if missing_ok else 'FAIL'}",
                  mod.run({key: os.path.join(d, 'tidak-ada')})["passed"] is missing_ok)


def test_ssh_v06():
    for code, key in (("ssh_tcp_forwarding_disabled", "AllowTcpForwarding"),
                      ("ssh_agent_forwarding_disabled", "AllowAgentForwarding")):
        mod = load_check(code)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "sshd_config")
            for content, exp, label in (("#%s yes\n" % key, False, "komentar/default"),
                                        ("%s yes\n" % key, False, "yes"),
                                        ("%s no\n" % key, True, "no")):
                _write(p, content)
                check(f"{code}: {label} -> {'PASS' if exp else 'FAIL'}", mod.run({"sshd_config": p})["passed"] is exp)
    mod = load_check("ssh_login_grace_time_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "sshd_config")
        for content, exp in (("#LoginGraceTime 2m\n", False), ("LoginGraceTime 600\n", False), ("LoginGraceTime 0\n", False),
                             ("LoginGraceTime 2m\n", False), ("LoginGraceTime 30\n", True), ("LoginGraceTime 1m\n", True)):
            _write(p, content)
            check(f"ssh_login_grace_time_set: {content.strip()} -> {'PASS' if exp else 'FAIL'}", mod.run({"sshd_config": p})["passed"] is exp)


def test_policy_v06():
    mod = load_check("login_banner_set")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "issue.net")
        check("login_banner: tidak ada -> FAIL", mod.run({"issue_net_path": p})["passed"] is False)
        _write(p, "Ubuntu\n")
        check("login_banner: default -> FAIL", mod.run({"issue_net_path": p})["passed"] is False)
        _write(p, "Authorized access only\n")
        check("login_banner: peringatan -> PASS", mod.run({"issue_net_path": p})["passed"] is True)

    mod = load_check("shell_timeout_set")
    with tempfile.TemporaryDirectory() as d:
        prof = os.path.join(d, "profile"); pd = os.path.join(d, "profile.d"); os.makedirs(pd)
        ctx = {"profile_files": [prof], "profile_glob": os.path.join(pd, "*.sh")}
        _write(prof, "# TMOUT=600\n")
        check("shell_timeout: hanya komentar -> FAIL", mod.run(ctx)["passed"] is False)
        _write(os.path.join(pd, "a.sh"), "TMOUT=99999; export TMOUT\n")
        check("shell_timeout: terlalu besar -> FAIL", mod.run(ctx)["passed"] is False)
        _write(os.path.join(pd, "a.sh"), "TMOUT=600; readonly TMOUT; export TMOUT\n")
        check("shell_timeout: 600 -> PASS", mod.run(ctx)["passed"] is True)

    mod = load_check("dccp_module_disabled")
    with tempfile.TemporaryDirectory() as d:
        check("dccp: tidak ada konfigurasi -> FAIL", mod.run({"modprobe_dir": d})["passed"] is False)
        _write(os.path.join(d, "x.conf"), "# install dccp /bin/false\n")
        check("dccp: dikomentari -> FAIL", mod.run({"modprobe_dir": d})["passed"] is False)
        _write(os.path.join(d, "dccp.conf"), "install dccp /bin/false\n")
        check("dccp: install /bin/false -> PASS", mod.run({"modprobe_dir": d})["passed"] is True)
        _write(os.path.join(d, "dccp.conf"), "blacklist dccp\n")
        check("dccp: blacklist -> PASS", mod.run({"modprobe_dir": d})["passed"] is True)

    mod = load_check("password_hash_strong")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "login.defs")
        for content, exp in (("ENCRYPT_METHOD MD5\n", False), ("#ENCRYPT_METHOD SHA512\n", False), ("", False),
                             ("ENCRYPT_METHOD SHA512\n", True), ("ENCRYPT_METHOD YESCRYPT\n", True)):
            _write(p, content)
            check(f"password_hash: {content.strip() or 'kosong'} -> {'PASS' if exp else 'FAIL'}", mod.run({"login_defs": p})["passed"] is exp)


if __name__ == "__main__":
    test_ftp_disabled()
    test_backdoor_listener_removed()
    test_ssh_x11_forwarding_disabled()
    test_ssh_max_auth_tries_limited()
    test_default_umask_set()
    test_password_min_days_set()
    test_unsafe_path_removed()
    test_perm_checks_v06()
    test_ssh_v06()
    test_policy_v06()
    test_cron_allow_restricted()
    test_cron_writable_script_removed()
    test_duplicate_uid_removed()

    test_password_warn_age_set()
    test_login_retries_limited()
    test_inactive_lock_policy_set()
    test_cron_dir_perm_hardened()
    test_sentinel_log_perm_hardened()
    test_sudoers_secure_path_set()
    test_sudoers_nopasswd_backdoor_removed()
    test_ssh_client_alive_set()
    test_rogue_binary_removed()
    test_rc_local_persistence_removed()
    test_hidden_suid_backdoor_removed()
    test_disguised_listener_removed()
    test_unauthorized_group_membership_removed()

    print()
    if FAILED:
        print(f"FAILED: {len(FAILED)} -> {FAILED}")
        sys.exit(1)
    else:
        print("ALL SANDBOX CHECKS PASSED")
