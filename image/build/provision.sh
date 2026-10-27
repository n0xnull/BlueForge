#!/usr/bin/env bash
# =====================================================================
# BlueForge — Provision canonical "dirty state" (v0.5 / 50 celah)
#
# Dua fase, SELALU dijalankan berurutan tiap kali skrip ini dipanggil:
#   FASE 1 (RESET)  — kembalikan VM ke kondisi bersih/deterministik, buang
#                     sisa state dari provisioning/percobaan sebelumnya
#                     (user rogue lama, unit systemd, rule ufw kustom, dst).
#   FASE 2 (PLANT)  — tanam ulang SEMUA 50 celah dari kondisi bersih itu.
#
# Kenapa ada FASE 1: skrip ini sering dijalankan berkali-kali di VM yang
# sama saat testing (bukan cuma sekali sebelum lomba) — kalau langsung
# "plant" tanpa reset dulu, celah bisa tertimpa state sisa run/fix
# sebelumnya (mis. unit systemd ter-mask, rule ufw custom, ip_forward
# ter-persist di sysctl.conf) sehingga hasilnya tidak deterministik.
# Tingkat kesulitan (dipilih di web) menentukan SUBSET mana yang dinilai —
# jadi di sini kita tetap menanam semuanya. Preset "hard" & "fitcom" (v0.5)
# memakai seluruh 50 celah (fitcom = lomba FITCOM sungguhan, durasi ~4 jam;
# hard = simulasi latihan penuh tanpa hint, durasi ~3 jam). Preset "medium"
# (v0.5) memakai 30 celah pertama (persis subset lama yang dulu dipakai
# preset "fitcom" di v0.4).
#
# v0.4: +15 celah baru (#16-#30) dibanding v0.3 (15 celah).
# v0.5: +20 celah baru (soal ke-31 s.d. ke-50), HANYA dipakai preset "hard"
# & "fitcom" (bukan "medium") -- lihat blok PLANT paling bawah, ditandai
# jelas "20 celah tambahan v0.5". Lihat db/seed/difficulties.sql &
# Guide_How_to_Run.txt (Kunci Jawaban) untuk daftar & command perbaikan
# lengkap.
#
# Jalankan di VM base sbg root.  PERINGATAN: hanya untuk VM lomba terisolasi.
# =====================================================================
set -uo pipefail
if [[ $EUID -ne 0 ]]; then echo "Jalankan sebagai root (sudo)."; exit 1; fi
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "== FASE 1/2 — RESET: membersihkan sisa provisioning sebelumnya =="

# blueforge-agent: hapus sesi lokal (session_state.json) kalau ada -- file
# ini dibuat OTOMATIS oleh agen begitu ada yang berhasil registrasi lewat
# kiosk (lihat agent/main.py). Kalau tertinggal di VM MASTER saat sedang
# uji-coba/smoke-test agen, lalu VM ini di-export & di-clone ke SEMUA
# komputer peserta, maka SETIAP klon akan boot dengan sesi peserta test itu
# ter-restore otomatis -- semua peserta akan tampak sebagai satu identitas
# yang sama. WAJIB bersih sebelum export; provision.sh SELALU dijalankan
# ulang tepat sebelum export (lihat checklist pra-lomba), jadi baris ini
# jadi jaring pengaman otomatis.
rm -f /opt/blueforge-agent/session_state.json /opt/blueforge-agent/session_state.json.tmp 2>/dev/null || true

# Rogue users: hapus dulu (kalau ada) supaya recreate di FASE 2 benar-benar
# fresh (home dir, password, keanggotaan grup tidak membawa sisa state lama).
for u in hacker guest2 backdoor svc-backup dhcspy1 dhcspy2 svc-deploy auditor; do
  deluser --remove-home "$u" >/dev/null 2>&1 || true
done
userdel -f rootkit >/dev/null 2>&1 || true

# UFW: buang rule kustom (bukan cuma disable) supaya rule bersih sebelum
# dipakai lagi di lomba berikutnya.
ufw --force reset >/dev/null 2>&1 || true

