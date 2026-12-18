# Tugas 10 — Arsitektur Cloud yang Skalabel (TicketGo)

## Pembagian Tugas Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Davin Ahmad Radita | 103072400055 | Implementasi `app/app.py`, `nginx/nginx.conf`, & `docker-compose.yml` |
| Nazriel Irham Pratama Putra | 103072400062 | Implementasi `load_test.py` & Eksekusi Load Test Horizontal (3 & 4 Instance) |
| Gevin Shinarsa Pratama | 103072400080 | Simulasi Vertical Scaling, Uji Failover (`stop app2`), & Pengumpulan Bukti |
| Yoga Krisna Puta | 103072400104 | Analisis Perbandingan Scaling, Keterbatasan vs Auto-Scaling, & Jurnal |

---

## Ringkasan Arsitektur

Untuk mengatasi fenomena *thundering herd* pada situs tiket konser **TicketGo**, kami merancang arsitektur *stateless* multi-instance dengan **Nginx** sebagai Reverse Proxy & Load Balancer (algoritma default *Round-Robin* + *passive health check* `max_fails=2 fail_timeout=5s` dan `proxy_next_upstream`):

```
Client (load_test.py: 300 req, 30 concurrent)
            │
            ▼
   Nginx Load Balancer (:8080 -> :80)
     ├──▶ app1:8000 (0.5 CPU, 256 MB)
     ├──▶ app2:8000 (0.5 CPU, 256 MB)
     ├──▶ app3:8000 (0.5 CPU, 256 MB)
     └──▶ app4:8000 (0.5 CPU, 256 MB)  [hasil scale-up manual]
```

### Cara Menjalankan Simulasi

1. **Horizontal Scaling (3–4 instance + Nginx LB):**
   ```bash
   docker compose up --build -d
   docker compose ps
   python load_test.py
   ```
2. **Vertical Scaling (1 instance besar: 2 CPU, 1 GB RAM):**
   ```bash
   docker compose down
   docker compose -f docker-compose.vertical.yml up --build -d
   python load_test.py
   ```
3. **Uji Failover (mematikan 1 instance saat load test berjalan):**
   ```bash
   # Terminal 1
   python load_test.py
   # Terminal 2 (saat load test sedang berjalan)
   docker compose stop app2
   ```

---

## 1. Bukti Distribusi Beban (Load Test Horizontal vs Vertical)

Berikut hasil pengujian aktual (`300 request`, `concurrency 30` menggunakan `load_test.py` ke `http://127.0.0.1:8080/`). Log lengkap & `docker compose ps` tersimpan di folder [`bukti/`](./bukti/):

| Skenario | Jumlah Instance | Distribusi Request | Total Durasi | Throughput | Latensi Rata-rata / P95 | Error |
|---|---|---|---|---|---|---|
| **Horizontal (awal)** | 3 (`app1`–`app3`) | `app1`: 100 (33.3%), `app2`: 100 (33.3%), `app3`: 100 (33.3%) | 1.06 detik | 284.1 req/s | 64.8 ms / 68.3 ms | 0 |
| **Horizontal (scale-up)** | 4 (`app1`–`app4`) | `app1`: 75 (25.0%), `app2`: 75 (25.0%), `app3`: 75 (25.0%), `app4`: 75 (25.0%) | 1.74 detik *(cold)* / 1.06 detik *(warm)* | 172.7–282.1 req/s | 64.4–79.8 ms / 71.0–78.1 ms | 0 |
| **Failover (`kill app2`)** | 3 (`app2` dimatikan) | `app1`: 100 (33.3%), `app3`: 100 (33.3%), `ERROR`: 100 (33.3%) | 20.81 detik | 14.4 req/s | 68.2 ms / 74.2 ms | 100 *(timeout ke `app2`)* |
| **Vertical (pembanding)** | 1 (`2 CPU, 1 GB`) | `app-vertical-1`: 300 (100.0%) | 1.59 detik | 189.0 req/s | 92.1 ms / 81.9 ms | 0 |

---

## 2. Perbandingan Horizontal Scaling vs Vertical Scaling untuk TicketGo

| Dimensi | Horizontal Scaling (3–4 Instance Kecil + LB) | Vertical Scaling (1 Instance Besar) |
|---|---|---|
| **Ketahanan terhadap *Thundering Herd*** | Lebih tangguh: koneksi TCP, antrean socket, dan beban komputasi dibagi rata ke banyak proses/instance independen. | Rawan bottleneck tunggal: walau CPU/RAM besar, satu proses aplikasi tetap memiliki batas *file descriptor*, *listen backlog*, dan Python GIL. |
| **Fault Tolerance (Ketersediaan)** | Tinggi: jika `app2` crash atau dihentikan (`docker compose stop app2`), Nginx otomatis mengalihkan trafik ke `app1`, `app3`, `app4` lewat `proxy_next_upstream`. | Rendah (**Single Point of Failure**): jika 1 instance ini crash atau perlu restart, seluruh layanan TicketGo mati total. |
| **Batas Skalabilitas** | Praktis tidak terbatas secara teoritis (*scale-out* dengan menambah node baru). | Terbatas oleh batas maksimum perangkat keras satu mesin fisik (*hard ceiling*) dan biaya eksponensial pada spesifikasi ekstrem. |
| **Kompleksitas** | Membutuhkan Load Balancer dan desain aplikasi *stateless* (session tidak disimpan di memori lokal instance). | Lebih sederhana di awal karena tidak perlu Load Balancer atau sinkronisasi state antar node. |

**Kesimpulan untuk TicketGo:** Untuk lonjakan 1 juta pengguna dalam 1 menit saat penjualan tiket konser, **Horizontal Scaling** jauh lebih tepat dan tangguh dibanding Vertical Scaling karena menghilangkan *Single Point of Failure*, memecah bottleneck koneksi per proses, dan memungkinkan penambahan kapasitas paralel secara elastis.

---

## 3. Keterbatasan Simulasi Lokal vs Auto-Scaling Cloud Nyata

Pada simulasi Docker Compose ini, penambahan kapasitas dari 3 instance menjadi 4 instance (`app4`) masih dilakukan **secara manual** (mengedit `docker-compose.yml` & `nginx.conf`, lalu me-restart layanan). Di layanan cloud sungguhan seperti **AWS Auto Scaling Group (ASG)** atau **Kubernetes HPA**, proses *scale-out* dan *scale-in* berjalan otomatis tanpa intervensi manusia.

Agar simulasi manual ini dapat berubah menjadi **auto-scaling otomatis**, dibutuhkan komponen tambahan berikut:
1. **Metric Collector / Monitoring** (mis. Prometheus / AWS CloudWatch): mengumpulkan metrik real-time seperti utilisasi CPU, memori, panjang antrean request, dan *request rate* per detik.
2. **Auto-Scaler Controller & Scaling Policy**: mengevaluasi aturan ambang batas (*threshold*), misalnya *"jika rata-rata CPU > 70% selama 1 menit, tambah +2 instance; jika < 30% selama 5 menit, kurangi -1 instance"* lengkap dengan *cooldown period* agar tidak terjadi *flapping*.
3. **Orchestrator / Compute Provisioner** (mis. Kubernetes / AWS EC2 ASG): mengeksekusi pembuatan atau penghentian container/VM secara terprogram dari *image/AMI* standar.
4. **Dynamic Service Discovery & Active Health Check**: mendaftarkan IP instance baru secara otomatis ke Load Balancer setelah lolos probe `/health`, serta mencabut instance yang tidak sehat atau sedang dimatikan (*connection draining*) tanpa memutus transaksi pengguna yang sedang berjalan.
