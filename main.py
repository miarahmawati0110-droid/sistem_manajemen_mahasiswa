from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox


# =========================================================
# MODEL: KELAS-KELAS OOP
# [1] CLASS: MataKuliah, Mahasiswa, MahasiswaBeasiswa, dan SistemAkademik adalah class.
# [2] ATTRIBUTE: data seperti nim, nama, jurusan, dan _kuota.
# [3] METHOD: fungsi di dalam class seperti ambil_matkul(), beri_nilai(), dll.
# =========================================================

# [1] CLASS: cetak biru untuk objek mata kuliah.
class MataKuliah:
    """Mewakili satu mata kuliah beserta kuota kelasnya."""

    # [2] ATTRIBUTE dibuat dan diberi nilai di constructor (__init__).
    def __init__(self, kode, nama, sks, kuota):
        self.kode = kode
        self.nama = nama
        self.sks = sks
        self.kuota = kuota
        # [3] ENCAPSULATION: _peserta dibuat sebagai atribut internal (protected-style).
        self._peserta = 0

    # [3] ENCAPSULATION: property memberi akses baca terkontrol ke _peserta.
    @property
    def peserta(self):
        return self._peserta

    # [2] METHOD: perilaku/aksi yang dimiliki objek MataKuliah.
    def tersedia(self):
        return self._peserta < self.kuota

    # [3] ENCAPSULATION: perubahan jumlah peserta dilakukan lewat method.
    def tambah_peserta(self):
        if self.tersedia():
            self._peserta += 1
            return True
        return False

    def kurangi_peserta(self):
        if self._peserta > 0:
            self._peserta -= 1


# [1] CLASS: cetak biru untuk objek mahasiswa.
class Mahasiswa:
    """Mewakili satu mahasiswa beserta KRS dan nilainya."""

    MAKS_SKS = 24

    # Konversi nilai angka -> (huruf, bobot)
    SKALA_NILAI = [(85, "A", 4.0), (75, "B", 3.0), (65, "C", 2.0),
                   (55, "D", 1.0), (0, "E", 0.0)]

    def __init__(self, nim, nama, jurusan, angkatan):
        self.nim = nim
        self.nama = nama
        self.jurusan = jurusan
        self.angkatan = angkatan
        # [3] ENCAPSULATION: KRS dan nilai disimpan internal, diubah lewat method.
        self._krs = {}      # kode matkul -> objek MataKuliah
        self._nilai = {}    # kode matkul -> nilai angka (0-100)

    # [3] ENCAPSULATION: akses baca lewat property.
    @property
    def daftar_krs(self):
        return list(self._krs.values())

    @property
    def total_sks(self):
        return sum(mk.sks for mk in self._krs.values())

    @property
    def ipk(self):
        """IPK dihitung dari matkul yang sudah dinilai (dibobot SKS)."""
        total_sks = sum(self._krs[k].sks for k in self._nilai if k in self._krs)
        if total_sks == 0:
            return None
        total_mutu = sum(self._bobot(n) * self._krs[k].sks
                         for k, n in self._nilai.items() if k in self._krs)
        return round(total_mutu / total_sks, 2)

    def _bobot(self, angka):
        for batas, _, bobot in self.SKALA_NILAI:
            if angka >= batas:
                return bobot
        return 0.0

    def huruf(self, kode):
        angka = self._nilai.get(kode)
        if angka is None:
            return "-"
        for batas, huruf, _ in self.SKALA_NILAI:
            if angka >= batas:
                return huruf
        return "E"

    def nilai_angka(self, kode):
        return self._nilai.get(kode)

    # [3] ENCAPSULATION: KRS diubah lewat method yang memvalidasi aturan.
    def ambil_matkul(self, matkul):
        if matkul.kode in self._krs:
            return False, "Mata kuliah sudah diambil mahasiswa ini."
        if self.total_sks + matkul.sks > self.MAKS_SKS:
            return False, f"Batas maksimal {self.MAKS_SKS} SKS terlampaui."
        if not matkul.tambah_peserta():
            return False, "Kuota mata kuliah sudah penuh."
        self._krs[matkul.kode] = matkul
        return True, f"KRS '{matkul.nama}' berhasil ditambahkan."

    def batalkan_matkul(self, kode):
        matkul = self._krs.pop(kode, None)
        if matkul is None:
            return False, "Mata kuliah tidak ada di KRS."
        matkul.kurangi_peserta()
        self._nilai.pop(kode, None)
        return True, f"Mata kuliah '{matkul.nama}' dibatalkan dari KRS."

    def beri_nilai(self, kode, angka):
        if kode not in self._krs:
            return False, "Mata kuliah belum diambil mahasiswa ini."
        if not 0 <= angka <= 100:
            return False, "Nilai harus antara 0 sampai 100."
        self._nilai[kode] = angka
        return True, f"Nilai {self._krs[kode].nama}: {angka} ({self.huruf(kode)})."

    def status_akademik(self):
        ipk = self.ipk
        if ipk is None:
            return "Belum ada nilai"
        if ipk >= 3.5:
            return "Cumlaude"
        if ipk >= 3.0:
            return "Baik"
        if ipk >= 2.0:
            return "Cukup"
        return "Peringatan"

    def lepas_semua_matkul(self):
        """Dipanggil saat mahasiswa dihapus agar kuota matkul dikembalikan."""
        for matkul in self._krs.values():
            matkul.kurangi_peserta()
        self._krs.clear()
        self._nilai.clear()

    def tampilkan_info(self):
        ipk = "-" if self.ipk is None else f"{self.ipk:.2f}"
        return (f"{self.nim} | {self.nama} | {self.jurusan} | {self.angkatan} | "
                f"{self.total_sks} SKS | IPK {ipk}")