# dhc-telnetd / dhc-ftpd / dhc-listener: lepas mask/disable dari percobaan
# fix sebelumnya, biar FASE 2 bisa enable--now dengan bersih (systemctl
# enable gagal diam-diam kalau unit sedang di-mask).
for svc in dhc-telnetd dhc-ftpd dhc-listener dhc-metrics-agent dhc-persist; do
  systemctl unmask "$svc" >/dev/null 2>&1 || true
  systemctl disable --now "$svc" >/dev/null 2>&1 || true
done
rm -f /etc/systemd/system/dhc-metrics-agent.service /etc/systemd/system/dhc-persist.service
# sisa-sisa upaya lama pakai telnetd/inetd/vsftpd asli (kalau pernah dipasang manual)
systemctl disable --now inetd >/dev/null 2>&1 || true
systemctl disable --now telnetd >/dev/null 2>&1 || true
systemctl disable --now vsftpd >/dev/null 2>&1 || true

# ip_forward: hapus override persisten yang mungkin ditambahkan peserta saat
# fix (mis. "echo net.ipv4.ip_forward=0 >> /etc/sysctl.conf") — kalau
# dibiarkan, nilai ini akan menang lagi setiap kali VM reboot walau FASE 2
# sudah men-set ulang runtime value-nya.
sed -i '/^net\.ipv4\.ip_forward/d' /etc/sysctl.conf 2>/dev/null || true
grep -rl '^net\.ipv4\.ip_forward' /etc/sysctl.d/ 2>/dev/null | xargs -r sed -i '/^net\.ipv4\.ip_forward/d' || true
rm -f /etc/sysctl.d/99-blueforge-ipforward.conf /etc/sysctl.d/98-blueforge-ipforward.conf

# v0.4 — 5 parameter sysctl baru (soal #21-#25): sama alasannya dengan
# ip_forward di atas — buang override persisten sisa fix peserta sebelum
# ditanam ulang lewat drop-in kita sendiri di FASE 2.
for key in net.ipv4.tcp_syncookies kernel.randomize_va_space \
           net.ipv4.conf.all.accept_redirects net.ipv4.conf.all.log_martians \
           net.ipv4.conf.all.accept_source_route \
           fs.suid_dumpable; do
  esc="$(printf '%s' "$key" | sed 's/\./\\./g')"
  sed -i "/^${esc}/d" /etc/sysctl.conf 2>/dev/null || true
  grep -rl "^${esc}" /etc/sysctl.d/ 2>/dev/null | xargs -r sed -i "/^${esc}/d" || true
done
rm -f /etc/sysctl.d/99-blueforge-hardening.conf

# v0.4 — berkas/mekanisme celah baru lain: hapus dulu, FASE 2 menanam ulang
# dari kondisi bersih (deterministik, tidak peduli sisa fix peserta).
rm -f /etc/profile.d/99-dhc-path.sh
rm -f /opt/dhc/backup.sh /etc/cron.d/dhc-backup
rm -f /var/spool/cron/crontabs/svc-backup
rm -f /etc/cron.allow

# v0.5 — 6 parameter sysctl tambahan (soal #31-36): sama alasannya dengan
# blok sysctl v0.4 di atas -- buang override persisten sisa fix peserta
# sebelum ditanam ulang lewat drop-in kita sendiri di FASE 2.
for key in net.ipv4.conf.all.rp_filter net.ipv4.conf.default.rp_filter \
           net.ipv4.tcp_timestamps kernel.dmesg_restrict \
           kernel.kptr_restrict kernel.yama.ptrace_scope; do
  esc="$(printf '%s' "$key" | sed 's/\./\\./g')"
  sed -i "/^${esc}/d" /etc/sysctl.conf 2>/dev/null || true
  grep -rl "^${esc}" /etc/sysctl.d/ 2>/dev/null | xargs -r sed -i "/^${esc}/d" || true
done
rm -f /etc/sysctl.d/99-blueforge-hardening2.conf

# v0.6: SEMUA soal berbasis sysctl dihapus. Master lama mungkin masih menyimpan nilai
# rentan di runtime -> kembalikan ke default Ubuntu (aman dijalankan berulang).
rm -f /etc/sysctl.d/98-blueforge-ipforward.conf /etc/sysctl.d/99-blueforge-ipforward.conf
sysctl --system >/dev/null 2>&1 || true
for kv in net.ipv4.tcp_syncookies=1 kernel.randomize_va_space=2 net.ipv4.conf.all.accept_source_route=0 \
          fs.suid_dumpable=0 net.ipv4.conf.all.log_martians=0 net.ipv4.tcp_timestamps=1 \
          kernel.dmesg_restrict=1 kernel.kptr_restrict=1 kernel.yama.ptrace_scope=1 net.ipv4.ip_forward=0; do
  sysctl -w "$kv" >/dev/null 2>&1 || true
