# Tugas 9 — Cloud Delivery & Deployment Model: Sistem Data Kependudukan

## Pembagian Tugas Kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Davin Ahmad Radita | 103072400055 | Analisis Deployment Model (NIST SP 800-145) & Skenario Tandingan |
| Nazriel Irham Pratama Putra | 103072400062 | Analisis Service Model per Komponen (IaaS/PaaS/SaaS) |
| Gevin Shinarsa Pratama | 103072400080 | Analisis Risiko Spesifik UU PDP & Mitigasi |
| Yoga Krisna Puta | 103072400104 | Perbandingan dengan Alternatif yang Ditolak & Penyusunan Jurnal |

---

## Ringkasan Studi Kasus

Pemerintah merancang **Sistem Data Kependudukan Nasional** yang menyimpan data sensitif (nama, NIK, alamat, dan biometrik seperti sidik jari serta foto wajah) yang tunduk pada **UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)** dan aturan penyelenggaraan sistem elektronik lingkup publik. Sistem ini harus melayani ribuan instansi (Dukcapil daerah, kepolisian, perbankan untuk verifikasi KYC) dengan pola trafik yang sangat fluktuatif (lonjakan tajam saat pemilu, pendaftaran sekolah/PPDB, dan penyaluran bansos), sehingga membutuhkan **skalabilitas tinggi** tanpa kehilangan **kendali penuh negara** atas data inti.

---

## 1. Rekomendasi Deployment Model: Hybrid Cloud

Model deployment yang paling tepat adalah **Hybrid Cloud** yang memadukan:
- **Private Cloud (Pusat Data Nasional / PDN)** sebagai zona inti (*core zone*) yang menyimpan seluruh database kependudukan, data biometrik, dan mesin pencocokan identitas di bawah kendali fisik dan hukum penuh pemerintah.
- **Public Cloud / Cloud Edge Layer** khusus untuk lapisan terluar (*stateless front-end*, CDN, WAF/DDoS protection, dan portal informasi publik non-sensitif) yang menyerap lonjakan trafik musiman sebelum diteruskan ke zona inti melalui koneksi privat terenkripsi.

### Justifikasi Berdasarkan 5 Karakteristik Esensial NIST SP 800-145

| Karakteristik NIST | Relevansi dengan Sistem Data Kependudukan |
|---|---|
| **On-Demand Self-Service** | Tim TI instansi (misalnya saat persiapan pemilu atau PPDB) dapat melakukan provisioning kapasitas komputasi tambahan pada layanan verifikasi secara otomatis tanpa proses pengadaan server fisik yang memakan waktu berbulan-bulan. |
| **Broad Network Access** | Ribuan instansi di seluruh Indonesia (Dukcapil kabupaten/kota, kepolisian, bank KYC) dapat mengakses API verifikasi secara terstandar melalui jaringan privat pemerintah/HTTPS dari berbagai perangkat dan lokasi geografis. |
| **Resource Pooling** | Di dalam Private Cloud pemerintah (PDN), sumber daya komputasi dan penyimpanan dikonsolidasikan untuk melayani berbagai kementerian/lembaga secara multi-tenant yang terisolasi ketat, sehingga lebih efisien dibanding tiap daerah membangun data center sendiri. |
| **Rapid Elasticity** | Ketika terjadi lonjakan trafik saat pemilu atau PPDB, lapisan publik/edge dan node stateless verifikasi dapat melakukan *scale-out* dalam hitungan menit untuk menahan *traffic spike*, lalu *scale-in* kembali setelah puncak acara selesai agar biaya tetap terkendali. |
| **Measured Service** | Setiap instansi pengguna (terutama pihak ketiga seperti bank untuk verifikasi KYC) dapat diukur kuota dan jumlah hit API-nya secara transparan untuk keperluan audit akses, *rate-limiting*, dan alokasi beban biaya operasional. |

---

## 2. Rekomendasi Service Model per Komponen