# [4] INHERITANCE: MahasiswaBeasiswa mewarisi class induk Mahasiswa.
class MahasiswaBeasiswa(Mahasiswa):
    """Inheritance: mewarisi atribut dan method dari Mahasiswa."""

    IPK_MINIMAL = 3.0

    def __init__(self, nim, nama, jurusan, angkatan, jenis_beasiswa):
        super().__init__(nim, nama, jurusan, angkatan)
        self.jenis_beasiswa = jenis_beasiswa

    def beasiswa_aman(self):
        ipk = self.ipk
        return ipk is None or ipk >= self.IPK_MINIMAL

    # [5] POLYMORPHISM: method tampilkan_info() menimpa (override) method induk.
    def tampilkan_info(self):
        return super().tampilkan_info() + f" | Beasiswa: {self.jenis_beasiswa}"


# [1] CLASS: class SistemAkademik mengelola mahasiswa, mata kuliah, dan aktivitas.
class SistemAkademik:
    def __init__(self, nama):
        self.nama = nama
        self.daftar_mahasiswa = {}
        self.daftar_matkul = {}
        self.riwayat = []

    def _catat(self, mahasiswa, aksi, detail):
        self.riwayat.append({
            "mahasiswa": mahasiswa.nama,
            "nim": mahasiswa.nim,
            "aksi": aksi,
            "detail": detail,
            "waktu": datetime.now().strftime("%d-%m-%Y %H:%M")
        })

    # ---- Mahasiswa ----
    def tambah_mahasiswa(self, mhs):
        if mhs.nim in self.daftar_mahasiswa:
            return False, "NIM sudah digunakan."
        self.daftar_mahasiswa[mhs.nim] = mhs
        self._catat(mhs, "Registrasi", "Mahasiswa baru terdaftar")
        return True, "Mahasiswa berhasil ditambahkan."

    def ubah_mahasiswa(self, nim, nama, jurusan, angkatan, beasiswa=None):
        mhs = self.daftar_mahasiswa.get(nim)
        if mhs is None:
            return False, "Mahasiswa tidak ditemukan."
        mhs.nama, mhs.jurusan, mhs.angkatan = nama, jurusan, angkatan
        if isinstance(mhs, MahasiswaBeasiswa) and beasiswa:
            mhs.jenis_beasiswa = beasiswa
        self._catat(mhs, "Ubah Data", "Data mahasiswa diperbarui")
        return True, "Data mahasiswa berhasil diperbarui."

    def hapus_mahasiswa(self, nim):
        mhs = self.daftar_mahasiswa.get(nim)
        if mhs is None:
            return False, "Mahasiswa tidak ditemukan."
        self._catat(mhs, "Hapus", "Mahasiswa dihapus dari sistem")
        mhs.lepas_semua_matkul()
        del self.daftar_mahasiswa[nim]
        return True, f"Mahasiswa '{mhs.nama}' berhasil dihapus."

    # ---- Mata kuliah ----
    def tambah_matkul(self, matkul):
        if matkul.kode in self.daftar_matkul:
            return False, "Kode mata kuliah sudah digunakan."
        self.daftar_matkul[matkul.kode] = matkul
        return True, "Mata kuliah berhasil ditambahkan."

    # ---- KRS & nilai ----
    def ambil_matkul(self, nim, kode):
        mhs = self.daftar_mahasiswa.get(nim)
        matkul = self.daftar_matkul.get(kode)
        if mhs is None or matkul is None:
            return False, "Mahasiswa atau mata kuliah tidak ditemukan."
        sukses, pesan = mhs.ambil_matkul(matkul)
        if sukses:
            self._catat(mhs, "Ambil KRS", f"{matkul.kode} - {matkul.nama}")
        return sukses, pesan

    def batal_matkul(self, nim, kode):
        mhs = self.daftar_mahasiswa.get(nim)
        if mhs is None:
            return False, "Mahasiswa tidak ditemukan."
        matkul = self.daftar_matkul.get(kode)
        sukses, pesan = mhs.batalkan_matkul(kode)
        if sukses:
            self._catat(mhs, "Batal KRS", f"{kode} - {matkul.nama if matkul else ''}")
        return sukses, pesan

    def input_nilai(self, nim, kode, angka):
        mhs = self.daftar_mahasiswa.get(nim)
        if mhs is None:
            return False, "Mahasiswa tidak ditemukan."
        sukses, pesan = mhs.beri_nilai(kode, angka)
        if sukses:
            self._catat(mhs, "Input Nilai", f"{kode}: {angka} ({mhs.huruf(kode)})")
        return sukses, pesan

    # ---- Statistik ----
    def rata_rata_ipk(self):
        ipk = [m.ipk for m in self.daftar_mahasiswa.values() if m.ipk is not None]
        return round(sum(ipk) / len(ipk), 2) if ipk else None