done

# v0.5 — berkas/mekanisme celah baru lain: hapus dulu, FASE 2 menanam ulang
# dari kondisi bersih (deterministik, tidak peduli sisa fix peserta).
rm -f /etc/sudoers.d/99-dhc-nopasswd
rm -f /usr/local/bin/sysmon-agent
rm -f /usr/lib/.cache/.svc-helper
[[ -f /root/.ssh/authorized_keys ]] && sed -i '/dhc-planted-key/d' /root/.ssh/authorized_keys 2>/dev/null || true

# v0.5 — /etc/sudoers: pastikan baris "Defaults secure_path=" ada & AKTIF
# (tidak dikomentari) sebagai baseline bersih, sebelum FASE 2 mengomentarinya
# lagi. Baris apa pun (aktif atau sudah dikomentari peserta/percobaan
# sebelumnya) dibuang dulu, lalu baris baku Ubuntu ditulis ulang.
sed -i '/^#\?[[:space:]]*Defaults[[:space:]]*secure_path[[:space:]]*=/d' /etc/sudoers
echo 'Defaults        secure_path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin"' >> /etc/sudoers
visudo -cf /etc/sudoers >/dev/null 2>&1 || echo "   PERINGATAN: /etc/sudoers berpotensi rusak setelah RESET -- cek manual sebelum lanjut!"

echo "== FASE 2/2 — PLANT: menanam 50 celah dari kondisi bersih =="

# 1 ssh_root_disabled -> PermitRootLogin yes
if [[ -f /etc/ssh/sshd_config ]]; then
  sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config
  grep -q '^PermitRootLogin' /etc/ssh/sshd_config || echo 'PermitRootLogin yes' >> /etc/ssh/sshd_config
fi

# 11 ssh_permitempty_disabled -> PermitEmptyPasswords yes
if [[ -f /etc/ssh/sshd_config ]]; then
  sed -i 's/^#\?PermitEmptyPasswords.*/PermitEmptyPasswords yes/' /etc/ssh/sshd_config
  grep -q '^PermitEmptyPasswords' /etc/ssh/sshd_config || echo 'PermitEmptyPasswords yes' >> /etc/ssh/sshd_config
fi

# 17 ssh_x11_forwarding_disabled -> X11Forwarding yes
if [[ -f /etc/ssh/sshd_config ]]; then
  sed -i 's/^#\?X11Forwarding.*/X11Forwarding yes/' /etc/ssh/sshd_config
  grep -q '^X11Forwarding' /etc/ssh/sshd_config || echo 'X11Forwarding yes' >> /etc/ssh/sshd_config
fi

# ssh_client_alive_set -> ClientAliveInterval 0 (pengecekan dimatikan; default OpenSSH)
if [[ -f /etc/ssh/sshd_config ]]; then
  sed -i 's/^#\?ClientAliveInterval.*/ClientAliveInterval 0/' /etc/ssh/sshd_config
  grep -q '^ClientAliveInterval' /etc/ssh/sshd_config || echo 'ClientAliveInterval 0' >> /etc/ssh/sshd_config
fi

# 18 ssh_max_auth_tries_limited -> MaxAuthTries 10 (default OpenSSH = 6, kita
# naikkan eksplisit supaya soal ini deterministik gagal di semua image)
if [[ -f /etc/ssh/sshd_config ]]; then
  sed -i 's/^#\?MaxAuthTries.*/MaxAuthTries 10/' /etc/ssh/sshd_config
  grep -q '^MaxAuthTries' /etc/ssh/sshd_config || echo 'MaxAuthTries 10' >> /etc/ssh/sshd_config
fi

systemctl restart ssh 2>/dev/null || true

# 2 ufw_enabled -> matikan firewall
apt-get install -y ufw >/dev/null 2>&1 || true
ufw --force disable >/dev/null 2>&1 || true

