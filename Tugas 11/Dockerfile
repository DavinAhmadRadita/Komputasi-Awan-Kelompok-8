# Simulasi "VM Linux kustom" - pakai base image OS penuh (Ubuntu 22.04),
# BUKAN slim/alpine, supaya mendekati pengalaman provisioning VM.
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Install tool yang dibutuhkan script otomasi backup & monitoring
RUN apt-get update && \
    apt-get install -y cron rsync curl tar gzip && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .
# Bersihkan CRLF (Windows line ending) agar script berjalan mulus di Linux
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

# Jalankan provision.sh saat container start (simulasi user-data script di EC2)
ENTRYPOINT ["./provision.sh"]
