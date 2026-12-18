# Jurnal Proses — Tugas 9

## Diskusi deployment model
- Opsi yang dipertimbangkan: Public Cloud murni, Private Cloud murni, Community Cloud, dan Hybrid Cloud.
- Kenapa akhirnya memilih **Hybrid Cloud** (Private Cloud PDN untuk data inti + Public/Edge untuk penyerapan trafik & portal non-sensitif):
  - Public Cloud murni ditolak karena melanggar syarat kendali penuh negara atas data biometrik & NIK (UU PDP).
  - Private Cloud murni aman, tetapi kurang elastis dan boros CAPEX jika harus menampung lonjakan ekstrem musiman (pemilu/PPDB) secara statis.
  - Hybrid Cloud memungkinkan isolasi penuh data sensitif di Private Cloud sambil tetap mendapatkan elastisitas dan perlindungan DDoS/WAF di lapisan terluar.

## Diskusi service model per komponen
- Memecah sistem kependudukan menjadi beberapa komponen agar service model tidak dipukul rata:
  - **Database inti & biometrik → IaaS (Private Cloud):** butuh kontrol penuh OS, enkripsi HSM, dan jaringan.
  - **API Gateway & layanan verifikasi KYC → PaaS:** fokus pada logika validasi dan scaling cepat saat lonjakan tanpa manajemen OS manual.
  - **WAF/CDN portal publik & helpdesk instansi → SaaS/Managed:** tidak menyimpan PII/biometrik mentah, mempercepat operasional.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-18 | Antigravity | Brainstorming pemetaan 5 karakteristik NIST SP 800-145 dan kerangka analisis Hybrid Cloud untuk studi kasus data kependudukan | Menyarankan pemisahan zona inti (Private/IaaS) vs zona tepi (Public/Edge), serta contoh risiko spesifik UU PDP & skenario tandingan instansi daerah | Disusun ulang menjadi analisis terstruktur di `README.md` sesuai rubrik Tugas 9 |
