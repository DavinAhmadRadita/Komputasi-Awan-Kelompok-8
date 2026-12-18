# Tugas 12 — Implementasi PaaS (FoodGo Flask App)

## Pembagian Tugas Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Davin Ahmad Radita | 103072400055 | Pengembangan `app/app.py` (Flask `/` & `/health`) & Konfigurasi Gunicorn |
| Nazriel Irham Pratama Putra | 103072400062 | Deployment ke Platform PaaS (PythonAnywhere) & Bukti Screenshot Live |
| Gevin Shinarsa Pratama | 103072400080 | Analisis Tabel Shared Responsibility (PaaS vs IaaS) |
| Yoga Krisna Puta | 103072400104 | Analisis Kasus Library OS Khusus & Penyusunan Jurnal |

---

## 1. Link Aplikasi Aktif & Bukti

- **Platform PaaS:** PythonAnywhere (Beginner Free Tier — 100% gratis tanpa kartu kredit)
- **URL Aplikasi Aktif:** https://viinnz.pythonanywhere.com/
- **Endpoint Health Check:** https://viinnz.pythonanywhere.com/health
- **Screenshot aplikasi live:** lihat folder [`bukti/`](./bukti/)

### Bukti Tampilan Aplikasi Live

**Halaman Utama (`/`):**

![Halaman Utama FoodGo PaaS](./bukti/live_index.png)

**Endpoint Health Check (`/health`):**

![Endpoint Health Check](./bukti/live_health.png)

### Konfigurasi Deploy di PythonAnywhere
- **Framework:** Flask (Python 3)
- **WSGI Entry Point:** `/home/viinnz/mysite/flask_app.py` (objek `app`)
- **HTTPS:** Disediakan otomatis oleh PythonAnywhere (`https://viinnz.pythonanywhere.com/`)

---

## 2. Perbandingan Tanggung Jawab: Pengguna vs Platform PaaS (Shared Responsibility)

Berbeda dengan **Tugas 11 (IaaS)** di mana kita harus memilih OS Ubuntu, menginstal paket lewat `apt`, mengatur daemon `cron`, dan mengelola konfigurasi server sendiri, pada **PaaS** sebagian besar lapisan infrastruktur dan runtime diambil alih oleh penyedia platform:

| Aspek / Lapisan | Tanggung Jawab Pengguna (Developer FoodGo) | Tanggung Jawab Platform PaaS (Render / PythonAnywhere) |
|---|---|---|
| **Kode Aplikasi & Endpoint** (`app.py`, `/` dan `/health`) | **Ya** — menulis logika aplikasi, routing, dan validasi input. | Tidak |
| **Dependensi Aplikasi** (`requirements.txt`) | **Ya** — menentukan versi Flask & Gunicorn yang dibutuhkan. | Menyediakan proses build otomatis (`pip install`). |
| **Environment Variables & Rahasia** (`NAMA_KELOMPOK`, API key) | **Ya** — mengonfigurasi nilai variabel di dashboard PaaS. | Menyimpan & menyuntikkan variabel secara aman saat runtime. |
| **Runtime Python & Web Server Edge / Reverse Proxy** | Menentukan start command (`gunicorn app:app`). | **Ya** — menyediakan runtime Python, reverse proxy, dan binding `$PORT`. |
| **Sertifikat TLS / HTTPS Otomatis** | Tidak perlu konfigurasi manual. | **Ya** — provisioning & perpanjangan sertifikat HTTPS otomatis. |
| **Sistem Operasi & Security Patching** | Tidak perlu mengurus OS. | **Ya** — pembaruan kernel, patch keamanan OS, dan isolasi container. |
| **Infrastruktur Fisik, Jaringan & Availability** | Tidak | **Ya** — data center, daya, hardware, dan pemulihan node gagal. |

---

## 3. Kapan IaaS / Kontainer Kustom (Tugas 11) Lebih Tepat Dibanding PaaS?

Meskipun PaaS mempercepat pengembangan karena developer cukup fokus pada kode Python, PaaS memiliki batasan kontrol pada lapisan sistem operasi.

**Apa yang terjadi jika aplikasi butuh library sistem operasi khusus (mis. driver perangkat keras/GPU khusus, paket `apt` non-standar, daemon latar belakang kustom seperti `cron` atau modul kernel)?**
- Pada PaaS standar (seperti PythonAnywhere Beginner atau buildpack Python biasa), pengguna **tidak memiliki akses `root` (`sudo`)** untuk menginstal paket OS sembarangan, mengubah konfigurasi kernel, atau menjalankan daemon sistem kustom. Akibatnya, proses build akan gagal atau fitur tidak bisa dijalankan.

**Kapan IaaS / Kontainer Kustom (Tugas 11) lebih tepat dipilih:**
1. Aplikasi membutuhkan **library native tingkat OS / driver khusus** (misalnya driver printer/perangkat IoT, CUDA versi spesifik, atau ekstensi C/C++ sistem yang tidak tersedia di runtime PaaS).
2. Dibutuhkan **kontrol jaringan dan keamanan tingkat rendah** (VPN privat, aturan firewall/iptables kustom, atau kepatuhan residensi data ketat seperti pada Tugas 9).
3. Beban kerja bersifat **non-web atau long-running OS automation** (misalnya server backup berbasis `rsync` + `cron` seperti di Tugas 11) di mana model HTTP request-response milik PaaS free-tier (yang otomatis *sleep* saat idle) tidak cocok.
