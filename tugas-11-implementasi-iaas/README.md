# Tugas 11 — Implementasi IaaS (Simulasi VM Linux Kustom)

## Pembagian Tugas Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Davin Ahmad Radita | 103072400055 | Pembuatan `Dockerfile` (Ubuntu 22.04) & `provision.sh` |
| Nazriel Irham Pratama Putra | 103072400062 | Pengujian Container, Verifikasi Cron Backup & Pengumpulan Bukti |
| Gevin Shinarsa Pratama | 103072400080 | Analisis Model IaaS & Perbedaan Docker Container vs VM |
| Yoga Krisna Puta | 103072400104 | Estimasi Biaya AWS EC2 & Dokumentasi Jurnal |

---

## Skenario Otomasi yang Dipilih

Kelompok kami memilih skenario **Backup Otomatis Terjadwal dengan Retensi**:
- Saat "VM" (container Ubuntu 22.04) pertama kali menyala, `provision.sh` bertindak seperti *user-data script* di AWS EC2: menyiapkan direktori `/data/aplikasi` dan `/data/backup`, membuat script `/opt/provision/run_backup.sh` berbasis `rsync` + `tar.gz`, menjalankan backup perdana, lalu mendaftarkan jadwal otomatis ke `cron` (setiap 1 menit untuk demo pengujian; di produksi diubah menjadi `0 2 * * *` setiap pukul 02.00) beserta pembersihan otomatis arsip backup yang berusia lebih dari 7 hari.

### Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm --name custom-vm-demo foodgo-custom-vm
```

Untuk memeriksa file arsip backup yang terbentuk di terminal lain:
```bash
docker exec custom-vm-demo ls -lh /data/backup
docker exec custom-vm-demo cat /opt/provision/provision.log
```

---

## 1. Mengapa Skenario Ini Termasuk IaaS (Bukan PaaS/SaaS)?

Pada model **Infrastructure as a Service (IaaS)**, penyedia cloud hanya mengelola lapisan bawah (perangkat keras fisik, jaringan dasar, penyimpanan fisik, dan hypervisor/virtualisasi), sementara **pengguna bertanggung jawab penuh atas sistem operasi (OS) ke atas**.

Dalam implementasi ini:
- Kita sendiri yang memilih sistem operasi (`ubuntu:22.04`).
- Kita sendiri yang memperbarui repositori paket (`apt-get update`) dan menginstal utilitas tingkat OS (`cron`, `rsync`, `curl`, `tar`, `gzip`).
- Kita sendiri yang mengatur daemon sistem (`service cron start`), hak akses file (`chmod`), penjadwalan sistem (`crontab`), struktur direktori `/data/...`, serta script otomasi Bash (`provision.sh`).

Sebaliknya, pada **PaaS**, kita tidak akan memiliki akses untuk menginstal paket `apt` sesuka hati atau mengonfigurasi daemon `cron` OS secara manual; dan pada **SaaS**, kita hanya memakai fitur backup jadi lewat antarmuka web tanpa menyentuh OS maupun script sama sekali.

---

## 2. Perbedaan Docker Container vs VM Sungguhan & Keterbatasan Simulasi

| Aspek | Docker Container (Simulasi Lokal) | Virtual Machine (IaaS Cloud / Hypervisor) |
|---|---|---|
| **Isolasi Kernel** | **Berbagi kernel OS host** (isolasi berbasis Linux *namespaces* & *cgroups*). | **Memiliki kernel OS sendiri** yang terisolasi penuh oleh hypervisor (KVM, Nitro, Hyper-V). |
| **Overhead Resource** | Sangat ringan (MB RAM, boot dalam milidetik–detik). | Lebih berat (ratusan MB–GB RAM per OS guest, boot puluhan detik). |
| **Keamanan Multi-Tenant** | Kerentanan kernel host berpotensi berdampak lintas container. | Isolasi lebih kuat karena batas virtualisasi perangkat keras/hypervisor. |
| **Use Case Ideal** | Microservices, CI/CD, otomasi ringan, lingkungan dev/prod konsisten. | Beban kerja regulasi ketat, OS guest berbeda dari host, kebutuhan kernel kustom. |

### Kapan Simulasi Docker Tidak Cukup Merepresentasikan IaaS Asli?
1. **Kebutuhan Kernel Kustom / Modul Kernel:** Jika perusahaan perlu memuat modul kernel khusus (misalnya *custom filesystem*, konfigurasi *iptables/eBPF* tingkat kernel, atau *kernel tuning* `sysctl` tertentu), container tidak bisa mengganti kernel host.
2. **Perbedaan OS Guest vs Host:** Container Linux tidak dapat menjalankan aplikasi native Windows Server (atau kernel BSD) tanpa lapisan VM perantara.
3. **Isolasi Keamanan Keras (Hard Multi-Tenancy):** Untuk lingkungan yang menuntut isolasi memori dan perangkat keras penuh antar penyewa, VM IaaS sungguhan tetap dibutuhkan.

---

## 3. Estimasi Kasar Biaya di Cloud Nyata (AWS EC2)

Jika script otomasi backup perusahaan ini di-deploy ke VM cloud sungguhan di **AWS EC2 (Region `ap-southeast-3` / Jakarta)**:

- **Spesifikasi yang dibutuhkan:** 1 instance **`t3.micro`** (2 vCPU burstable, 1 GB RAM) — cukup untuk menjalankan Ubuntu Server 22.04, `cron`, `rsync`, dan kompresi arsip ringan.
- **Selama AWS Free Tier (12 bulan pertama):** Gratis hingga **750 jam/bulan** untuk instance eligible (`t2.micro`/`t3.micro`) + **30 GB EBS storage** (selama hanya menjalankan 1 VM nonstop ~730 jam/bulan).
- **Estimasi biaya setelah keluar dari Free Tier (On-Demand, 24/7 ≈ 730 jam/bulan):**
  - Komputasi `t3.micro` (~\$0.0132/jam × 730 jam): **~\$9.64 / bulan**
  - Penyimpanan EBS `gp3` 20 GB (~\$0.096/GB): **~\$1.92 / bulan**
  - Data transfer keluar internet (jika ada download backup ke luar AWS, >100 GB): variabel (~\$0.09–\$0.12/GB)
  - **Total estimasi rutin:** sekitar **\$11.5 – \$13 / bulan** (sekitar Rp185.000 – Rp210.000/bulan), dan dapat ditekan lagi hingga ~40% menggunakan *Savings Plan / Reserved Instance* atau dimatikan di luar jam kerja (*scheduled stop/start*).

---

## Bukti Eksekusi

Lihat folder [`bukti/`](./bukti/) untuk log/screenshot hasil `docker build`, eksekusi `provision.sh`, serta daftar arsip `backup-*.tar.gz` yang terbentuk otomatis oleh `cron`.
