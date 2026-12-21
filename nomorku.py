"""NomorKu: aplikasi antrean pasien puskesmas berbasis Queue (linked list).
Versi final Tahap 10 (Kelompok 3, Kelas 3B, SDA)."""
from datetime import datetime, date, time, timedelta
from typing import Optional


class Pasien:
    def __init__(
        self,
        nomor: str,
        nik: str,
        nama: str,
        poli: str,
        jalur: str,
        waktu_daftar: datetime,
    ):
        self.nomor = nomor
        self.nik = nik
        self.nama = nama
        self.poli = poli
        self.jalur = jalur
        self.waktu_daftar = waktu_daftar
        self.waktu_datang: Optional[datetime] = None
        self.waktu_panggil: Optional[datetime] = None
        self.waktu_tunggu: Optional[int] = None
        self.status = "MENUNGGU"
        self.jumlah_lewat = 0


class Node:
    def __init__(self, data: Pasien):
        self.data = data
        self.next: Optional["Node"] = None


class Queue:
    def __init__(self):
        self.front: Optional[Node] = None
        self.rear: Optional[Node] = None
        self.size = 0

    def enqueue(self, pasien: Pasien) -> None:
        baru = Node(pasien)
        baru.next = None
        if self.rear is None:
            self.front = baru
            self.rear = baru
        else:
            self.rear.next = baru
            self.rear = baru
        self.size += 1

    def dequeue(self) -> Optional[Pasien]:
        if self.front is None:
            return None
        lama = self.front
        self.front = lama.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return lama.data

    def peek(self) -> Optional[Pasien]:
        if self.front is None:
            return None
        return self.front.data

    def is_empty(self) -> bool:
        return self.size == 0


