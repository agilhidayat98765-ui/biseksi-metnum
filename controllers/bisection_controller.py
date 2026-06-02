"""
controllers/bisection_controller.py - Lapisan Controller HTTP
============================================================
Menangani semua permintaan HTTP dan menjembatani antara
antarmuka pengguna (Template) dengan logika bisnis (Service).

Tanggung jawab Controller:
  1. Menerima dan mem-parsing data dari form HTML
  2. Melakukan validasi tipe data awal (parse float/int)
  3. Mendelegasikan komputasi ke LayananBisection
  4. Mengemas hasil untuk dikirim ke template
  5. TIDAK berisi logika matematika apapun
"""

from flask import Blueprint, render_template, request
from services.bisection_service import LayananBisection

# ──────────────────────────────────────────────
# Inisialisasi Blueprint
# ──────────────────────────────────────────────
# Blueprint memungkinkan modularisasi route tanpa bergantung pada app utama
bisection_bp = Blueprint(
    name="bisection",
    import_name=__name__,
    template_folder="../templates",  # Relatif terhadap lokasi file ini
)

# Instansiasi service layer (dependency injection sederhana)
layanan_bisection = LayananBisection()

# ──────────────────────────────────────────────
# Nilai Default Form (Pre-filled)
# ──────────────────────────────────────────────
NILAI_DEFAULT = {
    "batas_bawah" : 0.0,   # a = 0 (batas bawah interval)
    "batas_atas"  : 1.0,   # b = 1 (batas atas interval)
    "max_iterasi" : 5,     # Minimum 5 iterasi sesuai persyaratan
}


# ──────────────────────────────────────────────
# Route: Halaman Utama (GET)
# ──────────────────────────────────────────────
@bisection_bp.route("/", methods=["GET"])
def halaman_utama():
    """
    Menampilkan halaman utama dengan form input yang sudah terisi nilai default.
    Tidak ada komputasi yang dijalankan pada request GET.
    """
    return render_template(
        "index.html",
        nilai_form=NILAI_DEFAULT,
        hasil=None,
        pesan_error=None,
        pesan_sukses=None,
    )


# ──────────────────────────────────────────────
# Route: Proses Perhitungan (POST)
# ──────────────────────────────────────────────
@bisection_bp.route("/hitung", methods=["POST"])
def proses_perhitungan():
    """
    Menerima data form, memvalidasi tipe, mendelegasikan ke service,
    dan mengembalikan hasil ke template untuk ditampilkan.

    Alur Request-Response:
    ──────────────────────────────────────────────────────────────
    [Browser] ──POST──▶ [Controller] ──delegate──▶ [Service]
                           │                          │
                           │◀──── hasil/error ────────┘
                           │
                           └──render──▶ [Template index.html]
    ──────────────────────────────────────────────────────────────
    """
    # ── Langkah 1: Ambil data mentah dari form ──
    raw_a     = request.form.get("batas_bawah", "").strip()
    raw_b     = request.form.get("batas_atas", "").strip()
    raw_iter  = request.form.get("max_iterasi", "").strip()

    # Simpan nilai form untuk ditampilkan kembali (user experience)
    nilai_form_kembali = {
        "batas_bawah" : raw_a,
        "batas_atas"  : raw_b,
        "max_iterasi" : raw_iter,
    }

    # ── Langkah 2: Validasi & Konversi Tipe Data ──
    try:
        batas_bawah  = float(raw_a)
        batas_atas   = float(raw_b)
    except (ValueError, TypeError):
        return render_template(
            "index.html",
            nilai_form=nilai_form_kembali,
            hasil=None,
            pesan_error=(
                "Input tidak valid: Nilai batas a dan b harus berupa angka "
                "(contoh: 0, 1, -2.5). Pastikan tidak ada karakter selain angka."
            ),
            pesan_sukses=None,
        )

    try:
        max_iterasi = int(raw_iter)
    except (ValueError, TypeError):
        return render_template(
            "index.html",
            nilai_form=nilai_form_kembali,
            hasil=None,
            pesan_error=(
                "Input tidak valid: Jumlah iterasi harus berupa bilangan bulat "
                "positif (contoh: 5, 10, 20)."
            ),
            pesan_sukses=None,
        )

    # ── Langkah 3: Delegasikan ke Service Layer ──
    sukses, pesan, hasil_bisection = layanan_bisection.hitung_bisection(
        batas_bawah=batas_bawah,
        batas_atas=batas_atas,
        jumlah_iterasi=max_iterasi,
    )

    # ── Langkah 4: Tangani Hasil dari Service ──
    if not sukses:
        # Service mengembalikan error (validasi matematika gagal)
        return render_template(
            "index.html",
            nilai_form=nilai_form_kembali,
            hasil=None,
            pesan_error=pesan,
            pesan_sukses=None,
        )

    # Konversi hasil ke dictionary untuk konsumsi template
    data_hasil = hasil_bisection.ringkasan_ke_dict()

    return render_template(
        "index.html",
        nilai_form=nilai_form_kembali,
        hasil=data_hasil,
        pesan_error=None,
        pesan_sukses=pesan,
    )
