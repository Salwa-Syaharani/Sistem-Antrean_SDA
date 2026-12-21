# NomorKu

Aplikasi antrean pasien puskesmas berbasis struktur data **Queue (singly linked list)** dengan **nomor antrean tetap**.

Proyek kelompok mata kuliah Struktur Data dan Algoritma, Kelas 3B, Program Studi Teknik Informatika, UIN Syarif Hidayatullah Jakarta.

## Latar belakang

Pendaftaran daring puskesmas belum selalu menjamin antrean berjalan tertib. Pada Oktober 2026, seorang pasien Puskesmas Medokan Ayu, Surabaya, mengeluhkan nomor antreannya berubah dari 20 menjadi 78. NomorKu menjaga urutan pendaftaran dengan prinsip FIFO. Nomor pasien tidak pernah diganti, dan aturan untuk pasien yang terlambat berlaku sama untuk semua pasien.

## Fitur

- Pendaftaran lewat jalur **ONLINE** (H-1 pukul 13.00 sampai hari H pukul 07.00) dan **LOKET** (hari H pukul 07.30–11.00)
- Validasi nama sesuai Permendagri No. 73 Tahun 2022: huruf A–Z dan spasi, maksimal 60 karakter. Nama satu kata tetap diterima dengan peringatan.
- Validasi NIK: tepat 16 digit angka 0–9
- Satu antrean per poli: Umum (U), Gigi (G), KIA (K), Lansia (L), masing-masing dengan kuota harian
- Check-in saat pasien tiba di puskesmas
- Pemanggilan pasien berikutnya. Pasien yang belum hadir dipindah ke belakang antrean dengan nomor yang sama, dan setelah dua kali terlewat statusnya menjadi `TIDAK_HADIR`.
- Waktu tunggu dihitung mulai jam praktik 08.00. Pasien yang menunggu lebih dari 60 menit ditandai.
- Cari posisi pasien, pembatalan pendaftaran, rekap harian per poli, dan pergantian hari layanan

## Struktur data

| Komponen | Struktur | Kegunaan |
|---|---|---|
| `Queue` (`front`, `rear`, `size`) | Singly linked list buatan sendiri | Antrean tiap poli, enqueue dan dequeue O(1) |
| `antrian` | Dictionary `{kode_poli: Queue}` | Memisahkan antrean per poli |
| `indeks` | Dictionary `{nomor: Pasien}` | Mencari pasien berdasarkan nomor dalam O(1) |
| `terdaftar` | Set `(nik, poli)` | Mencegah pendaftaran ganda di poli yang sama |
| `riwayat`, `arsip` | List dan dictionary per tanggal | Bahan rekap dan arsip harian |

## Isi repositori

| File | Keterangan |
|---|---|
| `nomorku.py` | Program utama berbasis menu teks (versi final) |
| `test_antrian.py` | 34 test case unittest (TC-01 sampai TC-34) |

## Kebutuhan

Python 3.9 atau lebih baru. Program hanya memakai modul bawaan Python, jadi tidak ada library yang perlu diinstal.

## Cara menjalankan

```bash
git clone https://github.com/Salwa-Syaharani/NomorKu_SDA.git
cd NomorKu_SDA
python nomorku.py
```

Program dimulai pada hari layanan **23 November 2026**. Untuk pindah ke tanggal berikutnya, pakai menu 9.

### Menu

```
1. Daftar Pasien
2. Check-in Pasien
3. Panggil Pasien Berikutnya
4. Lihat Pasien Terdepan (Peek)
5. Tampilkan Daftar Antrian Poli
6. Cari Posisi Pasien
7. Batalkan Pendaftaran
8. Tampilkan Rekap Harian Poli
9. Pergantian Hari Layanan
0. Keluar
```

### Format input

| Input | Format | Contoh |
|---|---|---|
| Jalur | `ONLINE` atau `LOKET` (huruf besar atau kecil) | `loket` |
| Nama | Huruf A–Z dan spasi, tanpa gelar, angka, atau tanda baca | `Salwa Syaharani` |
| NIK | Tepat 16 angka | `1238172837165267` |
| Kode poli | `U`, `G`, `K`, atau `L` | `k` |
| Tanggal | `YYYY-MM-DD` | `2026-11-23` |
| Waktu | `YYYY-MM-DD HH:MM` (24 jam) | `2026-11-23 08:00` |

Jika format tanggal atau waktu salah, program menampilkan pesan kesalahan dan tetap berjalan.

### Contoh alur demo

```
Pilih menu: 1
Jalur (ONLINE/LOKET): loket
Nama lengkap: Salwa Syaharani
NIK (16 digit): 1238172837165267
Kode Poli (U/G/K/L): k
Tanggal layanan (YYYY-MM-DD): 2026-11-23
Waktu input (YYYY-MM-DD HH:MM): 2026-11-23 08:00
Nomor antrian: K-001, posisi ke-1

Pilih menu: 3
Kode Poli (U/G/K/L): k
Waktu panggil (YYYY-MM-DD HH:MM): 2026-11-23 08:20
Silakan masuk: K-001 SALWA SYAHARANI
```

## Aturan sistem

| Aturan | Ketentuan |
|---|---|
| Pendaftaran online | H-1 pukul 13.00 sampai hari H pukul 07.00 WIB |
| Pendaftaran loket | Hari H pukul 07.30–11.00 WIB, langsung berstatus `HADIR` |
| Kuota per hari | Umum 80, Gigi 25, KIA 30, Lansia 30 |
| Pasien terlambat | Dipindah ke belakang antrean dengan nomor yang sama. Setelah dua kali terlewat, statusnya `TIDAK_HADIR`. |
| Waktu tunggu | Dihitung dari jam check-in atau jam praktik 08.00, mana yang lebih akhir |

Jam praktik, jam loket, dan kuota masih asumsi kelompok dan perlu disesuaikan dengan jadwal resmi puskesmas.

## Pengujian

```bash
python -m unittest test_antrian -v
```

34 test case mencakup operasi Queue, validasi nama dan NIK, batas jam pendaftaran, kuota, check-in, pemanggilan, batas waktu tunggu 60 menit, pembatalan, rekap, pergantian hari, dan input menu yang salah. Data uji dipilih dengan partisi ekuivalen dan analisis nilai batas.

## Kompleksitas

| Operasi | Kompleksitas waktu |
|---|---|
| `enqueue`, `dequeue`, `peek`, `daftar`, `panggil_berikutnya` | O(1) |
| `cari_posisi`, `check_in`, `batalkan`, `tampilkan_antrian` | O(n), n = jumlah pasien di satu poli |
| `rekap` | O(h), h = jumlah data riwayat |

## Batasan

- Tidak menangani triase gawat darurat, karena layanan itu membutuhkan Priority Queue.
- Belum menghitung perkiraan jam dipanggil. Pasien hanya bisa melihat posisinya.
- Waktu dimasukkan manual, data hanya tersimpan selama program berjalan, dan antarmuka masih berupa menu teks.

## Penggunaan AI

AI dipakai sebagai alat bantu implementasi, review, pengujian, dan analisis. Setiap output AI diverifikasi dan diperbaiki oleh kelompok. Rincian prompt, output, verifikasi, dan keputusan tercatat di AI Usage Log pada laporan.

## Tim (Kelompok 3)

| Nama | NIM |
|---|---|
| Alexa Serrafona Juliet | 1251420014 |
| Fina Hidayati | 1251420010 |
| Giska Sisilia Putri | 1251420116 |
| Salwa Syaharani Putri | 1251420120 |
| Vida Maulida Nurul Ihsan | 1251420011 |