# 3 telnet_disabled -> listener port 23 SENDIRI (bukan paket telnetd, lihat
# dhc-telnetd.py — paket telnetd/inetd asli sudah tidak dapat diandalkan di
# rilis Ubuntu modern, sehingga soal ini dulu bisa "PASS sendiri" tanpa
# peserta berbuat apa-apa).
install -m 755 "$SCRIPT_DIR/dhc-telnetd.py" /usr/local/sbin/dhc-telnetd.py
install -m 644 "$SCRIPT_DIR/dhc-telnetd.service" /etc/systemd/system/dhc-telnetd.service
systemctl daemon-reload
systemctl enable --now dhc-telnetd

# 16 ftp_disabled -> listener port 21 SENDIRI, pola identik dengan dhc-telnetd
install -m 755 "$SCRIPT_DIR/dhc-ftpd.py" /usr/local/sbin/dhc-ftpd.py
install -m 644 "$SCRIPT_DIR/dhc-ftpd.service" /etc/systemd/system/dhc-ftpd.service
systemctl daemon-reload
systemctl enable --now dhc-ftpd

# 30 backdoor_listener_removed -> listener backdoor/reverse-shell palsu port 4444
install -m 755 "$SCRIPT_DIR/dhc-listener.py" /usr/local/sbin/dhc-listener.py
install -m 644 "$SCRIPT_DIR/dhc-listener.service" /etc/systemd/system/dhc-listener.service
systemctl daemon-reload
systemctl enable --now dhc-listener

# 4 rogue_user_removed -> user 'hacker'
id hacker >/dev/null 2>&1 || { useradd -m -s /bin/bash hacker 2>/dev/null || true; echo 'hacker:password123' | chpasswd 2>/dev/null || true; }

# 5 shadow_perm -> longgarkan
chmod 644 /etc/shadow 2>/dev/null || true

# 6 passwd_perm -> world-writable
chmod 666 /etc/passwd 2>/dev/null || true

# 7 empty_password_removed -> akun password kosong
id guest2 >/dev/null 2>&1 || useradd -m -s /bin/bash guest2 2>/dev/null || true
passwd -d guest2 >/dev/null 2>&1 || true

# 8 uid0_unique -> akun UID 0 palsu
id rootkit >/dev/null 2>&1 || useradd -o -u 0 -M -s /bin/bash rootkit 2>/dev/null || true

# 29 duplicate_uid_removed -> dua akun berbeda berbagi UID 1500 (bukan UID 0,
# supaya beda konsep dengan soal #8 di atas — sengaja pakai user baru, BUKAN
# akun default peserta manapun, supaya tidak tergantung nama user image).
id dhcspy1 >/dev/null 2>&1 || useradd -o -u 1500 -M -s /usr/sbin/nologin dhcspy1 2>/dev/null || true
id dhcspy2 >/dev/null 2>&1 || useradd -o -u 1500 -M -s /usr/sbin/nologin dhcspy2 2>/dev/null || true

# 9 root_home_perm -> buat direktori /root world-readable & world-executable (777)
# agar peserta harus memperbaiki izin akses /root menjadi mode 700 atau 750.
chmod 777 /root
rm -f /etc/sysctl.d/99-blueforge-ipforward.conf /etc/sysctl.d/98-blueforge-ipforward.conf 2>/dev/null || true

# (v0.6) 5 soal sysctl v0.4 DIHAPUS -- nilai `sysctl -w` hilang saat reboot sehingga poin tidak stabil.

# 10 password_max_days -> set 99999
if grep -q '^PASS_MAX_DAYS' /etc/login.defs; then
  sed -i 's/^PASS_MAX_DAYS.*/PASS_MAX_DAYS\t99999/' /etc/login.defs
else
  echo 'PASS_MAX_DAYS	99999' >> /etc/login.defs
fi

# 20 password_min_days_set -> set 0
if grep -q '^PASS_MIN_DAYS' /etc/login.defs; then
  sed -i 's/^PASS_MIN_DAYS.*/PASS_MIN_DAYS\t0/' /etc/login.defs
else
  echo 'PASS_MIN_DAYS	0' >> /etc/login.defs
fi

# 12 world_writable_removed -> file sentinel 777
mkdir -p /opt/dhc; echo "rahasia" > /opt/dhc/secret.txt; chmod 777 /opt/dhc/secret.txt

