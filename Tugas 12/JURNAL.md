# Jurnal Proses — Tugas 12

## Platform PaaS dipilih
- **Nama platform:** PythonAnywhere (Beginner Free Tier).
- **Alasan:** 100% gratis tanpa memerlukan verifikasi kartu kredit, mendukung Flask langsung lewat WSGI bawaan, serta otomatis menyediakan HTTPS (`https://viinnz.pythonanywhere.com/`).

## Langkah Konfigurasi di Dashboard Platform
1. Mendaftar akun **Beginner** di [pythonanywhere.com](https://www.pythonanywhere.com/).
2. Membuka tab **Web** → klik **Add a new web app** → memilih framework **Flask** dan runtime **Python 3**.
3. Membuka tab **Files** → masuk direktori `/home/viinnz/mysite/` → mengganti isi `flask_app.py` dengan kode aplikasi `app/app.py` (menampilkan nama kelompok, waktu server, dan endpoint `/health`).
4. Kembali ke tab **Web** → klik **Reload `viinnz.pythonanywhere.com`**.
5. Menguji endpoint `/` dan `/health` dari browser, lalu menyimpan screenshot ke [`bukti/live_index.png`](./bukti/live_index.png) dan [`bukti/live_health.png`](./bukti/live_health.png).

## Kendala saat deploy
- **Render meminta verifikasi kartu kredit:** Awalnya sempat mengonfigurasi Web Service di Render (`Root Directory: tugas-12-implementasi-paas/app/`, `Build Command: pip install -r requirements.txt`, `Start Command: gunicorn app:app --bind 0.0.0.0:$PORT`), namun saat klik *Deploy web service*, Render memunculkan dialog *Add Card* (otorisasi verifikasi \$1). Sesuai aturan mata kuliah agar tidak memasukkan kartu pembayaran, kami beralih ke **PythonAnywhere Beginner** yang berhasil deploy langsung tanpa kartu.

## Link aplikasi aktif
- Halaman utama: https://viinnz.pythonanywhere.com/
- Endpoint health check: https://viinnz.pythonanywhere.com/health

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-18 | Antigravity | Brainstorming struktur endpoint Flask `/health`, konfigurasi Gunicorn untuk Render, dan tabel perbandingan Shared Responsibility PaaS vs IaaS | Menyarankan pemakaian `os.environ.get("PORT", 5000)`, command `gunicorn app:app`, dan poin perbandingan kontrol OS pada PaaS vs IaaS | Diimplementasikan pada `app/app.py`, `README.md`, dan `JURNAL.md` Tugas 12 |
