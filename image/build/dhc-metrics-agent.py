#!/usr/bin/env python3
"""abilithic DHC — listener backdoor BERKEDOK agen monitoring resmi
(SENGAJA rentan, soal `disguised_listener_removed`), listen di port TCP
9999 dengan nama proses/unit yang terdengar legit ("metrics agent") --
tujuan pedagogisnya: nama layanan yang terlihat resmi TIDAK berarti aman,
peserta tetap wajib memeriksa APA yang benar-benar listen di sistem
(mis. `ss -ltnp`), bukan cuma percaya nama unit-nya.

Sama seperti dhc-listener.py/dhc-telnetd.py/dhc-ftpd.py: listener minimal
ini cuma pakai modul `socket` bawaan Python (tidak ada dependensi
eksternal), supaya selalu bisa jalan konsisten di image mana pun.

BUKAN backdoor sungguhan — tidak menjalankan shell apa pun ke koneksi yang
masuk, cuma menerima & menutup koneksi. `check.py` HANYA menguji status
LISTEN di port TCP 9999.

Peserta WAJIB mematikan lewat systemd (bukan cuma bunuh proses):
    sudo systemctl disable --now dhc-metrics-agent
"""
import socket

HOST, PORT = "0.0.0.0", 9999


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen(20)
    while True:
        conn, _addr = srv.accept()
        try:
            conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