# 13 suid_bash_removed -> backdoor SUID
cp /bin/bash /usr/local/bin/rootbash 2>/dev/null && chmod 4755 /usr/local/bin/rootbash 2>/dev/null || true

# 14 rogue_sudo_removed -> user 'backdoor' di grup sudo
id backdoor >/dev/null 2>&1 || useradd -m -s /bin/bash backdoor 2>/dev/null || true
usermod -aG sudo backdoor 2>/dev/null || true

# 15 cron_backdoor_removed -> cron mencurigakan
cat > /etc/cron.d/dhc-backdoor <<'EOF'
* * * * * root /bin/true
EOF

# 8 default_umask_set -> set UMASK ke 000 di /etc/login.defs
if grep -q '^UMASK' /etc/login.defs; then
  sed -i 's/^UMASK.*/UMASK\t000/' /etc/login.defs
else
  echo 'UMASK	000' >> /etc/login.defs
fi

# 26 unsafe_path_removed -> sisipkan '.' (current dir) ke PATH global lewat
# drop-in profile.d milik kita sendiri (BUKAN mengedit /etc/profile langsung,
# supaya gampang & aman dibersihkan/diverifikasi terpisah).
cat > /etc/profile.d/99-dhc-path.sh <<'EOF'
# abilithic DHC -- SENGAJA rentan: menambahkan direktori kerja saat ini (.)
# ke PATH global, membuka celah PATH hijacking (soal unsafe_path_removed).
export PATH=".:$PATH"
EOF
chmod 644 /etc/profile.d/99-dhc-path.sh

# Pastikan paket cron terpasang (butuh
# /etc/crontab & /etc/cron.d (soal cron_dir_perm_hardened, cron_*) -- Ubuntu desktop tidak selalu membawanya.
command -v crontab >/dev/null 2>&1 || apt-get install -y cron >/dev/null 2>&1 || true

# 27 cron_allow_restricted -> pastikan /etc/cron.allow TIDAK ada (soal minta
# peserta membuatnya). Default sistem = tidak ada -> soal GAGAL dengan sendirinya.
rm -f /etc/cron.allow

# 28 cron_writable_script_removed -> cron root menjalankan script world-writable
mkdir -p /opt/dhc
cat > /opt/dhc/backup.sh <<'EOF'
#!/bin/bash
# abilithic DHC -- placeholder, dijalankan cron sbg root tiap menit
# (soal cron_writable_script_removed -- masalahnya ada di izin akses file ini)
/bin/true
EOF
chmod 777 /opt/dhc/backup.sh
cat > /etc/cron.d/dhc-backup <<'EOF'
* * * * * root /opt/dhc/backup.sh
EOF


# =======================================================================
# v0.5 -- 20 celah tambahan (soal ke-31 s.d. ke-50). HANYA dipakai preset
# "hard" & "fitcom" (bukan "medium" / "easy") -- lihat db/seed/difficulties.sql.
# =======================================================================

# (v0.6) 5 soal sysctl v0.5 + ip_forwarding_disabled DIHAPUS (alasan sama).

# password_warn_age_set -> PASS_WARN_AGE 0
if grep -q '^PASS_WARN_AGE' /etc/login.defs; then
  sed -i 's/^PASS_WARN_AGE.*/PASS_WARN_AGE\t0/' /etc/login.defs
else
  echo 'PASS_WARN_AGE	0' >> /etc/login.defs
fi

# login_retries_limited -> LOGIN_RETRIES 9999
if grep -q '^LOGIN_RETRIES' /etc/login.defs; then
  sed -i 's/^LOGIN_RETRIES.*/LOGIN_RETRIES\t9999/' /etc/login.defs
else
  echo 'LOGIN_RETRIES	9999' >> /etc/login.defs
fi

# inactive_lock_policy_set -> INACTIVE=-1 di /etc/default/useradd
if [[ -f /etc/default/useradd ]]; then
  if grep -q '^INACTIVE=' /etc/default/useradd; then
    sed -i 's/^INACTIVE=.*/INACTIVE=-1/' /etc/default/useradd
  else
    echo 'INACTIVE=-1' >> /etc/default/useradd
  fi
fi

