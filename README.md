# Sertifikat Peserta STARTALK 2026

Arsip resmi indeks dan pendistribusian *e-certificate* peserta **STARTALK 2026** (*Science, Technology, and Research Talk*) — **“Intelligent Minds, Infinite Innovation”**, diselenggarakan oleh **Kementerian Riset, Penalaran, dan Keilmuan BEM PM Universitas Udayana**.

---

## Cara Mengambil Sertifikat

Seluruh sertifikat peserta (**686 peserta unik**, total ~1,33 GB dalam format PDF) disimpan di **Google Drive** dan dibagi ke dalam 5 folder Batch. Indeks lengkapnya tersedia di repositori ini supaya kamu bisa langsung cek lokasi file sebelum membuka Drive.

1. **Cek nama dan batch kamu** di [**`daftar_peserta.csv`**](./daftar_peserta.csv)  
   Buka file tersebut di GitHub, tekan `Ctrl + F` (atau pakai kotak pencarian di halaman file), lalu ketik nama lengkapmu. Catat kolom **`batch`**, **`nomor_batch`**, dan **`path_file`** (contoh: `Batch 2` — nomor `16` — `16_Muhammad Alfin Adha.pdf`).
2. **Buka folder Google Drive batch yang sesuai** pada tabel di bawah, atau akses [**Folder Master Google Drive**](https://drive.google.com/drive/folders/1OgtzuMDfWz23D5CPtQ1RSmZZhKTAj4w7).
3. **Buka subfolder `SERTIFIKAT PESERTA STARTALK/`** di dalam Drive tersebut, lalu cari dan unduh file PDF sesuai nomor & namamu.

| Batch | Jumlah Peserta | Rentang Nomor | Link Google Drive |
| --- | ---: | --- | --- |
| **Batch 1** | 98 | `1` – `98` | [Buka Batch 1](https://drive.google.com/drive/folders/123jewTZQT6eANsJWSO0cclLnGtJ0Q9xS?usp=drive_link) |
| **Batch 2** | 194 | `1` – `200` *(6 duplikat dibersihkan)* | [Buka Batch 2](https://drive.google.com/drive/folders/19U83PH92mNTlZAEWI0wLceTp8UeLwDwy?usp=drive_link) |
| **Batch 3** | 197 | `1` – `200` *(3 duplikat dibersihkan)* | [Buka Batch 3](https://drive.google.com/drive/folders/1HMZH9mB4EWTGCruxvxXyWsjIKuaL5Uj6?usp=drive_link) |
| **Batch 4** | 97 | `1` – `99` *(2 duplikat dibersihkan)* | [Buka Batch 4](https://drive.google.com/drive/folders/1LN7UDknH4vssCWfNh8lwdzps_I54U3Cj?usp=drive_link) |
| **Batch 5** | 100 | `1` – `103` *(3 duplikat dibersihkan)* | [Buka Batch 5](https://drive.google.com/drive/folders/1UPAFjXQMdnY9GriG7pykf-bK09UGbSPr?usp=drive_link) |

> **Catatan untuk Peserta:**  
> Jika nama kamu tidak ditemukan di `daftar_peserta.csv` atau terdapat kesalahan penulisan nama pada file PDF, silakan hubungi panitia melalui grup komunikasi resmi peserta STARTALK 2026.

---

## Tentang STARTALK 2026

STARTALK 2026 adalah seminar dan ruang diskusi interaktif mengenai perkembangan teknologi, riset, dan *Artificial Intelligence* (AI) bagi mahasiswa maupun masyarakat umum. Mengusung tema **“Intelligent Minds, Infinite Innovation”**, acara ini mendorong generasi muda agar tidak sekadar menjadi pengguna AI, melainkan mampu berpikir kritis, beradaptasi, dan memanfaatkannya secara bijak serta bertanggung jawab.

- **Waktu**: Minggu, 8 November 2026, pukul 11.00 WITA – selesai
- **Format**: *Hybrid* — Luring di **Aula Lecture Building Lantai 3, Kampus Jimbaran, Universitas Udayana** & Daring via **Zoom Meeting**
- **Pendaftaran**: 25 Oktober – 7 November 2026
- **Nomor Sertifikat**: `B : 374/UN14.C/KM.05.00/2026`

### Pembicara & Moderator

| Peran | Nama | Profil |
| --- | --- | --- |
| **Narasumber** | Dr. Ir. Ngurah Indra ER, S.T., M.Sc., IPU., ASEAN Eng. | *IEEE Student Branch Udayana University Counsellor 2025* |
| **Narasumber** | Andovi da Lopez | Aktor (*Bapak Paling Jujur*), *content creator*, kreator *Polarisasi Musical* |
| **Moderator** | Ni Wayan Sinta Sastrawati Mardani | *OPPO Campus Ambassador 2026* |

### Catatan Penerbitan Sertifikat

Peserta mengikuti rangkaian *pre-test* dan *post-test* sebagai bahan evaluasi pemahaman sebelum dan sesudah sesi. Proses penerbitan *e-certificate* memerlukan waktu tambahan setelah hari pelaksanaan karena melalui tahapan verifikasi serta administrasi pengesahan bersama jajaran **Rektorat Universitas Udayana**. Panitia menyampaikan terima kasih atas kesabaran seluruh peserta.

---

## Isi Repositori

- [`daftar_peserta.csv`](./daftar_peserta.csv) — Daftar indeks 686 peserta unik beserta lokasi batch dan nama file PDF masing-masing.
- [`tools/audit_certificates.py`](./tools/audit_certificates.py) — Script audit panitia untuk cek validitas PDF, deteksi duplikat, normalisasi nama file, dan pembaruan indeks CSV.
- [`.gitignore`](./.gitignore) — Mengecualikan folder biner `Batch */` dan `_duplicates/` dari riwayat Git.