class SistemAntrian:
    DAFTAR_POLI = {
        "U": "UMUM",
        "G": "GIGI",
        "K": "KIA",
        "L": "LANSIA",
    }

    def __init__(self, tanggal_aktif: date):
        self.antrian = {kode: Queue() for kode in self.DAFTAR_POLI}
        self.indeks: dict[str, Pasien] = {}
        self.terdaftar: set[tuple[str, str]] = set()
        self.penghitung = {kode: 0 for kode in self.DAFTAR_POLI}
        self.kuota = {"U": 80, "G": 25, "K": 30, "L": 30}
        self.riwayat: list[Pasien] = []
        self.tanggal_aktif = tanggal_aktif
        self.arsip: dict[date, list[Pasien]] = {}

    def validasi_nama(self, input_nama: str) -> tuple[str, str]:
        nama = " ".join(input_nama.strip().split())
        if len(nama) == 0:
            return ("GAGAL", "Nama wajib diisi")
        if len(nama) > 60:
            return ("GAGAL", "Nama lebih dari 60 karakter")
        for k in nama:
            if not (("A" <= k <= "Z") or ("a" <= k <= "z") or k == " "):
                return ("GAGAL", "Nama hanya boleh huruf dan spasi")
        nama = nama.upper()
        if len(nama.split(" ")) < 2:
            return ("PERINGATAN", nama)
        return ("BERHASIL", nama)

    @staticmethod
    def nik_valid(nik: str) -> bool:
        if len(nik) != 16:
            return False
        for k in nik:
            if k not in "0123456789":
                return False
        return True

    def daftar(
        self,
        jalur: str,
        input_nama: str,
        nik: str,
        poli: str,
        tanggal: date,
        sekarang: datetime,
    ) -> Optional[str]:
        jalur = jalur.strip().upper()
        poli = poli.strip().upper()
        if jalur == "ONLINE":
            buka = datetime.combine(tanggal - timedelta(days=1), time(13, 0))
            tutup = datetime.combine(tanggal, time(7, 0))
        elif jalur == "LOKET":
            buka = datetime.combine(tanggal, time(7, 30))
            tutup = datetime.combine(tanggal, time(11, 0))
        else:
            print("Jalur pendaftaran tidak valid")
            return None
        if tanggal != self.tanggal_aktif or sekarang < buka or sekarang > tutup:
            print("Di luar jam pendaftaran")
            return None
        hasil, nama = self.validasi_nama(input_nama)
        if hasil == "GAGAL":
            print(nama)
            return None
        if not self.nik_valid(nik):
            print("NIK harus 16 digit")
            return None
        if poli not in self.DAFTAR_POLI:
            print("Poli tidak tersedia")
            return None
        if (nik, poli) in self.terdaftar:
            print("Pasien sudah terdaftar di poli ini")
            return None
        if self.penghitung[poli] >= self.kuota[poli]:
            print("Kuota poli penuh")
            return None
        self.penghitung[poli] += 1
        nomor = f"{poli}-{self.penghitung[poli]:03d}"
        p = Pasien(nomor, nik, nama, poli, jalur, sekarang)
        p.jumlah_lewat = 0
        if jalur == "LOKET":
            p.status = "HADIR"
            p.waktu_datang = sekarang
        else:
            p.status = "MENUNGGU"
            p.waktu_datang = None
        self.antrian[poli].enqueue(p)
        self.indeks[nomor] = p
        self.terdaftar.add((nik, poli))
        print(f"Nomor antrian: {nomor}, posisi ke-{self.antrian[poli].size}")
        if hasil == "PERINGATAN":
            print("Peringatan: nama hanya 1 kata, pastikan sesuai KTP")
        return nomor

    def check_in(self, nomor: str, sekarang: datetime) -> None:
        nomor = nomor.strip().upper()
        if nomor not in self.indeks:
            print("Nomor tidak ditemukan")
            return
        p = self.indeks[nomor]
        if sekarang.date() != self.tanggal_aktif:
            print("Check-in hanya bisa pada hari layanan")
            return
        if p.status != "MENUNGGU":
            print(f"Check-in tidak bisa dilakukan, status: {p.status}")
            return
        p.waktu_datang = sekarang
        p.status = "HADIR"
        posisi = self.cari_posisi(self.antrian[p.poli], nomor)
        print(f"Check-in berhasil, posisi ke-{posisi}")

    def panggil_berikutnya(self, poli: str, sekarang: datetime) -> None:
        poli = poli.strip().upper()
        if poli not in self.DAFTAR_POLI:
            print("Poli tidak tersedia")
            return
        Q = self.antrian[poli]
        if Q.is_empty():
            print("Antrian kosong")
            return
        p = Q.dequeue()
        if p.status == "HADIR":
            p.waktu_panggil = sekarang
            jam_praktik = datetime.combine(self.tanggal_aktif, time(8, 0))
            mulai_tunggu = max(p.waktu_datang, jam_praktik)
            selisih_menit = int((sekarang - mulai_tunggu).total_seconds() // 60)
            p.waktu_tunggu = max(0, selisih_menit)
            p.status = "DIPANGGIL"
            self.riwayat.append(p)
            print(f"Silakan masuk: {p.nomor} {p.nama}")
            if p.waktu_tunggu > 60:
                print("Catatan: waktu tunggu melebihi 60 menit")
        else:
            p.jumlah_lewat += 1
            if p.jumlah_lewat < 2:
                Q.enqueue(p)
                print(f"{p.nomor} belum hadir, dipindah ke belakang antrian")
            else:
                p.status = "TIDAK_HADIR"
                self.riwayat.append(p)
                print(f"{p.nomor} dilewati 2 kali, status TIDAK_HADIR")

    def cari_posisi(self, Q: Queue, nomor: str) -> int:
        posisi = 1
        node = Q.front
        while node is not None:
            if node.data.nomor == nomor:
                return posisi
            node = node.next
            posisi += 1
        return 0

    def batalkan(self, nomor: str) -> None:
        nomor = nomor.strip().upper()
        if nomor not in self.indeks:
            print("Nomor tidak ditemukan")
            return
        p = self.indeks[nomor]
        if p.status not in ("MENUNGGU", "HADIR"):
            print(f"Tidak bisa dibatalkan, status: {p.status}")
            return
        Q = self.antrian[p.poli]
        sementara = Queue()
        while not Q.is_empty():
            x = Q.dequeue()
            if x.nomor != nomor:
                sementara.enqueue(x)
        self.antrian[p.poli] = sementara
        p.status = "BATAL"
        self.riwayat.append(p)
        self.terdaftar.discard((p.nik, p.poli))
        print(f"Pendaftaran {nomor} dibatalkan")

    def tampilkan_antrian(self, poli: str) -> None:
        poli = poli.strip().upper()
        if poli not in self.DAFTAR_POLI:
            print("Poli tidak tersedia")
            return
        Q = self.antrian[poli]
        if Q.is_empty():
            print("Antrian kosong")
            return
        print(f"Jumlah pasien menunggu: {Q.size}")
        posisi = 1
        node = Q.front
        while node is not None:
            print(f"{posisi}. {node.data.nomor} | {node.data.nama} | {node.data.status}")
            node = node.next
            posisi += 1

    def rekap(self, poli: str) -> None:
        poli = poli.strip().upper()
        if poli not in self.DAFTAR_POLI:
            print("Poli tidak tersedia")
            return
        dilayani = 0
        total_tunggu = 0
        lewat_standar = 0
        batal = 0
        tidak_hadir = 0
        sisa = 0
        for p in self.riwayat:
            if p.poli == poli:
                if p.status == "DIPANGGIL":
                    dilayani += 1
                    total_tunggu += p.waktu_tunggu or 0
                    if (p.waktu_tunggu or 0) > 60:
                        lewat_standar += 1
                elif p.status == "BATAL":
                    batal += 1
                elif p.status == "TIDAK_HADIR":
                    tidak_hadir += 1
                else:
                    sisa += 1
        rata_rata = round(total_tunggu / dilayani, 2) if dilayani > 0 else 0
        print(f"Dilayani: {dilayani}, rata-rata tunggu: {rata_rata} menit")
        print(
            f"Di atas 60 menit: {lewat_standar}, batal: {batal}, "
            f"tidak hadir: {tidak_hadir}, belum dilayani: {sisa}"
        )

    def ganti_hari(self, tanggal_baru: date) -> bool:
        if tanggal_baru <= self.tanggal_aktif:
            print("Tanggal baru harus setelah tanggal layanan yang sedang dibuka")
            return False
        for poli in self.DAFTAR_POLI:
            while not self.antrian[poli].is_empty():
                p = self.antrian[poli].dequeue()
                self.riwayat.append(p)
            print(f"--- Rekap Poli {self.DAFTAR_POLI[poli]} ({self.tanggal_aktif}) ---")
            self.rekap(poli)
            self.penghitung[poli] = 0
        self.arsip[self.tanggal_aktif] = self.riwayat.copy()
        self.indeks.clear()
        self.terdaftar.clear()
        self.riwayat.clear()
        self.tanggal_aktif = tanggal_baru
        return True


def baca_tanggal(pesan: str) -> Optional[date]:
    teks = input(pesan).strip()
    try:
        return date.fromisoformat(teks)
    except ValueError:
        print("Format tanggal salah, gunakan YYYY-MM-DD")
        return None


def baca_waktu(pesan: str) -> Optional[datetime]:
    teks = input(pesan).strip()
    try:
        return datetime.strptime(teks, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Format waktu salah, gunakan YYYY-MM-DD HH:MM")
        return None


def main() -> None:
    sistem = SistemAntrian(date(2026, 11, 23))
    while True:
        print("\n=== SISTEM ANTRIAN PUSKESMAS MEDOKAN AYU ===")
        print("1. Daftar Pasien")
        print("2. Check-in Pasien")
        print("3. Panggil Pasien Berikutnya")
        print("4. Lihat Pasien Terdepan (Peek)")
        print("5. Tampilkan Daftar Antrian Poli")
        print("6. Cari Posisi Pasien")
        print("7. Batalkan Pendaftaran")
        print("8. Tampilkan Rekap Harian Poli")
        print("9. Pergantian Hari Layanan")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            break
        elif pilihan == "1":
            jalur = input("Jalur (ONLINE/LOKET): ")
            nama = input("Nama lengkap: ")
            nik = input("NIK (16 digit): ").strip()
            poli = input("Kode Poli (U/G/K/L): ")
            tanggal = baca_tanggal("Tanggal layanan (YYYY-MM-DD): ")
            waktu = baca_waktu("Waktu input (YYYY-MM-DD HH:MM): ")
            if tanggal is not None and waktu is not None:
                sistem.daftar(jalur, nama, nik, poli, tanggal, waktu)
        elif pilihan == "2":
            nomor = input("Nomor antrian: ")
            waktu = baca_waktu("Waktu check-in (YYYY-MM-DD HH:MM): ")
            if waktu is not None:
                sistem.check_in(nomor, waktu)
        elif pilihan == "3":
            poli = input("Kode Poli (U/G/K/L): ")
            waktu = baca_waktu("Waktu panggil (YYYY-MM-DD HH:MM): ")
            if waktu is not None:
                sistem.panggil_berikutnya(poli, waktu)
        elif pilihan == "4":
            poli = input("Kode Poli (U/G/K/L): ").strip().upper()
            if poli in sistem.antrian:
                depan = sistem.antrian[poli].peek()
                if depan is None:
                    print("Antrian kosong")
                else:
                    print(f"Berikutnya: {depan.nomor} - {depan.nama} ({depan.status})")
            else:
                print("Poli tidak tersedia")
        elif pilihan == "5":
            poli = input("Kode Poli (U/G/K/L): ")
            sistem.tampilkan_antrian(poli)
        elif pilihan == "6":
            poli = input("Kode Poli (U/G/K/L): ").strip().upper()
            nomor = input("Nomor antrian: ").strip().upper()
            if poli in sistem.antrian:
                pos = sistem.cari_posisi(sistem.antrian[poli], nomor)
                if pos == 0:
                    print("Nomor tidak ada di antrian")
                else:
                    print(f"Posisi {nomor}: ke-{pos}")
            else:
                print("Poli tidak tersedia")
        elif pilihan == "7":
            nomor = input("Nomor antrian: ")
            sistem.batalkan(nomor)
        elif pilihan == "8":
            poli = input("Kode Poli (U/G/K/L): ")
            sistem.rekap(poli)
        elif pilihan == "9":
            tgl_baru = baca_tanggal("Tanggal layanan baru (YYYY-MM-DD): ")
            if tgl_baru is not None:
                sistem.ganti_hari(tgl_baru)
        else:
            print("Pilihan tidak tersedia")


if __name__ == "__main__":
    main()
