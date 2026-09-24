# Disclaimer / Batasan Penggunaan

## English

BlueForge is an **educational defensive security competition platform** designed
for training environments only. Its provisioning script (`image/build/provision.sh`)
deliberately introduces security vulnerabilities into an Ubuntu VM — SSH root
login enabled, firewall disabled, rogue accounts, SUID backdoors, and similar —
so that participants can practice hardening them.

**Authorized environments only.** VMs provisioned with `provision.sh` must run
exclusively on an **isolated competition network** (VMware host-only / air-gapped).
They must never be exposed to the public internet or any production network.

**Your responsibilities as an operator:**
- Securing all infrastructure you deploy: Supabase project, Vercel deployment,
  `AGENT_HMAC_SECRET`, `ADMIN_PASSWORD`, and any other credentials.
- Ensuring the deliberately-vulnerable VMs do not reach external networks.
- Never applying the intentional vulnerabilities to any system outside a
  controlled training environment.

This software is provided **"as is"** without warranty of any kind (MIT License).
If you discover a vulnerability in the platform itself — not one intentionally
planted for the exercise — report it via [SECURITY.md](SECURITY.md), not as a
public issue.

---

## Bahasa Indonesia

BlueForge adalah **platform kompetisi keamanan defensif untuk keperluan
edukatif** di lingkungan pelatihan terkontrol. Script provisioning
(`image/build/provision.sh`) dengan sengaja menanam celah keamanan ke VM Ubuntu
(SSH root login aktif, firewall mati, akun rogue, SUID backdoor, dll.) agar
peserta dapat berlatih *hardening*.

**Hanya untuk lingkungan terotorisasi.** VM yang di-provision dengan
`provision.sh` **hanya boleh berjalan di jaringan lomba yang terisolasi**
(VMware host-only / air-gapped) dan **tidak boleh diekspos ke internet publik**
atau jaringan produksi manapun.

**Tanggung jawab operator:**
- Mengamankan semua infrastruktur yang dijalankan: project Supabase, deployment
  Vercel, `AGENT_HMAC_SECRET`, `ADMIN_PASSWORD`, dan kredensial lainnya.
- Memastikan VM yang sengaja dibuat rentan tidak memiliki akses ke jaringan
  eksternal.
- Tidak menerapkan celah yang sama pada sistem yang menyimpan data nyata atau
  digunakan oleh orang lain tanpa izin eksplisit.

Proyek ini disediakan **"apa adanya"** tanpa jaminan apapun (lihat MIT License).
Bila menemukan celah pada platform itu sendiri (bukan celah yang memang sengaja
ditanam untuk latihan), laporkan lewat [SECURITY.md](SECURITY.md) — bukan
melalui issue publik.