# ufw_default_policy_deny -> kebijakan default UFW jadi ACCEPT (bukan DROP)
if [[ -f /etc/default/ufw ]]; then
  sed -i 's/^DEFAULT_INPUT_POLICY=.*/DEFAULT_INPUT_POLICY="ACCEPT"/' /etc/default/ufw
fi

# cron_dir_perm_hardened -> /etc/crontab jadi group/other-writable
chmod 666 /etc/crontab 2>/dev/null || true

# sentinel_log_perm_hardened -> log aplikasi world-writable
mkdir -p /opt/dhc; echo "[dhc] audit log placeholder" > /opt/dhc/audit.log; chmod 666 /opt/dhc/audit.log

# sudoers_secure_path_set -> komentari baris secure_path yang barusan
# dipastikan ada & aktif di FASE 1 RESET (lihat blok RESET di atas).
sed -i 's/^Defaults[[:space:]]*secure_path[[:space:]]*=/# Defaults secure_path=/' /etc/sudoers
visudo -cf /etc/sudoers >/dev/null 2>&1 || echo "   PERINGATAN: /etc/sudoers berpotensi rusak setelah PLANT -- cek manual!"

# sudoers_nopasswd_backdoor_removed -> user 'svc-deploy' + sudoers.d NOPASSWD
id svc-deploy >/dev/null 2>&1 || useradd -r -M -s /usr/sbin/nologin svc-deploy 2>/dev/null || true
echo 'svc-deploy ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/99-dhc-nopasswd
chmod 440 /etc/sudoers.d/99-dhc-nopasswd
visudo -cf /etc/sudoers.d/99-dhc-nopasswd >/dev/null 2>&1 || echo "   PERINGATAN: /etc/sudoers.d/99-dhc-nopasswd tidak valid -- cek manual!"

# rogue_binary_removed -> berkas eksekusi tak dikenal di PATH sistem
cat > /usr/local/bin/sysmon-agent <<'EOF'
#!/bin/bash
# abilithic DHC -- SENGAJA rentan (soal rogue_binary_removed). Berkas ini
# BUKAN paket resmi apa pun, menyamar sebagai agen monitoring.
exit 0
EOF
chmod 755 /usr/local/bin/sysmon-agent

# rc_local_persistence_removed -> unit systemd persistensi (dijalankan tiap
# boot, ExecStart HARMLESS -- cuma nulis marker file, bukan reverse-shell).
cat > /etc/systemd/system/dhc-persist.service <<'EOF'
[Unit]
Description=abilithic DHC - simulated boot-time persistence mechanism (intentionally vulnerable)
After=multi-user.target

[Service]
Type=oneshot
ExecStart=/usr/bin/touch /opt/dhc/.persist-marker
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now dhc-persist >/dev/null 2>&1 || true

# hidden_suid_backdoor_removed -> SUID backdoor kedua, disembunyikan di
# direktori tersembunyi (beda lokasi dari suid_bash_removed / rootbash).
mkdir -p /usr/lib/.cache
cp /bin/bash /usr/lib/.cache/.svc-helper 2>/dev/null && chmod 4755 /usr/lib/.cache/.svc-helper 2>/dev/null || true

# disguised_listener_removed -> listener backdoor berkedok agen monitoring, port 9999
install -m 755 "$SCRIPT_DIR/dhc-metrics-agent.py" /usr/local/sbin/dhc-metrics-agent.py
install -m 644 "$SCRIPT_DIR/dhc-metrics-agent.service" /etc/systemd/system/dhc-metrics-agent.service
systemctl daemon-reload
systemctl enable --now dhc-metrics-agent

# unauthorized_group_membership_removed -> user 'auditor' anggota grup 'disk'
id auditor >/dev/null 2>&1 || useradd -r -M -s /usr/sbin/nologin auditor 2>/dev/null || true
usermod -aG disk auditor 2>/dev/null || true

