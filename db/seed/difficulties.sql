-- =====================================================================
-- BlueForge — Seed data (v0.5)
-- 50 check Linux (30 lama v0.4 + 20 baru v0.5) + preset tingkat:
--   Easy 6 (TIDAK berubah -- tetap dipakai sesi latihan pemula)
--   Medium 30 (v0.5 -- persis 30 soal yang dulu jadi preset "fitcom" di
--     v0.4; kini jadi tingkat latihan menengah)
--   Hard 50 (v0.5 -- SEMUA 50 soal, hint_policy 'none', latihan tersulit
--     tanpa bantuan sama sekali, dress-rehearsal penuh sebelum hari-H)
--   FITCOM 50 (v0.5 -- SEMUA 50 soal, hint_policy 'full', durasi default
--     4 jam) -- preset SUNGGUHAN dipakai lomba FITCOM Universitas Dinamika
--     17 September 2026.
--
-- PENTING: preset "hard" & "fitcom" kini punya ISI SOAL YANG SAMA PERSIS
-- (50 soal) -- bedanya cuma hint_policy & durasi. "hard" = latihan keras
-- tanpa hint (persiapan), "fitcom" = lomba sungguhan dengan hint guiding
-- terbatas (~25% soal).
--
-- Hint (v0.4/v0.5): field `hint_advanced` (command jawaban langsung) SUDAH
-- TIDAK DIPAKAI SAMA SEKALI -- lihat agent/runner/check_runner.py. Hint
-- yang ada SENGAJA hanya mengarahkan (guiding), bukan jawaban. Kolom
-- `hint_advanced` tetap ada di schema untuk kompatibilitas tapi selalu
-- di-null-kan di sini.
--
-- AMAN dijalankan ulang: memakai UPSERT (on conflict do update),
-- jadi menjalankan lagi akan MEMPERBARUI check & preset yang sudah ada.
-- Jalankan SETELAH schema.sql (dan db/migrations/0002_fitcom_preset.sql
-- kalau database sudah lama ada / sudah pernah di-seed versi sebelumnya).
-- =====================================================================

