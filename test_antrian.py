"""Test NomorKu (34 test case, TC-01 sampai TC-34).

Jalankan:  python -m unittest test_antrian -v
File ini harus satu folder dengan nomorku.py.
"""
import contextlib
import io
import unittest
from datetime import date, datetime
from unittest.mock import patch

from nomorku import Pasien, Queue, SistemAntrian, main

HARI = date(2026, 11, 23)
NIK = "3578010101900001"


def jam(h, m, hari=HARI):
    return datetime(hari.year, hari.month, hari.day, h, m)


def nik(i):
    return f"{3578010101900000 + i:016d}"


def diam(fungsi, *args):
    """Jalankan fungsi tanpa mencetak ke layar, kembalikan (hasil, teks_output)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        hasil = fungsi(*args)
    return hasil, buf.getvalue()


def jalankan_menu(*masukan):
    """Jalankan main() dengan input yang sudah ditentukan, kembalikan teks output."""
    buf = io.StringIO()
    with patch("builtins.input", side_effect=list(masukan)), contextlib.redirect_stdout(buf):
        main()
    return buf.getvalue()


class TestQueue(unittest.TestCase):
    def pasien(self, nomor):
        return Pasien(nomor, NIK, "SITI AMINAH", "U", "LOKET", jam(7, 30))

    def test_01_fifo(self):
        q = Queue()
        for n in ("U-001", "U-002", "U-003"):
            q.enqueue(self.pasien(n))
        self.assertEqual([q.dequeue().nomor for _ in range(3)], ["U-001", "U-002", "U-003"])

    def test_02_kosong(self):
        q = Queue()
        self.assertIsNone(q.dequeue())
        self.assertIsNone(q.peek())
        self.assertTrue(q.is_empty())

    def test_03_enqueue_setelah_dikosongkan(self):
        q = Queue()
        q.enqueue(self.pasien("U-001"))
        q.dequeue()
        self.assertIsNone(q.front)
        self.assertIsNone(q.rear)
        q.enqueue(self.pasien("U-002"))
        self.assertEqual(q.peek().nomor, "U-002")
        self.assertIs(q.front, q.rear)


class TestValidasiNama(unittest.TestCase):
    def setUp(self):
        self.s = SistemAntrian(HARI)

    def test_04_nama_dirapikan(self):
        self.assertEqual(self.s.validasi_nama("siti   aminah "), ("BERHASIL", "SITI AMINAH"))

    def test_05_nama_satu_kata(self):
        self.assertEqual(self.s.validasi_nama("Sukarno"), ("PERINGATAN", "SUKARNO"))

    def test_06_nama_berangka(self):
        self.assertEqual(self.s.validasi_nama("Budi2 Santoso")[0], "GAGAL")

    def test_07_nama_bergelar(self):
        self.assertEqual(self.s.validasi_nama("Dr. Andi Wijaya")[0], "GAGAL")

    def test_08_panjang_60_dan_61(self):
        self.assertEqual(self.s.validasi_nama("A" * 30 + " " + "B" * 29)[0], "BERHASIL")
        self.assertEqual(self.s.validasi_nama("A" * 30 + " " + "B" * 30)[0], "GAGAL")

    def test_09_kosong_dan_huruf_beraksen(self):
        self.assertEqual(self.s.validasi_nama("   ")[0], "GAGAL")
        self.assertEqual(self.s.validasi_nama("José Santoso")[0], "GAGAL")


class TestPendaftaran(unittest.TestCase):
    def setUp(self):
        self.s = SistemAntrian(HARI)

    def daftar(self, jalur="LOKET", nama="Siti Aminah", nomor_nik=NIK, poli="U", waktu=None):
        hasil, _ = diam(self.s.daftar, jalur, nama, nomor_nik, poli, HARI, waktu or jam(7, 45))
        return hasil

    def test_10_jam_online(self):
        kemarin = date(2026, 11, 22)
        self.assertIsNone(self.daftar("ONLINE", nomor_nik=nik(1), waktu=jam(12, 59, kemarin)))
        self.assertIsNotNone(self.daftar("ONLINE", nomor_nik=nik(2), waktu=jam(13, 0, kemarin)))
        self.assertIsNotNone(self.daftar("ONLINE", nomor_nik=nik(3), waktu=jam(7, 0)))
        self.assertIsNone(self.daftar("ONLINE", nomor_nik=nik(4), waktu=jam(7, 1)))

    def test_11_jam_loket(self):
        self.assertIsNone(self.daftar(nomor_nik=nik(1), waktu=jam(7, 29)))
        self.assertIsNotNone(self.daftar(nomor_nik=nik(2), waktu=jam(7, 30)))
        self.assertIsNotNone(self.daftar(nomor_nik=nik(3), waktu=jam(11, 0)))
        self.assertIsNone(self.daftar(nomor_nik=nik(4), waktu=jam(11, 1)))

    def test_12_nik_panjang_dan_huruf(self):
        for salah in ("1" * 15, "1" * 17, "35780101019000AB", ""):
            self.assertIsNone(self.daftar(nomor_nik=salah), salah)

    def test_13_nik_karakter_mirip_angka(self):
        self.assertIsNone(self.daftar(nomor_nik="\u00b2" * 16))  # superscript 2
        self.assertIsNone(self.daftar(nomor_nik="\u0663" * 16))  # angka Arab-Indic 3

    def test_14_duplikat_nik_per_poli(self):
        self.assertIsNotNone(self.daftar(poli="U"))
        self.assertIsNone(self.daftar(poli="U"))
        self.assertIsNotNone(self.daftar(poli="G"))

    def test_15_kuota_gigi(self):
        hasil = [self.daftar(nomor_nik=nik(i), poli="G") for i in range(26)]
        self.assertEqual(hasil[24], "G-025")
        self.assertIsNone(hasil[25])

    def test_16_poli_dan_jalur_tidak_valid(self):
        self.assertIsNone(self.daftar(poli="X"))
        self.assertIsNone(self.daftar(jalur="WA"))

    def test_17_penomoran(self):
        nomor = [self.daftar(nomor_nik=nik(i)) for i in range(3)]
        self.assertEqual(nomor, ["U-001", "U-002", "U-003"])


class TestLayanan(unittest.TestCase):
    def setUp(self):
        self.s = SistemAntrian(HARI)

    def daftar(self, i=0, jalur="LOKET", poli="U", waktu=None):
        kemarin = date(2026, 11, 22)
        waktu = waktu or (jam(13, 0, kemarin) if jalur == "ONLINE" else jam(7, 45))
        hasil, _ = diam(self.s.daftar, jalur, "Siti Aminah", nik(i), poli, HARI, waktu)
        return hasil

    def panggil(self, waktu, poli="U"):
        return diam(self.s.panggil_berikutnya, poli, waktu)[1]

    def urutan(self, poli="U"):
        hasil, node = [], self.s.antrian[poli].front
        while node:
            hasil.append(node.data.nomor)
            node = node.next
        return hasil

    def test_18_check_in_sukses(self):
        nomor = self.daftar(jalur="ONLINE")
        _, out = diam(self.s.check_in, nomor, jam(7, 40))
        self.assertIn("Check-in berhasil", out)
        self.assertEqual(self.s.indeks[nomor].status, "HADIR")

    def test_19_check_in_nomor_salah(self):
        _, out = diam(self.s.check_in, "U-999", jam(7, 40))
        self.assertIn("Nomor tidak ditemukan", out)

    def test_20_check_in_dua_kali_dan_di_luar_hari(self):
        nomor = self.daftar(jalur="ONLINE")
        _, out = diam(self.s.check_in, nomor, jam(7, 40, date(2026, 11, 22)))
        self.assertIn("hanya bisa pada hari layanan", out)
        diam(self.s.check_in, nomor, jam(7, 40))
        _, out = diam(self.s.check_in, nomor, jam(7, 41))
        self.assertIn("Check-in tidak bisa dilakukan", out)

    def test_21_panggil_antrean_kosong(self):
        self.assertIn("Antrian kosong", self.panggil(jam(8, 0)))

    def test_22_waktu_tunggu_mulai_jam_praktik(self):
        nomor = self.daftar(jalur="ONLINE")
        diam(self.s.check_in, nomor, jam(7, 40))
        self.panggil(jam(8, 10))
        self.assertEqual(self.s.indeks[nomor].waktu_tunggu, 10)

    def test_23_batas_60_menit(self):
        self.daftar(0, waktu=jam(8, 0))
        self.daftar(1, waktu=jam(8, 0))
        self.assertNotIn("melebihi 60 menit", self.panggil(jam(9, 0)))
        self.assertIn("melebihi 60 menit", self.panggil(jam(9, 1)))

    def test_24_pasien_terlambat(self):
        telat = self.daftar(0, jalur="ONLINE")
        hadir = self.daftar(1)
        self.panggil(jam(8, 0))
        self.assertEqual(self.urutan(), [hadir, telat])
        self.panggil(jam(8, 5))
        self.panggil(jam(8, 10))
        self.assertEqual(self.s.indeks[telat].status, "TIDAK_HADIR")
        self.assertIsNone(self.daftar(0))

    def test_25_batal_depan(self):
        a, b, c = (self.daftar(i) for i in range(3))
        diam(self.s.batalkan, a)
        self.assertEqual(self.urutan(), [b, c])

    def test_26_batal_tengah_dan_belakang(self):
        a, b, c = (self.daftar(i) for i in range(3))
        diam(self.s.batalkan, b)
        self.assertEqual(self.urutan(), [a, c])
        diam(self.s.batalkan, c)
        self.assertEqual(self.urutan(), [a])
        self.assertIs(self.s.antrian["U"].rear.data, self.s.indeks[a])

    def test_27_daftar_lagi_setelah_batal(self):
        for i in range(3):
            self.daftar(i)
        diam(self.s.batalkan, "U-003")
        self.assertEqual(self.daftar(2), "U-004")
        self.assertEqual(self.urutan(), ["U-001", "U-002", "U-004"])

    def test_28_batal_nomor_salah_dan_sudah_dipanggil(self):
        _, out = diam(self.s.batalkan, "U-999")
        self.assertIn("Nomor tidak ditemukan", out)
        nomor = self.daftar(0)
        self.panggil(jam(8, 0))
        _, out = diam(self.s.batalkan, nomor)
        self.assertIn("Tidak bisa dibatalkan, status: DIPANGGIL", out)

    def test_29_rekap(self):
        self.daftar(0, waktu=jam(7, 30))
        self.daftar(1, waktu=jam(7, 30))
        batal = self.daftar(2, waktu=jam(7, 30))
        diam(self.s.batalkan, batal)
        self.panggil(jam(8, 30))
        self.panggil(jam(9, 15))
        _, out = diam(self.s.rekap, "U")
        self.assertIn("rata-rata tunggu: 52.5 menit", out)
        self.assertIn("Di atas 60 menit: 1, batal: 1", out)


class TestGantiHari(unittest.TestCase):
    def setUp(self):
        self.s = SistemAntrian(HARI)

    def isi(self, jumlah):
        for i in range(jumlah):
            diam(self.s.daftar, "LOKET", "Siti Aminah", nik(i), "U", HARI, jam(7, 45))

    def test_30_ganti_hari_normal(self):
        self.isi(4)
        diam(self.s.ganti_hari, date(2026, 11, 24))
        self.assertEqual(len(self.s.arsip[HARI]), 4)
        self.assertEqual(self.s.penghitung["U"], 0)
        self.assertTrue(self.s.antrian["U"].is_empty())
        self.assertEqual(self.s.tanggal_aktif, date(2026, 11, 24))

    def test_31_ganti_hari_sama_atau_mundur(self):
        self.isi(1)
        self.assertFalse(diam(self.s.ganti_hari, HARI)[0])
        self.assertFalse(diam(self.s.ganti_hari, date(2026, 11, 22))[0])
        diam(self.s.ganti_hari, date(2026, 11, 24))
        diam(self.s.ganti_hari, date(2026, 11, 24))
        self.assertEqual(len(self.s.arsip[HARI]), 1)


class TestMenu(unittest.TestCase):
    def test_32_tanggal_format_salah(self):
        out = jalankan_menu("1", "LOKET", "Siti Aminah", NIK, "U", "23-11-2026", "2026-11-23 07:45", "0")
        self.assertIn("Format tanggal salah", out)

    def test_33_waktu_format_salah(self):
        out = jalankan_menu("3", "U", "8 pagi", "0")
        self.assertIn("Format waktu salah", out)

    def test_34_alur_normal_lewat_menu(self):
        out = jalankan_menu(
            "1", "LOKET", "siti aminah", NIK, "U", "2026-11-23", "2026-11-23 07:45",
            "3", "U", "2026-11-23 08:10",
            "0",
        )
        self.assertIn("Nomor antrian: U-001", out)
        self.assertIn("Silakan masuk: U-001 SITI AMINAH", out)


if __name__ == "__main__":
    unittest.main()
