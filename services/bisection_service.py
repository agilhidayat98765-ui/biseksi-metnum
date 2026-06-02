"""
services/bisection_service.py - Lapisan Layanan Logika Matematika
=================================================================
Berisi implementasi inti Metode Bagi Dua (Bisection Method).

Lapisan ini MURNI MATEMATIKA — tidak mengetahui apapun tentang HTTP,
Flask, atau antarmuka pengguna. Hal ini memastikan logika bisnis
dapat diuji secara mandiri (unit testing) dan digunakan kembali.

Persamaan yang digunakan: f(x) = x³ - 5x + 1
"""

import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple


# ──────────────────────────────────────────────
# Data Transfer Object (DTO) - Struktur Data Log Iterasi
# ──────────────────────────────────────────────
@dataclass
class IterasiLog:
    """
    Struktur data untuk menyimpan hasil satu iterasi Metode Bagi Dua.

    Atribut:
        nomor_iterasi  : Nomor urut iterasi (dimulai dari 1)
        batas_a        : Nilai batas bawah interval [a, b]
        batas_b        : Nilai batas atas interval [a, b]
        titik_c        : Titik tengah (midpoint) = (a + b) / 2
        f_dari_a       : Nilai f(a) pada iterasi ini
        f_dari_b       : Nilai f(b) pada iterasi ini
        f_dari_c       : Nilai f(c) pada titik tengah
        galat_mutlak   : |Error| = |c_baru - c_lama| / |c_baru| × 100%
                         (Galat relatif aproksimasi dalam persen)
    """
    nomor_iterasi: int
    batas_a: float
    batas_b: float
    titik_c: float
    f_dari_a: float
    f_dari_b: float
    f_dari_c: float
    galat_mutlak: Optional[float]  # None pada iterasi pertama

    def ke_dict(self) -> dict:
        """
        Konversi DTO ke dictionary dengan pembulatan 5 desimal
        untuk ditampilkan di tabel UI.
        """
        return {
            "iterasi"      : self.nomor_iterasi,
            "batas_a"      : round(self.batas_a, 5),
            "batas_b"      : round(self.batas_b, 5),
            "titik_c"      : round(self.titik_c, 5),
            "f_a"          : round(self.f_dari_a, 5),
            "f_b"          : round(self.f_dari_b, 5),
            "f_c"          : round(self.f_dari_c, 5),
            # Galat ditampilkan sebagai persentase dengan 5 desimal
            "galat_mutlak" : round(self.galat_mutlak, 5) if self.galat_mutlak is not None else "-",
        }


@dataclass
class HasilBisection:
    """
    Struktur data ringkasan hasil keseluruhan proses Metode Bagi Dua.

    Atribut:
        akar_aproksimasi  : Nilai akar yang ditemukan
        iterasi_terakhir  : Jumlah iterasi yang dijalankan
        galat_akhir       : Nilai galat pada iterasi terakhir
        konvergen         : Apakah metode berhasil konvergen
        log_iterasi       : Daftar lengkap semua log iterasi
    """
    akar_aproksimasi : float
    iterasi_terakhir : int
    galat_akhir      : Optional[float]
    konvergen        : bool
    log_iterasi      : List[IterasiLog] = field(default_factory=list)

    def ringkasan_ke_dict(self) -> dict:
        """Konversi ringkasan hasil ke dictionary untuk template."""
        return {
            "akar"           : round(self.akar_aproksimasi, 5),
            "total_iterasi"  : self.iterasi_terakhir,
            "galat_akhir"    : round(self.galat_akhir, 5) if self.galat_akhir else 0.0,
            "konvergen"      : self.konvergen,
            "tabel_iterasi"  : [log.ke_dict() for log in self.log_iterasi],
        }