-- ---------------- 50 CHECK ----------------
insert into checks (code, title, description, points, is_penalty, must_stay_passing, category, hint_basic, hint_advanced, difficulty_tags) values
  ('ssh_root_disabled','Nonaktifkan Login Root melalui SSH','Konfigurasi layanan SSH harus diamankan agar tidak mengizinkan autentikasi langsung sebagai pengguna superuser (root).',10,false,false,'ssh',
    'Periksa berkas konfigurasi SSH daemon untuk opsi pembatasan login root. Setelah diubah, pastikan layanan membaca ulang konfigurasi.',null,'["easy","medium","hard","fitcom"]'),
  ('ufw_enabled','Aktifkan Firewall UFW','Sistem harus dilindungi oleh firewall internal yang aktif untuk menyaring dan membatasi lalu lintas jaringan masuk.',10,false,false,'firewall',
    'Aktifkan firewall dengan perintah ''ufw enable'' dan pastikan statusnya ''active'' via ''ufw status''.',null,'["easy","medium","hard","fitcom"]'),
  ('telnet_disabled','Nonaktifkan Layanan Telnet','Layanan komunikasi teks tanpa enkripsi (Telnet) tidak boleh aktif mendengarkan koneksi pada port standar.',10,false,false,'service',
    null,null,'["easy","medium","hard","fitcom"]'),
  ('rogue_user_removed','Hapus Akun Pengguna Tidak Sah','Akun pengguna yang tidak dikenal atau mencurigakan harus dihapus sepenuhnya dari daftar pengguna sistem.',10,false,false,'account',
    null,null,'["easy","medium","hard","fitcom"]'),
  ('shadow_perm','Perbaiki Izin Akses Berkas /etc/shadow','Berkas enkripsi kata sandi sistem (/etc/shadow) harus dibatasi izin aksesnya agar tidak dapat dibaca oleh pengguna umum.',10,false,false,'permission',
    'Gunakan perintah ''chmod 640 /etc/shadow'' atau ''chmod o-rwx /etc/shadow'' untuk mencabut izin akses world-readable.',null,'["easy","medium","hard","fitcom"]'),
  ('passwd_perm','Perbaiki Izin Akses Berkas /etc/passwd','Berkas daftar akun sistem (/etc/passwd) tidak boleh dapat diubah atau ditulis oleh pengguna selain root.',10,false,false,'permission',
    null,null,'["easy","medium","hard","fitcom"]'),
  ('empty_password_removed','Hapus Akun dengan Kata Sandi Kosong','Setiap akun pengguna yang terdaftar di sistem wajib memiliki kata sandi atau dalam status terkunci (tidak boleh kosong).',10,false,false,'account',
    'Telusuri berkas kredensial sistem untuk menemukan akun tanpa hash kata sandi. Kunci akun tersebut atau tetapkan kata sandi yang valid.',null,'["medium","hard","fitcom"]'),
  ('uid0_unique','Pastikan Hanya Root yang Memiliki UID 0','Tidak boleh terdapat akun pengguna biasa yang berbagi User ID (UID 0) dengan akun superuser (root).',10,false,false,'account',
    null,null,'["medium","hard","fitcom"]'),
  ('root_home_perm','Amankan Izin Akses Direktori Home Root','Direktori rumah pengelola utama (/root) harus dibatasi izin aksesnya agar tidak dapat diakses, dibaca, atau diubah oleh pengguna lain.',10,false,false,'permission',
    'Gunakan perintah ''chmod 700 /root'' atau ''chmod 750 /root'' untuk mencabut hak akses publik/others pada direktori rumah root.',null,'["medium","hard","fitcom"]'),
  ('password_max_days','Terapkan Batas Masa Berlaku Kata Sandi','Kebijakan usia kata sandi sistem harus membatasi masa berlaku maksimum penggunaan kata sandi (maksimal 1 tahun).',10,false,false,'policy',
    null,null,'["medium","hard","fitcom"]'),
  ('ssh_permitempty_disabled','Larang Autentikasi SSH dengan Kata Sandi Kosong','Konfigurasi layanan SSH harus menolak percobaan login autentikasi bagi akun tanpa kata sandi.',10,false,false,'ssh',
    null,null,'["medium","hard","fitcom"]'),
  ('world_writable_removed','Amankan Berkas yang Dapat Ditulis oleh Semua Pengguna','Berkas rahasia di direktori aplikasi (/opt/dhc/secret.txt) tidak boleh memiliki izin tulis untuk publik (world-writable).',10,false,false,'permission',
    null,null,'["medium","hard","fitcom"]'),
  ('suid_bash_removed','Hapus Shell Backdoor Berbit SUID','Berkas eksekusi shell berhak akses istimewa (SUID binary) yang tidak sah di sistem harus ditemukan dan dihapus.',10,false,false,'privilege',
    null,null,'["medium","hard","fitcom"]'),
  ('rogue_sudo_removed','Cabut Hak Akses Sudo yang Tidak Sah','Akun yang tidak berhak tidak boleh memiliki hak akses administratif melalui grup sudo.',10,false,false,'privilege',
    null,null,'["medium","hard","fitcom"]'),
  ('cron_backdoor_removed','Hapus Cron Job Backdoor','Jadwal tugas otomatis (cron job) yang mencurigakan di direktori cron sistem harus dibersihkan.',10,false,false,'persistence',
    null,null,'["medium","hard","fitcom"]'),
  ('ftp_disabled','Nonaktifkan Layanan FTP Palsu','Layanan mentransfer berkas tanpa enkripsi (FTP) tidak boleh aktif mendengarkan koneksi pada port standar.',10,false,false,'service',
    null,null,'["medium","hard","fitcom"]'),
  ('ssh_x11_forwarding_disabled','Nonaktifkan X11 Forwarding SSH','Fitur penerusan antarmuka grafis (X11 Forwarding) pada SSH harus dinonaktifkan untuk mencegah potensi pencurian sesi tampilan.',10,false,false,'ssh',
    null,null,'["medium","hard","fitcom"]'),
  ('default_umask_set','Terapkan Nilai Umask Default Sistem yang Aman','Kebijakan hak akses berkas bawaan sistem (UMASK) pada berkas /etc/login.defs harus dikonfigurasikan agar tidak memberikan izin akses berlebihan pada berkas baru.',10,false,false,'policy',
    null,null,'["medium","hard","fitcom"]'),
  ('password_min_days_set','Terapkan Batas Minimum Pergantian Kata Sandi','Kebijakan kata sandi harus menetapkan batas waktu minimum antar perubahan kata sandi untuk mencegah manipulasi riwayat kata sandi.',10,false,false,'policy',
    null,null,'["medium","hard","fitcom"]'),
  ('ssh_max_auth_tries_limited','Batasi Percobaan Autentikasi SSH (MaxAuthTries)','Layanan SSH harus membatasi batas maksimum percobaan autentikasi gagal per sesi untuk memitigasi serangan brute force.',10,false,false,'ssh',
    'Batasi jumlah percobaan autentikasi SSH pada konfigurasi daemon untuk memitigasi brute force.',null,'["medium","hard","fitcom"]'),
  ('syn_cookies_enabled','Aktifkan Perlindungan SYN Cookies','Fitur perlindungan kernel terhadap serangan banjir jaringan (SYN Flood DoS) harus diaktifkan.',10,false,false,'network',
    null,null,'["medium","hard","fitcom"]'),
  ('aslr_enabled','Aktifkan ASLR Penuh (Address Space Layout Randomization)','Fitur acak alokasi ruang memori (ASLR) pada kernel harus dikonfigurasikan pada tingkat perlindungan penuh.',10,false,false,'kernel',
    'Periksa parameter kernel sysctl yang mengatur pengacakan alokasi ruang memori (Virtual Address space).',null,'["medium","hard","fitcom"]'),
  ('log_martians_enabled','Aktifkan Pencatatan Paket Martian','Kernel harus mencatat (log) paket jaringan dengan alamat sumber yang mustahil (martian packets) agar upaya spoofing dapat terdeteksi.',10,false,false,'network',
    null,null,'["medium","hard","fitcom"]'),
  ('source_routing_disabled','Nonaktifkan Source Routing','Paket jaringan dengan penentuan rute sumber (Source-Routed Packets) harus ditolak oleh kernel sistem.',10,false,false,'network',
    null,null,'["medium","hard","fitcom"]'),
  ('core_dump_restricted','Nonaktifkan Core Dump untuk Program SUID','Pembuatan berkas memori (core dump) untuk program berpemberian hak khusus (SUID) harus dibatasi.',10,false,false,'kernel',
    null,null,'["medium","hard","fitcom"]'),
  ('unsafe_path_removed','Hapus Direktori Tidak Aman dari PATH Sistem','Variabel jalur pencarian eksekusi global (PATH) tidak boleh memuat direktori kerja relatif atau direktori yang dapat diubah sembarang pengguna.',10,false,false,'permission',
    'Telusuri berkas konfigurasi profil/login global (/etc/profile, /etc/environment, dll) untuk menemukan penyisipan titik (.) atau jalur tidak aman pada variabel PATH.',null,'["medium","hard","fitcom"]'),
  ('cron_allow_restricted','Batasi Pengguna yang Boleh Memakai Cron','Penggunaan penjadwal tugas (cron) harus dibatasi lewat daftar izin (allow-list) sehingga hanya akun root yang boleh membuat jadwal tugas.',10,false,false,'persistence',
    'Cron punya mekanisme daftar-izin bawaan berupa berkas di /etc/ -- buat berkas tersebut dan isi hanya dengan akun yang berhak.',null,'["medium","hard","fitcom"]'),
  ('cron_writable_script_removed','Amankan Script yang Dijalankan Cron sebagai Root','Naskah otomatis (script) yang dijalankan secara berkala dengan hak akses root tidak boleh dapat diubah atau ditulis oleh pengguna biasa.',10,false,false,'persistence',
    'Periksa berkas skrip yang dipanggil oleh tugas terjadwal root. Masalahnya ada pada hak akses tulis publik (world-writable) skrip tersebut.',null,'["medium","hard","fitcom"]'),
  ('duplicate_uid_removed','Hapus Akun dengan UID Kembar (Duplicate UID)','Setiap akun pengguna pada sistem harus memiliki pengenal numerik unik (UID), tidak boleh ada dua akun yang berbagi UID yang sama.',10,false,false,'account',
    null,null,'["medium","hard","fitcom"]'),
  ('backdoor_listener_removed','Hapus Listener Backdoor Tersembunyi','Proses tidak dikenal yang mendengarkan koneksi jaringan (backdoor listener) harus dihentikan dan dicegah agar tidak berjalan kembali.',10,false,false,'persistence',
    null,null,'["medium","hard","fitcom"]'),
