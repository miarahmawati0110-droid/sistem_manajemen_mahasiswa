# Sistem Manajemen Mahasiswa — Praktikum OOP

Aplikasi desktop sederhana untuk mengelola data mahasiswa, mata kuliah, KRS, dan nilai. Dibuat menggunakan **Python 3** dan **Tkinter** (GUI desktop bawaan Python).

## Fitur aplikasi
- Dashboard: jumlah mahasiswa, rata-rata IPK, penerima beasiswa, dan jumlah mata kuliah.
- Data Mahasiswa: tambah, ubah (klik dua kali baris / tombol Ubah), hapus, dan cari (NIM / nama / jurusan).
- Mahasiswa reguler dan mahasiswa penerima beasiswa.
- Mata Kuliah: daftar mata kuliah, SKS, kuota, dan jumlah peserta.
- KRS: mengambil / membatalkan mata kuliah (maks. 24 SKS, kuota dicek otomatis).
- Input Nilai: nilai angka 0-100 -> huruf (A-E); IPK dihitung otomatis berdasarkan bobot SKS.
- Riwayat aktivitas: registrasi, ubah data, hapus, KRS, dan input nilai.

## Konsep OOP yang diterapkan
1. **Class dan Object:** class `MataKuliah`, `Mahasiswa`, `MahasiswaBeasiswa`, `SistemAkademik`, dan `AplikasiAkademik`; objek dibuat saat aplikasi berjalan.
2. **Attribute dan Method:** atribut contohnya `nim`, `nama`, `jurusan`; method contohnya `ambil_matkul()`, `beri_nilai()`, dan `tampilkan_info()`.
3. **Encapsulation:** KRS (`_krs`), nilai (`_nilai`), dan jumlah peserta (`_peserta`) disimpan sebagai atribut internal, dibaca lewat property (`ipk`, `total_sks`, `peserta`), dan diubah lewat method yang memvalidasi aturan.
4. **Inheritance:** `MahasiswaBeasiswa` mewarisi class `Mahasiswa`.
5. **Polymorphism:** `MahasiswaBeasiswa` menimpa method `tampilkan_info()` milik `Mahasiswa`.

## Peta penanda konsep OOP di dalam `main.py`

Cari komentar dengan nomor `[1]` sampai `[5]` di source code:

| Penanda | Konsep | Bagian kode yang perlu ditunjukkan |
|---|---|---|
| `[1]` | Class dan Object | Definisi `class MataKuliah`, `class Mahasiswa`, `class SistemAkademik`; pembuatan objek `Mahasiswa(...)`, `MataKuliah(...)`, dan `SistemAkademik(...)`. |
| `[2]` | Attribute dan Method | Atribut seperti `self.nim`, `self.nama`; method seperti `tersedia()` dan `tampilkan_info()`. |
| `[3]` | Encapsulation | Atribut internal `self._krs`, `self._nilai`, `self._peserta`, property `ipk` / `peserta`, serta method `ambil_matkul()` dan `beri_nilai()`. |
| `[4]` | Inheritance | `class MahasiswaBeasiswa(Mahasiswa)` dan pemanggilan `super().__init__(...)`. |
| `[5]` | Polymorphism | `MahasiswaBeasiswa` melakukan override pada method `tampilkan_info()` milik `Mahasiswa`. |

## Persyaratan
- Python 3.9 atau lebih baru.
- Tkinter (biasanya sudah termasuk dalam instalasi Python resmi di Windows).
- Tidak membutuhkan instalasi library pihak ketiga.

## Cara menjalankan di Windows / VS Code
1. Extract ZIP.
2. Buka folder project di VS Code.
3. Buka terminal pada folder project.
4. Jalankan:

   ```powershell
   python main.py
   ```

   Jika perintah `python` tidak dikenali, coba:

   ```powershell
   py main.py
   ```

5. Jendela aplikasi desktop akan terbuka. Gunakan menu di sidebar kiri untuk berpindah halaman.