# =========================================================
# GUI: Aplikasi desktop menggunakan Tkinter
# [1] CLASS: AplikasiAkademik adalah class untuk tampilan dan interaksi GUI.
# =========================================================

class AplikasiAkademik:
    BG = "#F4F7FB"
    SIDEBAR = "#14243A"
    PRIMARY = "#2563EB"
    TEXT = "#172B4D"
    MUTED = "#718096"
    WHITE = "#FFFFFF"

    JURUSAN = ["Teknik Informatika", "Sistem Informasi", "Teknik Elektro",
               "Manajemen", "Akuntansi", "Hukum"]

    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Manajemen Mahasiswa")
        self.root.geometry("1180x740")
        self.root.minsize(980, 640)
        self.root.configure(bg=self.BG)

        # [1] OBJECT: membuat objek dari class SistemAkademik.
        self.sistem = SistemAkademik("Sistem Manajemen Mahasiswa")
        self._isi_data_awal()
        self._atur_style()
        self._buat_layout()
        self.tampilkan_halaman("dashboard")

    def _isi_data_awal(self):
        # [1] OBJECT: membuat objek MataKuliah, Mahasiswa, dan MahasiswaBeasiswa.
        for mk in [
            MataKuliah("IF101", "Pemrograman Python", 3, 30),
            MataKuliah("IF102", "Dasar OOP", 3, 2),
            MataKuliah("IF103", "Algoritma Dasar", 3, 30),
            MataKuliah("IF104", "Basis Data", 4, 25),
            MataKuliah("UM101", "Bahasa Inggris", 2, 40),
        ]:
            self.sistem.tambah_matkul(mk)

        self.sistem.tambah_mahasiswa(
            Mahasiswa("24105111001", "Andi Pratama", "Teknik Informatika", 2024))
        self.sistem.tambah_mahasiswa(
            MahasiswaBeasiswa("24105111002", "Budi Santoso", "Teknik Informatika", 2024, "KIP Kuliah"))
        self.sistem.tambah_mahasiswa(
            Mahasiswa("23105111003", "Citra Lestari", "Sistem Informasi", 2023))
        self.sistem.tambah_mahasiswa(
            MahasiswaBeasiswa("23105111004", "Dewi Anggraini", "Manajemen", 2023, "Prestasi"))

        # Data contoh KRS dan nilai
        s = self.sistem
        for nim, kode, nilai in [
            ("24105111001", "IF101", 88), ("24105111001", "IF102", 78),
            ("24105111002", "IF101", 92), ("24105111002", "IF103", 80),
            ("23105111003", "IF104", 70), ("23105111003", "UM101", 60),
        ]:
            s.ambil_matkul(nim, kode)
            s.input_nilai(nim, kode, nilai)

    def _atur_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview", background=self.WHITE, foreground=self.TEXT,
            fieldbackground=self.WHITE, rowheight=38, borderwidth=0,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading", background="#EAF0F8", foreground=self.TEXT,
            font=("Segoe UI", 9, "bold"), relief="flat", padding=(10, 12)
        )
        style.map("Treeview", background=[("selected", "#DBEAFE")],
                  foreground=[("selected", self.TEXT)])
        style.configure("TEntry", padding=8, font=("Segoe UI", 10))
        style.configure("TCombobox", padding=8, font=("Segoe UI", 10))

    def _buat_layout(self):
        self.sidebar = tk.Frame(self.root, bg=self.SIDEBAR, width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=self.SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(28, 35))
        tk.Label(brand, text="▣  MAHASISWA", bg=self.SIDEBAR,
                 fg="#FFFFFF", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(brand, text="SISTEM MANAJEMEN", bg=self.SIDEBAR,
                 fg="#9FB1C9", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=29, pady=(4, 0))

        tk.Label(self.sidebar, text="MENU UTAMA", bg=self.SIDEBAR,
                 fg="#8295AE", font=("Segoe UI", 8, "bold")).pack(
                     anchor="w", padx=22, pady=(0, 10))

        self.nav_buttons = {}
        menu = [
            ("dashboard", "▦   Dashboard"),
            ("mahasiswa", "▤   Data Mahasiswa"),
            ("matkul", "▥   Mata Kuliah"),
            ("krs", "↗   KRS"),
            ("nilai", "✎   Input Nilai"),
            ("riwayat", "◷   Riwayat Aktivitas"),
        ]
        for key, label in menu:
            btn = tk.Button(
                self.sidebar, text=label, anchor="w", relief="flat",
                bd=0, padx=22, pady=13, cursor="hand2",
                bg=self.SIDEBAR, fg="#D7E1EF",
                activebackground="#243B59", activeforeground="#FFFFFF",
                font=("Segoe UI", 10, "bold"),
                command=lambda k=key: self.tampilkan_halaman(k)
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = btn

        tk.Frame(self.sidebar, bg="#30445E", height=1).pack(
            fill="x", padx=20, pady=(25, 15))
        tk.Label(self.sidebar, text="PRAKTIKUM OOP", bg=self.SIDEBAR,
                 fg="#9FB1C9", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=22)
        tk.Label(self.sidebar, text="Python • Tkinter", bg=self.SIDEBAR,
                 fg="#8295AE", font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=5)

        self.main = tk.Frame(self.root, bg=self.BG)
        self.main.pack(side="left", fill="both", expand=True)

        header = tk.Frame(self.main, bg=self.WHITE, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="Sistem Informasi Akademik",
                 bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=30)
        tk.Label(header, text="ADMINISTRATOR  ●", bg=self.WHITE,
                 fg="#64748B", font=("Segoe UI", 9, "bold")).pack(
                     side="right", padx=30)

        self.content = tk.Frame(self.main, bg=self.BG)
        self.content.pack(fill="both", expand=True, padx=30, pady=25)

    # ---------- Helper tampilan ----------
    def _bersihkan_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def _judul_halaman(self, judul, subjudul):
        tk.Label(self.content, text=judul, bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        tk.Label(self.content, text=subjudul, bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 20))

    def _tombol(self, parent, teks, perintah, warna=None):
        return tk.Button(
            parent, text=teks, command=perintah, cursor="hand2",
            bg=warna or self.PRIMARY, fg="white", activebackground="#1D4ED8",
            activeforeground="white", relief="flat", bd=0,
            padx=16, pady=9, font=("Segoe UI", 9, "bold")
        )

    def _label_form(self, parent, teks):
        return tk.Label(parent, text=teks, bg=self.WHITE, fg=self.TEXT,
                        font=("Segoe UI", 9, "bold"))

    def tampilkan_halaman(self, halaman):
        self.halaman = halaman
        for key, btn in self.nav_buttons.items():
            btn.configure(bg="#243B59" if key == halaman else self.SIDEBAR)
        self._bersihkan_content()

        if halaman == "dashboard":
            self._halaman_dashboard()
        elif halaman == "mahasiswa":
            self._halaman_mahasiswa()
        elif halaman == "matkul":
            self._halaman_matkul()
        elif halaman == "krs":
            self._halaman_krs()
        elif halaman == "nilai":
            self._halaman_nilai()
        elif halaman == "riwayat":
            self._halaman_riwayat()

    def _kartu_statistik(self, parent, judul, nilai, catatan, warna):
        card = tk.Frame(parent, bg=self.WHITE, highlightthickness=1,
                        highlightbackground="#E6ECF3", padx=18, pady=16)
        card.pack(side="left", fill="both", expand=True, padx=(0, 13))
        tk.Label(card, text=judul.upper(), bg=self.WHITE, fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(card, text=str(nilai), bg=self.WHITE, fg=warna,
                 font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=(8, 1))
        tk.Label(card, text=catatan, bg=self.WHITE, fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")

    def _buat_tabel(self, parent, kolom, lebar=None):
        wrap = tk.Frame(parent, bg=self.WHITE, highlightthickness=1,
                        highlightbackground="#E6ECF3")
        wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrap, columns=kolom, show="headings")
        for i, kol in enumerate(kolom):
            tree.heading(kol, text=kol.replace("_", " ").upper())
            tree.column(kol, width=(lebar[i] if lebar else 130),
                        anchor="w", stretch=True)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True, padx=1, pady=1)
        scroll.pack(side="right", fill="y")
        tree.tag_configure("rendah", foreground="#DC2626")
        tree.tag_configure("baik", foreground="#15803D")
        return tree

    @staticmethod
    def _fmt_ipk(mhs):
        return "-" if mhs.ipk is None else f"{mhs.ipk:.2f}"

    @staticmethod
    def _tag_ipk(mhs):
        if mhs.ipk is None:
            return ()
        return ("baik",) if mhs.ipk >= 3.0 else (("rendah",) if mhs.ipk < 2.0 else ())

    def _opsi_mahasiswa(self):
        return [f"{m.nim} - {m.nama}" for m in self.sistem.daftar_mahasiswa.values()]

    def _opsi_matkul(self):
        return [f"{k.kode} - {k.nama} ({k.sks} SKS)" for k in self.sistem.daftar_matkul.values()]

    @staticmethod
    def _ambil_kode(teks):
        return teks.split(" - ")[0].strip() if teks else ""

    # ---------- Dashboard ----------
    def _halaman_dashboard(self):
        self._judul_halaman("Dashboard", "Ringkasan informasi mahasiswa dan akademik.")
        s = self.sistem
        total = len(s.daftar_mahasiswa)
        beasiswa = sum(1 for m in s.daftar_mahasiswa.values() if isinstance(m, MahasiswaBeasiswa))
        rata = s.rata_rata_ipk()

        cards = tk.Frame(self.content, bg=self.BG)
        cards.pack(fill="x", pady=(0, 22))
        self._kartu_statistik(cards, "Mahasiswa", total, "Total mahasiswa terdaftar", "#2563EB")
        self._kartu_statistik(cards, "Rata-rata IPK", "-" if rata is None else f"{rata:.2f}",
                              "Dari mahasiswa yang sudah dinilai", "#0F9F6E")
        self._kartu_statistik(cards, "Penerima Beasiswa", beasiswa, "Mahasiswa beasiswa aktif", "#DC6B35")
        self._kartu_statistik(cards, "Mata Kuliah", len(s.daftar_matkul), "Tersedia semester ini", "#7C3AED")

        section = tk.Frame(self.content, bg=self.BG)
        section.pack(fill="both", expand=True)
        top = tk.Frame(section, bg=self.BG)
        top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text="Daftar Mahasiswa", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(side="left")
        self._tombol(top, "Lihat Semua Mahasiswa",
                     lambda: self.tampilkan_halaman("mahasiswa")).pack(side="right")
        tree = self._buat_tabel(section, ("nim", "nama", "jurusan", "sks", "ipk", "status"),
                                (120, 220, 180, 60, 70, 130))
        for m in s.daftar_mahasiswa.values():
            tree.insert("", "end", values=(m.nim, m.nama, m.jurusan, m.total_sks,
                                           self._fmt_ipk(m), m.status_akademik()),
                        tags=self._tag_ipk(m))

    # ---------- Data Mahasiswa ----------
    def _halaman_mahasiswa(self):
        self._judul_halaman("Data Mahasiswa", "Kelola data mahasiswa: tambah, ubah, hapus, dan cari.")
        bar = tk.Frame(self.content, bg=self.BG)
        bar.pack(fill="x", pady=(0, 13))
        tk.Label(bar, text="Daftar mahasiswa", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(side="left")
        self._tombol(bar, "+ Tambah Mahasiswa", lambda: self._dialog_mahasiswa()).pack(side="right")
        self._tombol(bar, "Hapus", self._hapus_terpilih, "#DC2626").pack(side="right", padx=(0, 8))
        self._tombol(bar, "Ubah", self._ubah_terpilih, "#D97706").pack(side="right", padx=(0, 8))

        self.var_cari = tk.StringVar()
        cari = ttk.Entry(bar, textvariable=self.var_cari, width=24)
        cari.pack(side="right", padx=(0, 14))
        tk.Label(bar, text="Cari:", bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=(0, 6))
        self.var_cari.trace_add("write", lambda *_: self._refresh_tabel_mahasiswa())

        self.tree_mhs = self._buat_tabel(
            self.content, ("nim", "nama", "jurusan", "angkatan", "sks", "ipk", "beasiswa"),
            (110, 200, 170, 75, 55, 65, 120))
        self.tree_mhs.bind("<Double-1>", lambda _e: self._ubah_terpilih())
        self._refresh_tabel_mahasiswa()

    def _refresh_tabel_mahasiswa(self):
        if not hasattr(self, "tree_mhs") or not self.tree_mhs.winfo_exists():
            return
        kata = self.var_cari.get().strip().lower() if hasattr(self, "var_cari") else ""
        for item in self.tree_mhs.get_children():
            self.tree_mhs.delete(item)
        for m in self.sistem.daftar_mahasiswa.values():
            if kata and kata not in f"{m.nim} {m.nama} {m.jurusan}".lower():
                continue
            beasiswa = m.jenis_beasiswa if isinstance(m, MahasiswaBeasiswa) else "-"
            self.tree_mhs.insert(
                "", "end", iid=m.nim,
                values=(m.nim, m.nama, m.jurusan, m.angkatan, m.total_sks,
                        self._fmt_ipk(m), beasiswa),
                tags=self._tag_ipk(m))

    def _mahasiswa_terpilih(self):
        pilih = self.tree_mhs.selection()
        if not pilih:
            messagebox.showinfo("Pilih data", "Pilih mahasiswa pada tabel terlebih dahulu.", parent=self.root)
            return None
        return self.sistem.daftar_mahasiswa.get(pilih[0])

    def _ubah_terpilih(self):
        mhs = self._mahasiswa_terpilih()
        if mhs:
            self._dialog_mahasiswa(mhs)

    def _hapus_terpilih(self):
        mhs = self._mahasiswa_terpilih()
        if not mhs:
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus mahasiswa '{mhs.nama}'?", parent=self.root):
            sukses, pesan = self.sistem.hapus_mahasiswa(mhs.nim)
            self.tampilkan_halaman("mahasiswa")
            messagebox.showinfo("Berhasil" if sukses else "Gagal", pesan, parent=self.root)

    def _dialog_mahasiswa(self, mhs=None):
        edit = mhs is not None
        dialog = tk.Toplevel(self.root)
        dialog.title("Ubah Mahasiswa" if edit else "Tambah Mahasiswa")
        dialog.geometry("430x560")
        dialog.resizable(False, False)
        dialog.configure(bg=self.WHITE)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Ubah Data Mahasiswa" if edit else "Tambah Mahasiswa Baru",
                 bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=25, pady=(22, 5))
        tk.Label(dialog, text="Isi informasi mahasiswa di bawah ini.", bg=self.WHITE,
                 fg=self.MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=25, pady=(0, 12))

        fields = {}
        for key, label in [("nim", "NIM"), ("nama", "Nama lengkap"), ("angkatan", "Angkatan (tahun)")]:
            self._label_form(dialog, label).pack(anchor="w", padx=25, pady=(7, 4))
            entry = ttk.Entry(dialog)
            entry.pack(fill="x", padx=25)
            fields[key] = entry

        self._label_form(dialog, "Jurusan").pack(anchor="w", padx=25, pady=(7, 4))
        jurusan = ttk.Combobox(dialog, values=self.JURUSAN)
        jurusan.pack(fill="x", padx=25)

        beasiswa_var = tk.BooleanVar(value=False)
        chk = tk.Checkbutton(dialog, text="Mahasiswa penerima beasiswa",
                             variable=beasiswa_var, bg=self.WHITE, fg=self.TEXT,
                             activebackground=self.WHITE)
        chk.pack(anchor="w", padx=22, pady=12)
        self._label_form(dialog, "Jenis beasiswa (jika ada)").pack(anchor="w", padx=25, pady=(0, 4))
        beasiswa_entry = ttk.Entry(dialog)
        beasiswa_entry.pack(fill="x", padx=25)

        if edit:
            fields["nim"].insert(0, mhs.nim)
            fields["nim"].configure(state="disabled")
            fields["nama"].insert(0, mhs.nama)
            fields["angkatan"].insert(0, str(mhs.angkatan))
            jurusan.set(mhs.jurusan)
            if isinstance(mhs, MahasiswaBeasiswa):
                beasiswa_var.set(True)
                beasiswa_entry.insert(0, mhs.jenis_beasiswa)
            chk.configure(state="disabled")
            if not isinstance(mhs, MahasiswaBeasiswa):
                beasiswa_entry.configure(state="disabled")

        def simpan():
            nim = fields["nim"].get().strip()
            nama = fields["nama"].get().strip()
            jur = jurusan.get().strip()
            try:
                angkatan = int(fields["angkatan"].get())
                if not 1990 <= angkatan <= datetime.now().year:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Input tidak valid", "Angkatan harus berupa tahun yang valid.", parent=dialog)
                return
            if not nim or not nama or not jur:
                messagebox.showwarning("Data belum lengkap", "NIM, nama, dan jurusan wajib diisi.", parent=dialog)
                return
            if edit:
                sukses, pesan = self.sistem.ubah_mahasiswa(
                    mhs.nim, nama, jur, angkatan, beasiswa_entry.get().strip() or None)
            else:
                if not nim.isdigit():
                    messagebox.showerror("Input tidak valid", "NIM harus berupa angka.", parent=dialog)
                    return
                if beasiswa_var.get():
                    baru = MahasiswaBeasiswa(nim, nama, jur, angkatan,
                                             beasiswa_entry.get().strip() or "-")
                else:
                    baru = Mahasiswa(nim, nama, jur, angkatan)
                sukses, pesan = self.sistem.tambah_mahasiswa(baru)
            if not sukses:
                messagebox.showerror("Gagal", pesan, parent=dialog)
                return
            dialog.destroy()
            self.tampilkan_halaman("mahasiswa")
            messagebox.showinfo("Berhasil", pesan, parent=self.root)

        self._tombol(dialog, "Simpan Perubahan" if edit else "Simpan Mahasiswa",
                     simpan).pack(fill="x", padx=25, pady=(18, 22))

    # ---------- Mata Kuliah ----------
    def _halaman_matkul(self):
        self._judul_halaman("Mata Kuliah", "Daftar mata kuliah beserta SKS dan kuota kelas.")
        bar = tk.Frame(self.content, bg=self.BG)
        bar.pack(fill="x", pady=(0, 13))
        tk.Label(bar, text="Daftar mata kuliah", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(side="left")
        self._tombol(bar, "+ Tambah Mata Kuliah", self._dialog_matkul).pack(side="right")
        tree = self._buat_tabel(self.content, ("kode", "mata_kuliah", "sks", "peserta", "kuota", "status"),
                                (90, 260, 60, 80, 80, 120))
        for k in self.sistem.daftar_matkul.values():
            tree.insert("", "end", values=(k.kode, k.nama, k.sks, k.peserta, k.kuota,
                                           "Tersedia" if k.tersedia() else "Penuh"),
                        tags=("baik",) if k.tersedia() else ("rendah",))

    def _dialog_matkul(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Tambah Mata Kuliah")
        dialog.geometry("430x440")
        dialog.resizable(False, False)
        dialog.configure(bg=self.WHITE)
        dialog.transient(self.root)
        dialog.grab_set()
        tk.Label(dialog, text="Tambah Mata Kuliah", bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=25, pady=(22, 15))
        fields = {}
        for key, label in [("kode", "Kode mata kuliah"), ("nama", "Nama mata kuliah"),
                           ("sks", "Jumlah SKS"), ("kuota", "Kuota kelas")]:
            self._label_form(dialog, label).pack(anchor="w", padx=25, pady=(7, 4))
            entry = ttk.Entry(dialog)
            entry.pack(fill="x", padx=25)
            fields[key] = entry

        def simpan():
            kode = fields["kode"].get().strip().upper()
            nama = fields["nama"].get().strip()
            try:
                sks = int(fields["sks"].get())
                kuota = int(fields["kuota"].get())
                if sks < 1 or sks > 6 or kuota < 1:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Input tidak valid",
                                     "SKS harus 1-6 dan kuota minimal 1.", parent=dialog)
                return
            if not kode or not nama:
                messagebox.showwarning("Data belum lengkap", "Semua kolom wajib diisi.", parent=dialog)
                return
            sukses, pesan = self.sistem.tambah_matkul(MataKuliah(kode, nama, sks, kuota))
            if not sukses:
                messagebox.showerror("Gagal", pesan, parent=dialog)
                return
            dialog.destroy()
            self.tampilkan_halaman("matkul")
            messagebox.showinfo("Berhasil", pesan, parent=self.root)

        self._tombol(dialog, "Simpan Mata Kuliah", simpan).pack(fill="x", padx=25, pady=(20, 22))

    # ---------- KRS ----------
    def _halaman_krs(self):
        self._judul_halaman("Kartu Rencana Studi (KRS)",
                            f"Atur mata kuliah yang diambil mahasiswa (maks. {Mahasiswa.MAKS_SKS} SKS).")
        panel = tk.Frame(self.content, bg=self.WHITE, padx=25, pady=23,
                         highlightthickness=1, highlightbackground="#E6ECF3")
        panel.pack(fill="x", anchor="n")
        tk.Label(panel, text="Formulir KRS", bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 14))

        form = tk.Frame(panel, bg=self.WHITE)
        form.pack(fill="x")
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)
        self._label_form(form, "Mahasiswa").grid(row=0, column=0, sticky="w", pady=4)
        cb_mhs = ttk.Combobox(form, values=self._opsi_mahasiswa(), state="readonly")
        cb_mhs.grid(row=1, column=0, sticky="ew", padx=(0, 18), pady=(0, 12))
        self._label_form(form, "Mata kuliah").grid(row=0, column=1, sticky="w", pady=4)
        cb_mk = ttk.Combobox(form, values=self._opsi_matkul(), state="readonly")
        cb_mk.grid(row=1, column=1, sticky="ew", pady=(0, 12))

        info = tk.Label(panel, text="Pilih mahasiswa untuk melihat KRS-nya.",
                        bg=self.WHITE, fg=self.MUTED, font=("Segoe UI", 9))
        info.pack(anchor="w", pady=(0, 12))

        tree = None

        def refresh(*_):
            for item in tree.get_children():
                tree.delete(item)
            mhs = self.sistem.daftar_mahasiswa.get(self._ambil_kode(cb_mhs.get()))
            if not mhs:
                return
            info.configure(text=f"Total SKS diambil: {mhs.total_sks} / {Mahasiswa.MAKS_SKS}")
            for k in mhs.daftar_krs:
                tree.insert("", "end", values=(k.kode, k.nama, k.sks))

        def proses(ambil):
            nim = self._ambil_kode(cb_mhs.get())
            kode = self._ambil_kode(cb_mk.get())
            if not nim or not kode:
                messagebox.showwarning("Data belum lengkap",
                                       "Pilih mahasiswa dan mata kuliah.", parent=self.root)
                return
            fungsi = self.sistem.ambil_matkul if ambil else self.sistem.batal_matkul
            sukses, pesan = fungsi(nim, kode)
            if sukses:
                messagebox.showinfo("Berhasil", pesan, parent=self.root)
                refresh()
            else:
                messagebox.showerror("Gagal", pesan, parent=self.root)

        tombol = tk.Frame(panel, bg=self.WHITE)
        tombol.pack(anchor="w")
        self._tombol(tombol, "Ambil Mata Kuliah", lambda: proses(True), "#0F9F6E").pack(side="left")
        self._tombol(tombol, "Batalkan Mata Kuliah", lambda: proses(False), "#D97706").pack(side="left", padx=8)

        tk.Label(self.content, text="KRS Mahasiswa", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(20, 10))
        tree = self._buat_tabel(self.content, ("kode", "mata_kuliah", "sks"), (100, 320, 70))
        cb_mhs.bind("<<ComboboxSelected>>", refresh)

    # ---------- Nilai ----------
    def _halaman_nilai(self):
        self._judul_halaman("Input Nilai", "Masukkan nilai angka (0-100); IPK dihitung otomatis berdasarkan SKS.")
        panel = tk.Frame(self.content, bg=self.WHITE, padx=25, pady=23,
                         highlightthickness=1, highlightbackground="#E6ECF3")
        panel.pack(fill="x", anchor="n")
        tk.Label(panel, text="Formulir Nilai", bg=self.WHITE, fg=self.TEXT,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 14))

        form = tk.Frame(panel, bg=self.WHITE)
        form.pack(fill="x")
        for c in range(3):
            form.columnconfigure(c, weight=1)
        self._label_form(form, "Mahasiswa").grid(row=0, column=0, sticky="w", pady=4)
        cb_mhs = ttk.Combobox(form, values=self._opsi_mahasiswa(), state="readonly")
        cb_mhs.grid(row=1, column=0, sticky="ew", padx=(0, 18), pady=(0, 12))
        self._label_form(form, "Mata kuliah (dari KRS)").grid(row=0, column=1, sticky="w", pady=4)
        cb_mk = ttk.Combobox(form, state="readonly")
        cb_mk.grid(row=1, column=1, sticky="ew", padx=(0, 18), pady=(0, 12))
        self._label_form(form, "Nilai angka").grid(row=0, column=2, sticky="w", pady=4)
        ent_nilai = ttk.Entry(form)
        ent_nilai.grid(row=1, column=2, sticky="ew", pady=(0, 12))

        info = tk.Label(panel, text="Pilih mahasiswa untuk melihat nilainya.",
                        bg=self.WHITE, fg=self.MUTED, font=("Segoe UI", 9))
        info.pack(anchor="w", pady=(0, 12))

        tree = None

        def refresh(*_):
            for item in tree.get_children():
                tree.delete(item)
            mhs = self.sistem.daftar_mahasiswa.get(self._ambil_kode(cb_mhs.get()))
            if not mhs:
                return
            cb_mk.configure(values=[f"{k.kode} - {k.nama}" for k in mhs.daftar_krs])
            ipk = self._fmt_ipk(mhs)
            info.configure(text=f"IPK: {ipk}   •   Status: {mhs.status_akademik()}   •   "
                                f"SKS: {mhs.total_sks}")
            for k in mhs.daftar_krs:
                angka = mhs.nilai_angka(k.kode)
                tree.insert("", "end", values=(k.kode, k.nama, k.sks,
                                               "-" if angka is None else angka,
                                               mhs.huruf(k.kode)))

        def ganti_mhs(*_):
            cb_mk.set("")
            refresh()

        def proses():
            nim = self._ambil_kode(cb_mhs.get())
            kode = self._ambil_kode(cb_mk.get())
            if not nim or not kode:
                messagebox.showwarning("Data belum lengkap",
                                       "Pilih mahasiswa dan mata kuliah.", parent=self.root)
                return
            try:
                angka = float(ent_nilai.get().replace(",", "."))
            except ValueError:
                messagebox.showerror("Input tidak valid", "Nilai harus berupa angka.", parent=self.root)
                return
            sukses, pesan = self.sistem.input_nilai(nim, kode, angka)
            if sukses:
                messagebox.showinfo("Berhasil", pesan, parent=self.root)
                ent_nilai.delete(0, "end")
                refresh()
            else:
                messagebox.showerror("Gagal", pesan, parent=self.root)

        self._tombol(panel, "Simpan Nilai", proses, "#0F9F6E").pack(anchor="w")

        tk.Label(self.content, text="Transkrip Sementara", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(20, 10))
        tree = self._buat_tabel(self.content, ("kode", "mata_kuliah", "sks", "nilai", "huruf"),
                                (100, 300, 60, 80, 80))
        cb_mhs.bind("<<ComboboxSelected>>", ganti_mhs)

    # ---------- Riwayat ----------
    def _halaman_riwayat(self):
        self._judul_halaman("Riwayat Aktivitas", "Catatan perubahan data, KRS, dan input nilai.")
        tk.Label(self.content, text="Riwayat aktivitas", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 13))
        tree = self._buat_tabel(self.content, ("waktu", "nim", "mahasiswa", "aksi", "detail"),
                                (140, 110, 170, 110, 280))
        for item in reversed(self.sistem.riwayat):
            tree.insert("", "end", values=(item["waktu"], item["nim"], item["mahasiswa"],
                                           item["aksi"], item["detail"]))


# [1] OBJECT: root adalah objek Tk; AplikasiAkademik(...) juga dibuat sebagai objek.
def jalankan():
    root = tk.Tk()
    AplikasiAkademik(root)
    root.mainloop()


if __name__ == "__main__":
    jalankan()
