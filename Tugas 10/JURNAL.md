# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- Mengisi `INSTANCE_ID` dan response pada `app/app.py`.
- Mengonfigurasi `upstream app_backend` di `nginx/nginx.conf` dengan `max_fails=2 fail_timeout=5s` serta `proxy_next_upstream error timeout http_502 http_503 http_504;`.
- Kendala nyata yang ditemui & solusinya:
  1. **UTF-8 BOM di Windows PowerShell:** sempat mengedit `nginx.conf` lewat PowerShell `Set-Content -Encoding utf8` yang menyisipkan BOM sehingga Nginx gagal start dengan error `unknown directive "worker_processes" in /etc/nginx/nginx.conf:1`. Solusi: menulis ulang `nginx.conf` dengan UTF-8 tanpa BOM (`encoding='utf-8'`, `newline='\n'`).
  2. **Resolusi `localhost` IPv6 di Windows:** `urllib.request` sempat menunggu fallback `::1` ke `127.0.0.1`, sehingga `TARGET_URL` default diarahkan ke `http://127.0.0.1:8080/`.

## Hasil Load Test Horizontal (3 instance)
- File bukti: [`bukti/load_test_horizontal_3.txt`](./bukti/load_test_horizontal_3.txt)
- Durasi: **1.06 detik** (**284.1 req/s**), Sukses: **300**, Error: **0**, Latensi rata-rata: **64.8 ms**, P95: **68.3 ms**.
- Distribusi: `app1`: **100** (33.3%), `app2`: **100** (33.3%), `app3`: **100** (33.3%) — terbagi rata sempurna oleh Round-Robin Nginx.

## Hasil Setelah Scale-up (4 instance)
- Menambahkan service `app4` di `docker-compose.yml` dan `server app4:8000` di `nginx/nginx.conf`.
- File bukti: [`bukti/load_test_horizontal_4.txt`](./bukti/load_test_horizontal_4.txt) dan [`bukti/docker_compose_ps.txt`](./bukti/docker_compose_ps.txt)
- Durasi: **1.74 detik** (**172.7 req/s**) saat run pertama dan **1.06 detik** (**282.1 req/s**) saat warm, Sukses: **300**, Error: **0**, Latensi rata-rata: **64.4–79.8 ms**, P95: **71.0–78.1 ms**.
- Distribusi: `app1`: **75** (25.0%), `app2`: **75** (25.0%), `app3`: **75** (25.0%), `app4`: **75** (25.0%).

## Hasil Eksperimen Mematikan 1 Instance Saat Load Test Berjalan
- Skenario: menjalankan `load_test.py` lalu mengeksekusi `docker compose kill app2` saat pengujian berjalan.
- File bukti: [`bukti/load_test_failover_stop_app2.txt`](./bukti/load_test_failover_stop_app2.txt)
- Hasil aktual: **200 request sukses** (`app1`: 100, `app3`: 100, latensi rata-rata 68.2 ms) dan **100 request ERROR** (timeout 5 detik di klien).
- Analisis penyebab: saat `app2` dimatikan paksa di jaringan bridge Docker, paket TCP ke IP lama `app2` mengalami timeout karena `proxy_connect_timeout` default Nginx (60s) lebih lama dari timeout klien `load_test.py` (5s). Meskipun demikian, sistem tetap mempertahankan ketersediaan layanan untuk `app1` dan `app3` (tidak mati total seperti pada single instance). Di produksi, mitigasi tambahannya adalah memperkecil `proxy_connect_timeout 2s;` dan menerapkan *active health check*.

## Hasil Vertical Scaling (1 instance besar)
- Menggunakan `docker-compose.vertical.yml` (`cpus: "2.0"`, `memory: 1G`).
- File bukti: [`bukti/load_test_vertical_1.txt`](./bukti/load_test_vertical_1.txt)
- Durasi: **1.59 detik** (**189.0 req/s**), Sukses: **300**, Error: **0**, Latensi rata-rata: **92.1 ms**, P95: **81.9 ms** (`app-vertical-1`: 300 request / 100.0%).
- Perbandingan: dibanding Horizontal 3 instance (1.06 detik, 284.1 req/s, latensi rata-rata 64.8 ms), Vertical Scaling 1 instance tetap memiliki throughput lebih rendah (~33% lebih lambat) dan latensi rata-rata lebih tinggi (+42%) karena seluruh 30 koneksi konkuren ditangani satu proses Python tunggal, serta tetap menjadi *Single Point of Failure*.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-18 | Antigravity | Brainstorming konfigurasi Nginx upstream failover, pembatasan concurrency dengan Semaphore, dan komponen auto-scaling cloud | Menyarankan penggunaan `proxy_next_upstream`, `threading.Semaphore`, dan pembandingan metrik throughput/P95 horizontal vs vertical | Diimplementasikan ke `app/app.py`, `nginx/nginx.conf`, `docker-compose.yml`, `load_test.py`, dan dokumentasi Tugas 10 |