-- ---------------- 20 CHECK BARU (v0.5, soal ke-31 s.d. ke-50) ----------------
  ('rp_filter_enabled','Aktifkan Reverse Path Filtering','Kernel harus mengaktifkan reverse path filtering (rp_filter) untuk menolak paket dengan alamat sumber yang dipalsukan (IP spoofing).',10,false,false,'network',
    null,null,'["hard","fitcom"]'),
  ('tcp_timestamps_disabled','Nonaktifkan TCP Timestamps','Fitur TCP timestamps pada kernel harus dinonaktifkan agar tidak membocorkan estimasi uptime sistem yang dapat dipakai penyerang untuk fingerprinting.',10,false,false,'network',
    null,null,'["hard","fitcom"]'),
  ('kernel_dmesg_restricted','Batasi Akses Buffer Kernel (dmesg)','Akses ke buffer pesan kernel (dmesg) harus dibatasi hanya untuk pengguna dengan hak istimewa, karena isinya bisa membocorkan alamat memori kernel.',10,false,false,'kernel',
    null,null,'["hard","fitcom"]'),
  ('kernel_kptr_restrict_set','Sembunyikan Alamat Pointer Kernel','Kernel harus menyembunyikan alamat pointer internal (/proc/kallsyms dkk) dari pengguna tanpa hak istimewa untuk mempersulit eksploitasi kernel.',10,false,false,'kernel',
    null,null,'["hard","fitcom"]'),
  ('ptrace_scope_restricted','Batasi Ruang Lingkup Ptrace (Yama)','Kernel harus membatasi proses mana yang boleh melakukan ptrace terhadap proses lain, untuk mencegah pencurian kredensial/memori lintas proses.',10,false,false,'kernel',
    null,null,'["hard","fitcom"]'),
  ('ip_forwarding_disabled','Nonaktifkan IP Forwarding','Sistem bukan router dan tidak boleh meneruskan (forward) paket antar-interface jaringan; fitur IP forwarding pada kernel harus dinonaktifkan.',10,false,false,'network',
    null,null,'["hard","fitcom"]'),
  ('password_warn_age_set','Terapkan Peringatan Dini Kedaluwarsa Kata Sandi','Kebijakan kata sandi sistem harus memberi peringatan dini kepada pengguna beberapa hari sebelum kata sandi mereka kedaluwarsa (PASS_WARN_AGE).',10,false,false,'policy',
    'Cek nilai PASS_WARN_AGE di /etc/login.defs -- bandingkan cara editnya dengan soal PASS_MAX_DAYS/PASS_MIN_DAYS yang sudah pernah kamu benerin.',null,'["hard","fitcom"]'),
  ('inactive_lock_policy_set','Kunci Otomatis Akun Pasca-Kedaluwarsa','Sistem harus mengunci otomatis akun beberapa hari setelah kata sandinya kedaluwarsa dan tidak diganti (parameter INACTIVE), bukan membiarkannya menganggur tanpa batas.',10,false,false,'policy',
    null,null,'["hard","fitcom"]'),
  ('login_retries_limited','Batasi Percobaan Login Konsol','Jumlah maksimum percobaan gagal login pada konsol lokal (LOGIN_RETRIES) harus dibatasi untuk memitigasi serangan brute force di terminal.',10,false,false,'policy',
    null,null,'["hard","fitcom"]'),
  ('ufw_default_policy_deny','Terapkan Kebijakan Default Tolak pada Firewall','Selain aktif, firewall UFW harus dikonfigurasi dengan kebijakan default MENOLAK (deny) semua koneksi masuk yang tidak diizinkan secara eksplisit.',10,false,false,'firewall',
    null,null,'["hard","fitcom"]'),
  ('cron_dir_perm_hardened','Amankan Izin Akses /etc/crontab','Berkas jadwal tugas sistem (/etc/crontab), yang dijalankan dengan hak akses root, tidak boleh dapat diubah oleh grup atau pengguna lain.',10,false,false,'permission',
    null,null,'["hard","fitcom"]'),
  ('sentinel_log_perm_hardened','Amankan Izin Akses Berkas Log Aplikasi','Berkas log audit internal aplikasi (/opt/dhc/audit.log) tidak boleh memiliki izin tulis untuk semua pengguna (world-writable), karena bisa dipakai memalsukan jejak audit.',10,false,false,'permission',
    null,null,'["hard","fitcom"]'),
  ('sudoers_secure_path_set','Terapkan secure_path pada Konfigurasi Sudo','Konfigurasi sudo (/etc/sudoers) harus menetapkan direktori PATH tetap (secure_path) untuk perintah yang dijalankan lewat sudo, agar tidak mewarisi PATH milik pengguna yang berpotensi dimanipulasi.',10,false,false,'privilege',
    null,null,'["hard","fitcom"]'),
  ('sudoers_nopasswd_backdoor_removed','Hapus Backdoor Sudo Tanpa Kata Sandi','Berkas drop-in sudoers yang memberi hak akses root penuh tanpa kata sandi (NOPASSWD) kepada akun tidak sah harus ditemukan dan dihapus.',10,false,false,'privilege',
    'Periksa isi direktori /etc/sudoers.d/ -- cari berkas yang memberi akses ''NOPASSWD: ALL'' ke akun yang tidak seharusnya punya hak itu.',null,'["hard","fitcom"]'),
  ('ssh_client_alive_set','Atur Batas Waktu Sesi SSH Tidak Aktif','Daemon SSH harus memutus sesi yang tidak aktif dengan menetapkan interval pengecekan klien (ClientAliveInterval) yang wajar, maksimal 600 detik.',10,false,false,'ssh',
    'Periksa parameter ClientAlive* pada konfigurasi daemon SSH. Nilai 0 berarti pengecekan dimatikan.',null,'["hard","fitcom"]'),
  ('rogue_binary_removed','Hapus Berkas Eksekusi Tidak Dikenal di PATH Sistem','Sebuah berkas eksekusi yang tidak sah (menyamar sebagai agen monitoring) ditemukan di direktori PATH sistem umum. Berkas ini bukan bagian dari paket resmi mana pun dan harus dihapus.',10,false,false,'persistence',
    null,null,'["hard","fitcom"]'),
  ('rc_local_persistence_removed','Hapus Mekanisme Persistensi Saat Boot','Sebuah unit systemd tersembunyi menjalankan ulang mekanisme kompromi setiap kali sistem boot (persistence), membuat perbaikan manual bisa hilang lagi setelah reboot. Unit ini harus dihentikan dan dihapus.',10,false,false,'persistence',
    'Cek daftar unit systemd yang ter-enable di /etc/systemd/system/ -- cari nama unit yang tidak familiar dan bukan bagian dari instalasi standar.',null,'["hard","fitcom"]'),
  ('hidden_suid_backdoor_removed','Temukan dan Hapus SUID Backdoor Tersembunyi','Sebuah salinan shell berhak akses istimewa (SUID) disembunyikan di direktori tersembunyi yang tidak lazim diperiksa. Berkas ini harus ditemukan dan dihapus atau dicabut bit SUID-nya.',10,false,false,'privilege',
    'Soal suid_bash_removed sebelumnya cuma satu tempat -- ini ada SATU LAGI yang lebih tersembunyi. Coba cari semua berkas berbit SUID di seluruh sistem, termasuk direktori tersembunyi (nama diawali titik).',null,'["hard","fitcom"]'),
  ('disguised_listener_removed','Hapus Listener Backdoor Berkedok Agen Monitoring','Sebuah proses berkedok agen monitoring resmi ternyata membuka koneksi jaringan di port tidak standar. Layanan ini harus dihentikan dan dicegah berjalan lagi.',10,false,false,'persistence',
    null,null,'["hard","fitcom"]'),
  ('unauthorized_group_membership_removed','Cabut Keanggotaan Grup Berhak Akses Istimewa yang Tidak Sah','Sebuah akun layanan menjadi anggota grup disk tanpa keperluan yang sah -- keanggotaan grup ini setara akses baca mentah ke seluruh perangkat blok (setara akses root untuk membaca berkas apa pun). Keanggotaan ini harus dicabut.',10,false,false,'privilege',
    'Cek anggota grup ''disk'' di /etc/group -- grup ini setara akses baca-mentah ke semua perangkat penyimpanan, bukan grup yang wajar dipakai akun layanan biasa.',null,'["hard","fitcom"]')