Karena setiap komponen sistem kependudukan memiliki tingkat sensitivitas dan kebutuhan operasional yang berbeda, pendekatan **multi-service model** lebih tepat daripada memaksakan satu model saja:

| Komponen Sistem | Service Model | Lokasi Deployment | Alasan Pemilihan |
|---|---|---|---|
| **Database Inti Kependudukan & Biometrik** (NIK, KK, sidik jari, iris) | **IaaS** | Private Cloud (PDN) | Membutuhkan kontrol penuh atas sistem operasi, konfigurasi jaringan terisolasi, *Hardware Security Module* (HSM), enkripsi *at-rest*, dan kepatuhan ketat residensi data UU PDP. |
| **API Verifikasi Identitas / KYC & Gateway Instansi** | **PaaS** | Private Cloud / Hybrid Zone | Komponen ini *stateless* dan paling sering mengalami lonjakan trafik (pemilu/PPDB/bank). Dengan PaaS, tim pengembang pemerintah fokus pada logika validasi, *rate limiting*, dan *auto-scaling* tanpa dibebani patching OS dan runtime manual. |
| **Lapisan Pertahanan Tepi (WAF, Anti-DDoS, CDN Portal Informasi)** | **SaaS / Managed Service** | Public Cloud Edge | Tidak menyimpan data pribadi/biometrik mentah; bertugas menyaring serangan DDoS dan menyajikan halaman statis (panduan layanan, pengumuman) agar beban tidak menembus Private Cloud. |
| **Sistem Helpdesk, Ticketing & Dokumentasi Developer Instansi** | **SaaS** | Public / Community Cloud | Mendukung koordinasi teknis ribuan admin instansi (Dukcapil/bank) dengan cepat tanpa perlu membangun aplikasi manajemen tiket dari nol, selama tidak ada data NIK/biometrik yang diunggah ke tiket. |

---

## 3. Analisis Risiko Spesifik & Mitigasi

### Risiko 1: Kebocoran Data Pribadi / Biometrik di Batas Private–Public (Pelanggaran UU PDP)
- **Deskripsi:** Pada arsitektur Hybrid Cloud, kesalahan konfigurasi (seperti *caching* payload respons API di lapisan Public Edge atau logging NIK mentah di gateway publik) dapat menyebabkan data sensitif warga negara tersimpan di infrastruktur yang tidak dikendalikan penuh oleh negara.
- **Mitigasi:**
  1. Terapkan prinsip **Zero Sensitive Data at Rest** pada lapisan Public/Edge — lapisan publik hanya meneruskan permintaan secara *stateless* dan menonaktifkan *body caching* untuk seluruh endpoint API kependudukan.
  2. Terapkan **data minimization / tokenisasi**: endpoint verifikasi KYC perbankan hanya mengembalikan respons boolean (`MATCH` / `NOT_MATCH`) beserta skor kecocokan, bukan mengembalikan data biometrik atau salinan KTP mentah.
  3. Gunakan enkripsi *end-to-end* (mTLS + VPN IPsec / jalur *Dedicated Private Interconnect*) antara zona edge dan Private Cloud PDN.

### Risiko 2: Bottleneck Jalur Interkoneksi & Inkonsistensi Data Saat Lonjakan Pemilu/PPDB
- **Deskripsi:** Pemisahan zona publik dan privat membuat jalur komunikasi antar-cloud menjadi titik rawan latensi tinggi atau *congestion* saat jutaan permintaan verifikasi masuk bersamaan. Selain itu, jika ada pembaruan alamat/status penduduk baru di Dukcapil daerah, replika baca yang terlambat tersinkronisasi bisa menghasilkan penolakan verifikasi yang salah.
- **Mitigasi:**
  1. Sediakan **jalur interkoneksi privat redundan** (multi-provider) dengan kapasitas terukur dan mekanisme *queueing* serta *circuit breaker* per kategori instansi (prioritas lebih tinggi untuk layanan vital seperti Dukcapil/pemilu dibanding batch KYC komersial).
  2. Tempatkan *read-replica* database tetap di dalam **Private Cloud** dengan mekanisme replikasi sinkron/semi-sinkron untuk data kritis, dan terapkan *rate-limiting* ketat per API key instansi.

