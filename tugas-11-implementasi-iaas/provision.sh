#!/bin/bash
# Tugas 11 - Script Otomasi Perusahaan (IaaS User-Data Simulation)
# Skenario: Backup Otomatis Terjadwal (rsync + tar.gz + cron + retensi)

set -euo pipefail

LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/data/aplikasi"
BACKUP_DIR="/data/backup"
BACKUP_SCRIPT="/opt/provision/run_backup.sh"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [$(hostname)] - $1" | tee -a "$LOG_FILE"
}

log "Provisioning dimulai - simulasi VM Linux kustom baru menyala"

# 1. Siapkan direktori data & backup
mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"

# Buat data sampel jika direktori sumber masih kosong (untuk simulasi)
if [ -z "$(ls -A "$SOURCE_DIR")" ]; then
    echo "order_id,customer,total" > "$SOURCE_DIR/transaksi.csv"
    echo "ORD-001,Budi,75000" >> "$SOURCE_DIR/transaksi.csv"
    echo "ORD-002,Siti,120000" >> "$SOURCE_DIR/transaksi.csv"
    echo "app_env=production" > "$SOURCE_DIR/config.ini"
    log "Data sampel perusahaan dibuat di $SOURCE_DIR"
fi

# 2. Buat script backup terpisah agar bisa dipanggil cron secara berkala
cat << 'EOF' > "$BACKUP_SCRIPT"
#!/bin/bash
set -euo pipefail

LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/data/aplikasi"
BACKUP_DIR="/data/backup"
TIMESTAMP="$(date '+%Y%m%d-%H%M%S')"
STAGE_DIR="$BACKUP_DIR/staging-$TIMESTAMP"
ARCHIVE_FILE="$BACKUP_DIR/backup-$TIMESTAMP.tar.gz"

mkdir -p "$STAGE_DIR"
rsync -a "$SOURCE_DIR/" "$STAGE_DIR/"
tar -czf "$ARCHIVE_FILE" -C "$STAGE_DIR" .
rm -rf "$STAGE_DIR"

# Retensi: hapus arsip backup yang lebih tua dari 7 hari
find "$BACKUP_DIR" -maxdepth 1 -name "backup-*.tar.gz" -mtime +7 -delete

SIZE="$(du -h "$ARCHIVE_FILE" | cut -f1)"
echo "$(date '+%Y-%m-%d %H:%M:%S') [$(hostname)] - Backup sukses: $ARCHIVE_FILE ($SIZE)" >> "$LOG_FILE"
EOF

chmod +x "$BACKUP_SCRIPT"
log "Script backup dibuat di $BACKUP_SCRIPT"

# 3. Jalankan backup awal segera saat VM menyala
"$BACKUP_SCRIPT"

# 4. Daftarkan jadwal cron (setiap 1 menit untuk demonstrasi; di produksi gunakan 0 2 * * *)
CRON_JOB="* * * * * $BACKUP_SCRIPT"
echo "$CRON_JOB" > /etc/cron.d/company-backup
chmod 0644 /etc/cron.d/company-backup
crontab /etc/cron.d/company-backup

# 5. Aktifkan daemon cron
service cron start
log "Daemon cron aktif dengan jadwal: $CRON_JOB"
log "Provisioning selesai - memantau log backup di $LOG_FILE"

# Jaga container tetap hidup sekaligus menampilkan log secara real-time
tail -f "$LOG_FILE"