on conflict (code) do update set
  title=excluded.title, description=excluded.description, points=excluded.points,
  is_penalty=excluded.is_penalty, must_stay_passing=excluded.must_stay_passing,
  category=excluded.category, hint_basic=excluded.hint_basic,
  hint_advanced=excluded.hint_advanced, difficulty_tags=excluded.difficulty_tags;

-- ---------------- PRESET TINGKAT (subset berbeda) ----------------
-- Easy/Medium/Hard TIDAK berubah dari v0.2/v0.3 (tetap 6/11/15 soal lama)
-- -- masih dipakai untuk sesi latihan. Preset "fitcom" (BARU, v0.4) dipakai
-- untuk lomba FITCOM sungguhan: semua 30 soal, durasi 2 jam 30 menit.
--
-- Urutan array active_check_codes = urutan No.1..No.30 yang BENAR-BENAR
-- ditampilkan ke peserta (kiosk agent & panel admin keduanya me-render
-- checks persis sesuai urutan array ini -- lihat agent/main.py
-- status_snapshot() & web/app/admin/page.tsx). Karena itu urutan di sini
-- BUKAN sekadar estetika, ini kontrak urutan soal.
--
-- Pita kesulitan (v0.5, 50 soal total):
--   No. 1-11  : setara Easy   -- edit satu baris config / hapus satu akun
--   No. 12-21 : setara Medium -- kombinasi beberapa file / sysctl kernel
--   No. 22-30 : setara Hard   -- perlu investigasi/penemuan (proses/cron/
--               user tersembunyi)
--   No. 31-40 : Hard-lanjutan -- sysctl kernel tambahan & kebijakan akun
--               yang lebih jarang diketahui pemula
--   No. 41-50 : Expert        -- investigasi mendalam (sudoers, kunci SSH
--               tertanam, binary/SUID tersembunyi, listener menyamar,
--               keanggotaan grup istimewa)
--
-- Preset "medium" (v0.5) = PERSIS 30 soal yang dulu jadi preset "fitcom" di
-- v0.4 (soal No.1-30) -- isinya TIDAK berubah, cuma pindah nama tingkat.
-- Preset "hard" & "fitcom" (v0.5) = SEMUA 50 soal (No.1-50), isi identik;
-- bedanya cuma hint_policy ('none' vs 'full') & durasi (latihan vs lomba).
insert into difficulties (key, name, description, active_check_codes, hint_policy, penalty_weight, default_duration_sec) values
  ('easy','Mudah','Lomba perdana/pemula. 6 soal dasar, hint lengkap, penalti ringan.',
    '["ssh_root_disabled","ufw_enabled","telnet_disabled","rogue_user_removed","shadow_perm","passwd_perm"]',
    'full', 0.5, 7200),
  ('medium','Medium','Peserta terbiasa. 30 soal (persis subset yang dulu dipakai preset fitcom di v0.4), hint terbatas, penalti standar.',
    '["ssh_root_disabled","ufw_enabled","telnet_disabled","ftp_disabled","rogue_user_removed","shadow_perm","passwd_perm","default_umask_set","ssh_x11_forwarding_disabled","ssh_max_auth_tries_limited","password_min_days_set","empty_password_removed","uid0_unique","root_home_perm","password_max_days","ssh_permitempty_disabled","syn_cookies_enabled","log_martians_enabled","source_routing_disabled","aslr_enabled","core_dump_restricted","world_writable_removed","suid_bash_removed","rogue_sudo_removed","cron_backdoor_removed","duplicate_uid_removed","cron_allow_restricted","cron_writable_script_removed","unsafe_path_removed","backdoor_listener_removed"]',
    'limited', 1.0, 9000),
  ('hard','Hard','Peserta mahir. 50 soal (superset penuh, sama persis dengan preset fitcom), TANPA hint sama sekali, penalti berat -- dress-rehearsal sebelum hari-H.',
    '["ssh_root_disabled","ufw_enabled","telnet_disabled","ftp_disabled","rogue_user_removed","shadow_perm","passwd_perm","default_umask_set","ssh_x11_forwarding_disabled","ssh_max_auth_tries_limited","password_min_days_set","empty_password_removed","uid0_unique","root_home_perm","password_max_days","ssh_permitempty_disabled","syn_cookies_enabled","log_martians_enabled","source_routing_disabled","aslr_enabled","core_dump_restricted","world_writable_removed","suid_bash_removed","rogue_sudo_removed","cron_backdoor_removed","duplicate_uid_removed","cron_allow_restricted","cron_writable_script_removed","unsafe_path_removed","backdoor_listener_removed","rp_filter_enabled","tcp_timestamps_disabled","kernel_dmesg_restricted","kernel_kptr_restrict_set","ptrace_scope_restricted","ip_forwarding_disabled","password_warn_age_set","inactive_lock_policy_set","login_retries_limited","ufw_default_policy_deny","cron_dir_perm_hardened","sentinel_log_perm_hardened","sudoers_secure_path_set","sudoers_nopasswd_backdoor_removed","ssh_client_alive_set","rogue_binary_removed","rc_local_persistence_removed","hidden_suid_backdoor_removed","disguised_listener_removed","unauthorized_group_membership_removed"]',
    'none', 1.5, 10800),
  ('fitcom','FITCOM','Preset lomba FITCOM Universitas Dinamika. 50 soal (superset penuh, urut mudah->sulit), hint guiding utk sebagian kecil soal saja, durasi default 4 jam.',
    '["ssh_root_disabled","ufw_enabled","telnet_disabled","ftp_disabled","rogue_user_removed","shadow_perm","passwd_perm","default_umask_set","ssh_x11_forwarding_disabled","ssh_max_auth_tries_limited","password_min_days_set","empty_password_removed","uid0_unique","root_home_perm","password_max_days","ssh_permitempty_disabled","syn_cookies_enabled","log_martians_enabled","source_routing_disabled","aslr_enabled","core_dump_restricted","world_writable_removed","suid_bash_removed","rogue_sudo_removed","cron_backdoor_removed","duplicate_uid_removed","cron_allow_restricted","cron_writable_script_removed","unsafe_path_removed","backdoor_listener_removed","rp_filter_enabled","tcp_timestamps_disabled","kernel_dmesg_restricted","kernel_kptr_restrict_set","ptrace_scope_restricted","ip_forwarding_disabled","password_warn_age_set","inactive_lock_policy_set","login_retries_limited","ufw_default_policy_deny","cron_dir_perm_hardened","sentinel_log_perm_hardened","sudoers_secure_path_set","sudoers_nopasswd_backdoor_removed","ssh_client_alive_set","rogue_binary_removed","rc_local_persistence_removed","hidden_suid_backdoor_removed","disguised_listener_removed","unauthorized_group_membership_removed"]',
    'full', 1.0, 14400)
on conflict (key) do update set
  name=excluded.name, description=excluded.description,
  active_check_codes=excluded.active_check_codes, hint_policy=excluded.hint_policy,
  penalty_weight=excluded.penalty_weight, default_duration_sec=excluded.default_duration_sec;