# ──────────────────────────────────────────────
# Kelas Validasi Input
# ──────────────────────────────────────────────
class ValidatorBisection:
    """
    Validator keamanan server-side untuk semua input Metode Bagi Dua.
    Validasi dilakukan sebelum komputasi apapun dijalankan.
    """

    # Batas keamanan: mencegah infinite loop / serangan resource exhaustion
    MAKS_ITERASI_AMAN: int = 100
    MIN_ITERASI: int = 1

    @staticmethod
    def validasi_semua(
        batas_bawah: float,
        batas_atas: float,
        jumlah_iterasi: int,
        fungsi_f
    ) -> Tuple[bool, str]:
        """
        Jalankan semua validasi secara berurutan.

        Returns:
            Tuple (valid: bool, pesan_error: str)
            Jika valid=True, pesan_error akan berupa string kosong.
        """
        # [V-1] Validasi: batas bawah harus lebih kecil dari batas atas
        if batas_bawah >= batas_atas:
            return False, (
                f"Batas bawah (a={batas_bawah}) harus lebih kecil dari "
                f"batas atas (b={batas_atas})."
            )

        # [V-2] Validasi: jumlah iterasi minimal
        if jumlah_iterasi < ValidatorBisection.MIN_ITERASI:
            return False, (
                f"Jumlah iterasi minimal adalah {ValidatorBisection.MIN_ITERASI}."
            )

        # [V-3] Validasi keamanan: jumlah iterasi tidak boleh melebihi batas aman
        if jumlah_iterasi > ValidatorBisection.MAKS_ITERASI_AMAN:
            return False, (
                f"Jumlah iterasi tidak boleh melebihi {ValidatorBisection.MAKS_ITERASI_AMAN} "
                f"demi keamanan sistem."
            )

        # [V-4] Validasi Teorema Bisection: f(a) × f(b) < 0
        # Syarat wajib: tanda f(a) dan f(b) harus berbeda (ada akar di interval)
        fa = fungsi_f(batas_bawah)
        fb = fungsi_f(batas_atas)

        if fa * fb >= 0:
            return False, (
                f"Teorema Bisection tidak terpenuhi: f(a) × f(b) harus < 0. "
                f"Diperoleh f({batas_bawah}) = {round(fa, 5)} dan "
                f"f({batas_atas}) = {round(fb, 5)}, sehingga "
                f"f(a) × f(b) = {round(fa * fb, 5)} ≥ 0. "
                f"Ganti nilai interval [a, b] yang mengapit akar."
            )

        # Semua validasi lolos
        return True, ""