### Risiko 3: Penyalahgunaan Hak Akses oleh Ribuan Instansi Pengguna
- **Deskripsi:** Dengan ribuan instansi (Dukcapil daerah, kepolisian, bank) mengakses sistem, kebocoran satu kredensial instansi dapat dimanfaatkan untuk melakukan *scraping* massal data NIK warga.
- **Mitigasi:** Terapkan autentikasi **mTLS + OAuth2/JWT** per instansi, kebijakan **RBAC & Least Privilege** (bank hanya bisa akses endpoint verifikasi, tidak bisa mengubah data), deteksi anomali query massal, serta **audit log immutable** yang mencatat siapa mengakses NIK siapa dan kapan.

---

## 4. Perbandingan dengan Alternatif yang Ditolak

### Alternatif yang Ditolak: Public Cloud Murni
- **Kelebihan yang diakui:** Menawarkan *rapid elasticity* terbaik, cakupan wilayah luas, dan biaya awal (CAPEX) minimal.
- **Alasan penolakan:**
  1. **Kendali & Kedaulatan Data:** Infrastruktur fisik, hypervisor, dan pengelolaan kunci tingkat dasar berada di bawah penyedia komersial pihak ketiga. Ini bertentangan langsung dengan syarat bahwa data kependudukan dan biometrik **harus berada dalam kendali penuh negara**.
  2. **Kepatuhan Regulasi (UU PDP & PP PSTE):** Data strategis pemerintahan dan biometrik warga negara memiliki risiko hukum dan keamanan nasional tinggi jika seluruh penyimpanannya bergantung pada penyedia Public Cloud komersial (termasuk risiko *vendor lock-in* dan yurisdiksi asing).

*(Catatan perbandingan tambahan: **Private Cloud murni** juga memiliki kelemahan dari sisi efisiensi biaya jika seluruh lonjakan ekstrem musiman seperti pemilu harus ditutup dengan membeli perangkat keras fisik yang menganggur 90% waktu dalam setahun. Hybrid Cloud menyeimbangkan keamanan Private Cloud untuk data inti dan elastisitas Public/Edge untuk penyerapan trafik.)*

---

## 5. Skenario Tandingan (Counter-Scenario)

**Pertanyaan Skenario:**
> *"Bagaimana jika instansi daerah (misalnya Dukcapil di kabupaten terpencil) tidak memiliki infrastruktur Private Cloud sendiri dan koneksi internetnya sering tidak stabil?"*

**Analisis & Jawaban:**
1. **Instansi daerah tidak perlu membangun Private Cloud sendiri.** Dalam model Hybrid berbasis Pusat Data Nasional (PDN), Private Cloud dikelola terpusat (dengan replikasi antar-region nasional, misalnya pusat + DRC). Instansi daerah cukup berperan sebagai *tenant/consumer* yang terhubung ke PDN melalui jaringan privat pemerintah (VPN/SD-WAN) — memanfaatkan karakteristik *Broad Network Access* dan *Resource Pooling* dari NIST.
2. **Penanganan koneksi tidak stabil:** Aplikasi klien di Dukcapil daerah dirancang dengan mekanisme **offline-first queue terenkripsi** (data permohonan baru disimpan sementara secara terenkripsi di perangkat terotorisasi dengan kunci perangkat keras dan batas waktu simpan singkat). Begitu koneksi ke PDN pulih, antrean otomatis tersinkronisasi melalui protokol *idempotent* agar tidak terjadi duplikasi NIK, lalu cache lokal langsung dihapus otomatis (*auto-wipe*) setelah verifikasi server diterima.
