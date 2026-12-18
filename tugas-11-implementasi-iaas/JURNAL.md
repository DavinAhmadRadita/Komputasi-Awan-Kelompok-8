# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi
- **Skenario dipilih:** Backup Otomatis Terjadwal (`rsync` + `tar.gz` + `cron` + retensi 7 hari).
- **Alasan:** Merupakan kebutuhan paling nyata pada server Linux perusahaan, memanfaatkan beberapa tool tingkat OS (`cron`, `rsync`, `tar`, `gzip`) sehingga karakteristik IaaS (manajemen OS & utilitas) terlihat jelas.

## Penjelasan Fungsi Tiap Bagian `provision.sh` & Eksperimen Penghapusan Baris

| Bagian `provision.sh` | Fungsi | Dampak Jika Dihapus |
|---|---|---|
| `set -euo pipefail` | Menghentikan script segera jika ada perintah gagal (`-e`), variabel tak terdefinisi (`-u`), atau kegagalan di tengah pipe (`-o pipefail`). | Jika dihapus, kegagalan seperti `rsync` gagal atau direktori tidak ada akan terlewat diam-diam dan script tetap mencetak `"Provisioning selesai"` (silent failure). |
| `mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"` | Memastikan direktori sumber dan tujuan backup tersedia sebelum proses `rsync`. | Jika dihapus, `rsync` dan `tar` gagal dengan error `No such file or directory`. |
| Pembuatan `/opt/provision/run_backup.sh` & `chmod +x` | Memisahkan logika backup agar dapat dipanggil berulang oleh `cron` dan diberi izin eksekusi. | Jika `chmod +x` dihapus, pemanggilan `"$BACKUP_SCRIPT"` gagal dengan `Permission denied`. |
| `crontab /etc/cron.d/company-backup` & `service cron start` | Mendaftarkan jadwal cron dan menyalakan daemon `cron` di dalam container (karena container Docker tidak menjalankan systemd secara default). | Jika `service cron start` dihapus, backup perdana tetap jalan sekali, tetapi backup berkala tiap menit tidak pernah tereksekusi karena daemon cron mati. |
| `tail -f "$LOG_FILE"` | Menjaga proses utama (PID 1) container tetap berjalan sekaligus mengalirkan isi log ke stdout Docker. | Jika dihapus, container langsung berhenti (`Exited (0)`) begitu provisioning selesai, sehingga daemon `cron` ikut mati dan jadwal backup tidak berjalan. |

## Kendala saat build/run
- **Line ending Windows (CRLF):** File `provision.sh` yang dibuat di Windows berpotensi memiliki karakter `\r\n` yang menyebabkan error `/bin/bash^M: bad interpreter` di dalam container Linux. Solusi: menambahkan `RUN sed -i 's/\r$//' provision.sh` di `Dockerfile`.
- **Waktu unduh `apt-get update` Ubuntu 22.04:** Mirror `security.ubuntu.com` sempat lambat saat build pertama (~12 menit untuk 48.6 MB), namun build selesai sukses dan ter-cache oleh Docker untuk build berikutnya.

## Bukti otomasi berjalan
- File bukti lengkap: [`bukti/iaas_backup_log.txt`](./bukti/iaas_backup_log.txt)
- Container ID `252c62939204` (`foodgo-custom-vm:latest`) berhasil menjalankan:
  1. Backup perdana saat startup (`00:58:21`) → `backup-20261218-005821.tar.gz` (248 bytes).
  2. Backup otomatis terjadwal oleh daemon `cron` 1 menit kemudian (`00:59:01`) → `backup-20261218-005901.tar.gz` (248 bytes).
  3. Terverifikasi di `crontab -l`: `* * * * * /opt/provision/run_backup.sh`.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-18 | Antigravity | Brainstorming skenario otomasi IaaS berbasis Ubuntu 22.04 dan struktur perbandingan Docker vs VM serta estimasi AWS EC2 | Menyarankan skenario backup terjadwal dengan `rsync` + `cron`, tips mencegah CRLF di Windows, dan rincian biaya `t3.micro` + EBS | Diimplementasikan pada `Dockerfile`, `provision.sh`, `README.md`, dan `JURNAL.md` Tugas 11 |