# ──────────────────────────────────────────────
# Kelas Utama: Layanan Metode Bagi Dua
# ──────────────────────────────────────────────
class LayananBisection:
    """
    Implementasi inti algoritma Metode Bagi Dua (Bisection Method).

    Metode Bagi Dua adalah algoritma pencarian akar yang bekerja dengan
    cara membagi interval [a, b] menjadi dua bagian secara berulang,
    kemudian memilih sub-interval yang mengandung akar fungsi.

    Persamaan yang diselesaikan: f(x) = x³ - 5x + 1
    """

    def __init__(self):
        """Inisialisasi layanan dengan definisi fungsi matematika."""
        self.validator = ValidatorBisection()

    @staticmethod
    def fungsi_f(x: float) -> float:
        """
        Definisi persamaan: f(x) = x³ - 5x + 1

        Parameter:
            x: Nilai titik yang akan dievaluasi

        Returns:
            Nilai f(x) = x**3 - 5*x + 1
        """
        return (x ** 3) - (5 * x) + 1

    def hitung_bisection(
        self,
        batas_bawah: float,
        batas_atas: float,
        jumlah_iterasi: int
    ) -> Tuple[bool, str, Optional[HasilBisection]]:
        """
        Fungsi utama: eksekusi algoritma Metode Bagi Dua.

        Alur Algoritma:
        ─────────────────────────────────────────────────────────
        1. Validasi semua input (keamanan & teorema bisection)
        2. Inisialisasi: a = batas_bawah, b = batas_atas
        3. Untuk setiap iterasi i = 1, 2, ..., n:
           a. Hitung titik tengah: c = (a + b) / 2
           b. Evaluasi f(a), f(b), f(c)
           c. Hitung galat mutlak (kecuali iterasi pertama)
           d. Tentukan sub-interval baru:
              - Jika f(a) × f(c) < 0 → akar ada di [a, c], set b = c
              - Jika f(b) × f(c) < 0 → akar ada di [c, b], set a = c
              - Jika f(c) = 0 → akar persis ditemukan, hentikan
           e. Simpan log iterasi
        4. Return hasil lengkap
        ─────────────────────────────────────────────────────────

        Parameters:
            batas_bawah    : Nilai a (batas bawah interval)
            batas_atas     : Nilai b (batas atas interval)
            jumlah_iterasi : Jumlah iterasi yang akan dijalankan

        Returns:
            Tuple (sukses: bool, pesan: str, hasil: HasilBisection | None)
        """
        # ── TAHAP 1: Validasi Input ──
        valid, pesan_error = self.validator.validasi_semua(
            batas_bawah, batas_atas, jumlah_iterasi, self.fungsi_f
        )
        if not valid:
            return False, pesan_error, None

        # ── TAHAP 2: Inisialisasi Variabel ──
        a: float = batas_bawah
        b: float = batas_atas
        titik_c_sebelumnya: Optional[float] = None
        daftar_log: List[IterasiLog] = []

        # ── TAHAP 3: Loop Iterasi Utama ──
        for i in range(1, jumlah_iterasi + 1):

            # [3a] Hitung titik tengah (midpoint)
            titik_c: float = (a + b) / 2.0

            # [3b] Evaluasi fungsi di ketiga titik
            f_a: float = self.fungsi_f(a)
            f_b: float = self.fungsi_f(b)
            f_c: float = self.fungsi_f(titik_c)

            # [3c] Hitung galat mutlak relatif (dalam persen)
            # Rumus: ea = |(c_baru - c_lama) / c_baru| × 100%
            # Iterasi pertama tidak memiliki galat (tidak ada c_lama)
            if titik_c_sebelumnya is not None and titik_c != 0:
                galat_mutlak: Optional[float] = (
                    abs((titik_c - titik_c_sebelumnya) / titik_c) * 100.0
                )
            else:
                galat_mutlak = None

            # [3e] Simpan log iterasi ke dalam daftar
            log_iterasi = IterasiLog(
                nomor_iterasi=i,
                batas_a=a,
                batas_b=b,
                titik_c=titik_c,
                f_dari_a=f_a,
                f_dari_b=f_b,
                f_dari_c=f_c,
                galat_mutlak=galat_mutlak,
            )
            daftar_log.append(log_iterasi)

            # [3d] Tentukan sub-interval baru untuk iterasi berikutnya
            if f_c == 0.0:
                # Akar tepat ditemukan — hentikan iterasi lebih awal
                break
            elif f_a * f_c < 0:
                # Akar berada di sub-interval kiri [a, c]
                b = titik_c
            else:
                # Akar berada di sub-interval kanan [c, b]
                a = titik_c

            # Perbarui titik tengah sebelumnya untuk kalkulasi galat berikutnya
            titik_c_sebelumnya = titik_c

        # ── TAHAP 4: Susun & Return Hasil ──
        log_terakhir = daftar_log[-1]
        hasil = HasilBisection(
            akar_aproksimasi=log_terakhir.titik_c,
            iterasi_terakhir=len(daftar_log),
            galat_akhir=log_terakhir.galat_mutlak,
            konvergen=True,
            log_iterasi=daftar_log,
        )

        pesan_sukses = (
            f"Perhitungan berhasil diselesaikan dalam {len(daftar_log)} iterasi."
        )
        return True, pesan_sukses, hasil
