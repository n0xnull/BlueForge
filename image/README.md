# Image VM — BlueForge

> **OVA tidak disimpan di repo** (terlalu besar). Repo hanya menyimpan **script pembangun**.

## ⬇️ Download

| File | Link |
|---|---|
| **BlueForge VM (.ova)** | [Google Drive — tinyurl.com/BlueForge-VMWare](https://tinyurl.com/BlueForge-VMWare) |
| **VMware Workstation Player** | [vmware.com/products/workstation-player](https://www.vmware.com/products/workstation-player.html) |

**Cara import:**
1. Buka VMware → **File → Open** → pilih file `.ova`.
2. Import → jalankan VM.
3. Boot → kiosk BlueForge muncul otomatis.

> Setelah import (khusus panitia): jalankan `sudo bash ~/BlueForge/image/build/provision.sh`
> sekali untuk menanam celah sebelum VM didistribusikan ke peserta.

## Cara membangun base image (ringkas)

1. Install **Ubuntu Server 24.04 LTS** di VMware (lihat TDD). Update penuh:
   ```bash
   sudo apt update && sudo apt -y upgrade
   ```
2. **Snapshot "clean baseline"** di VMware (titik balik aman).
3. Pasang agen:
   ```bash
   sudo mkdir -p /opt/blueforge-agent
   sudo cp -r agent/* /opt/blueforge-agent/
   cd /opt/blueforge-agent && sudo cp config.example.yaml config.yaml
   # edit config.yaml -> portal_url ke URL produksi
   sudo apt -y install python3-pip && sudo pip3 install -r requirements.txt
   sudo cp systemd/blueforge-agent.service /etc/systemd/system/
   sudo systemctl daemon-reload && sudo systemctl enable --now blueforge-agent
   ```
4. **Tanam celah (canonical dirty state)** menggunakan `image/build/provision.sh`
   (menanam semua 50 celah v0.5 — lihat daftar di bawah).
5. Catat `image_version` & hitung `canonical_baseline_hash`.
6. **Export OVA**: `File → Export to OVF/OVA`. Hitung checksum:
   ```bash
   sha256sum blueforge-2024.04.ova
   ```
7. Unggah OVA + checksum ke Releases. Bagikan link ke peserta.

## Daftar celah (50 check, v0.5)

`image/build/provision.sh` sekarang dua fase: **RESET** (bersihkan sisa
provisioning/percobaan sebelumnya — user rogue lama, unit systemd, rule ufw
kustom, override `ip_forward` yang ter-persist) lalu **PLANT** (tanam ulang
semua 50 celah dari kondisi bersih itu — 30 celah lama v0.4 + 20 celah baru
v0.5, langkah terakhir di skrip). Aman dijalankan berkali-kali di VM yang
sama saat testing — hasilnya selalu deterministik.

> Daftar lengkap ke-50 kode check + kondisi rentan yang ditanam untuk
> masing-masing **tidak diduplikasi di sini** (dokumen ini sudah 3 kali
> ketinggalan zaman — sempat berhenti di 5, lalu 15 dari 30 — begitu daftar
> soal bertambah). Sumber kebenaran tunggal ada di dua tempat yang SELALU
> sinkron dengan kode:
> - `image/build/provision.sh` — persis apa yang ditanam ke VM (baca komentar
>   per-check di sana, dikelompokkan per rilis: v0.1 dasar, blok v0.4 "+15
>   celah baru", blok v0.5 "20 celah tambahan").
> - `agent/checks/<code>/manifest.yaml` — deskripsi soal per kode (dibaca
>   peserta di kiosk) dan `agent/checks/<code>/check.py` — logika PASS/FAIL
>   persis yang dijalankan agen.
> - Untuk panitia: kunci jawaban lengkap (perintah fix per soal) ada di
>   `KUNCI-JAWABAN-BlueForge.md`/`.txt` — disimpan DI LUAR repo git, lihat
>   catatan di kepala berkas itu.

> **Kenapa `telnet_disabled` tidak lagi pakai paket `telnetd`**: paket itu
> sudah tak bisa diandalkan (kadang tak tersedia/tak bisa jalan lewat
> systemd) di rilis Ubuntu modern, sehingga soal ini bisa "PASS sendiri"
> tanpa peserta berbuat apa-apa. Diganti listener TCP minimal sendiri
> (`dhc-telnetd.py` + `dhc-telnetd.service`) yang selalu bisa jalan di
> versi Ubuntu berapa pun — lihat komentar di `dhc-telnetd.py`.

Lihat `image/build/provision.sh`.