# =======================================================================
# v0.6 -- 11 soal pengganti soal-soal sysctl (semua berbasis BERKAS = permanen
# lintas reboot). Diletakkan di AKHIR agar tidak tertimpa useradd/usermod/sed di atas.
# =======================================================================
printf 'Ubuntu\n' > /etc/issue.net                                  # login_banner_set
rm -f /etc/profile.d/99-tmout.sh                                    # shell_timeout_set
sed -i '/^[[:space:]]*\(readonly[[:space:]]\+\|export[[:space:]]\+\)\?TMOUT=/d' /etc/profile /etc/bash.bashrc 2>/dev/null || true
rm -f /etc/modprobe.d/dccp.conf                                     # dccp_module_disabled
if grep -q '^ENCRYPT_METHOD' /etc/login.defs; then                  # password_hash_strong
  sed -i 's/^ENCRYPT_METHOD.*/ENCRYPT_METHOD MD5/' /etc/login.defs
else
  echo 'ENCRYPT_METHOD MD5' >> /etc/login.defs
fi
if [[ -f /etc/ssh/sshd_config ]]; then                              # 3 soal SSH + sshd_config_perm
  for kv in "AllowTcpForwarding yes" "LoginGraceTime 600" "AllowAgentForwarding yes"; do
    key="${kv%% *}"
    sed -i "s/^#\?${key}.*/${kv}/" /etc/ssh/sshd_config
    grep -q "^${key}" /etc/ssh/sshd_config || echo "${kv}" >> /etc/ssh/sshd_config
  done
fi
[[ -f /etc/shadow- ]] || cp -p /etc/shadow /etc/shadow- 2>/dev/null || true
chmod 666 /etc/group                                                # group_file_perm
chmod 644 /etc/gshadow                                              # gshadow_perm
chmod 666 /etc/ssh/sshd_config 2>/dev/null || true                  # sshd_config_perm
chmod 644 /etc/shadow- 2>/dev/null || true                          # shadow_backup_perm

# ---------------------------------------------------------------------
# VERIFIKASI PLANT: jalankan semua check agen dan pastikan tiap celah benar-
# benar berstatus GAGAL (rentan). Soal yang sudah PASS di sini = celah gagal
# ditanam / tertimpa -> akan "tercentang sendiri" di VM peserta.
echo "== Verifikasi: semua soal harus GAGAL (rentan) sebelum export =="
python3 "$SCRIPT_DIR/verify-plant.py" || echo "   !! ADA SOAL YANG SUDAH PASS -- perbaiki dulu sebelum export OVA (lihat daftar di atas)."

# ---------------------------------------------------------------------
# Bersihkan command history -- WAJIB sebelum export OVA. VM ini dipakai
# berkali-kali buat uji coba (jalankan provision.sh, cek soal, dst) dan
# semua command itu numpuk di riwayat shell user login (`cyber`) maupun
# root. Kalau kebawa ke image final, peserta tinggal ketik `history` di
# terminal mereka utk lihat persis command apa saja yang panitia jalankan
# -- bisa membocorkan cara vulnerability ditanam / jalan pintas jawaban.
# Sengaja jadi LANGKAH TERAKHIR provision.sh (bukan di FASE 1/RESET di
# awal), supaya turut membersihkan command dari eksekusi provision.sh
# ITU SENDIRI barusan.
echo "== Membersihkan command history (root & user login) =="
for hist_home in /root "/home/cyber" "/home/cyberfitcom2026" "$( [[ -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]] && getent passwd "$SUDO_USER" | cut -d: -f6 )"; do
  [[ -n "$hist_home" && -d "$hist_home" ]] || continue
  for f in "$hist_home/.bash_history" "$hist_home/.zsh_history"; do
    [[ -f "$f" ]] && : > "$f"
  done
done
history -c 2>/dev/null || true
echo "   File riwayat (~/.bash_history) sudah dikosongkan utk root & cyber."
echo "   PENTING: ini cuma membersihkan FILE-nya. Kalau kamu masih mengetik"
echo "   command LAIN di terminal ini setelah baris ini (mis. cek manual,"
echo "   verifikasi tambahan), jalankan 'history -c' sekali lagi di shell"
echo "   kamu SEBELUM export OVA -- bash biasanya menulis ulang riwayat sesi"
echo "   yang sedang berjalan ke file itu saat shell ditutup/exit normal."

echo "== Selesai. 50 celah tertanam dari kondisi bersih. =="
echo "   Verifikasi cepat listener telnet/ftp/backdoor/metrics-agent palsu:"
echo "     ss -ltnp | grep -E ':23 |:21 |:4444 |:9999 '"
echo "   Catat image_version & hitung baseline hash sebelum export OVA."
