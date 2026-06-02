# 🔢 Kalkulator Metode Bagi Dua (Bisection Method)

### Aplikasi Web Flask — Metode Numerik, Teknik Informatika

---

## 📁 Struktur Folder (Clean Architecture)

```
bisection_app/
│
├── app.py                          ← Titik masuk & konfigurasi Flask
│
├── controllers/
│   ├── __init__.py
│   └── bisection_controller.py     ← Penanganan HTTP request & route mapping
│
├── services/
│   ├── __init__.py
│   └── bisection_service.py        ← Logika matematika murni Metode Bagi Dua
│
├── templates/
│   └── index.html                  ← Antarmuka pengguna (Tailwind CSS)
│
├── requirements.txt                ← Daftar dependensi Python
└── README.md                       ← Dokumentasi ini
```

---

## 🧩 Arsitektur Komponen

### Alur Request-Response

```
[Browser] ──POST /hitung──▶ [Controller]
                                │
                        Parsing & validasi tipe data
                                │
                        ──delegate──▶ [LayananBisection]
                                         │
                                 Validasi matematika
                                 (V1-V4 + Teorema Bisection)
                                         │
                                 Eksekusi algoritma loop
                                         │
                                 Return HasilBisection DTO
                                │
                        Konversi ke dict
                                │
                        ──render──▶ [index.html]
                                │
[Browser] ◀──Response HTML──────┘
```

### Lapisan Arsitektur

| Lapisan     | File                      | Tanggung Jawab                             |
| ----------- | ------------------------- | ------------------------------------------ |
| Entry Point | `app.py`                  | Konfigurasi Flask, registrasi Blueprint    |
| Controller  | `bisection_controller.py` | HTTP routing, parsing form, validasi tipe  |
| Service     | `bisection_service.py`    | Logika matematika, validasi bisection, DTO |
| Template    | `templates/index.html`    | Antarmuka pengguna responsif               |

---

## 🏷️ Konvensi Penamaan Variabel

| Variabel Python | Makna Matematika       | Representasi di Tabel UI |
| --------------- | ---------------------- | ------------------------ | --- | ------------- | --- | --- | ------ | ---------------- |
| `batas_bawah`   | a (lower bound)        | Batas a                  |
| `batas_atas`    | b (upper bound)        | Batas b                  |
| `titik_c`       | c = (a+b)/2 (midpoint) | Titik c                  |
| `f_dari_a`      | f(a)                   | f(a)                     |
| `f_dari_b`      | f(b)                   | f(b)                     |
| `f_dari_c`      | f(c)                   | f(c)                     |
| `galat_mutlak`  |                        | ea                       | =   | c*n - c*(n-1) | /   | c_n | × 100% | Galat \|ea\| (%) |
| `nomor_iterasi` | i                      | Iter.                    |

---

## 🛡️ Validasi Keamanan Server-Side

| Kode | Validasi                            | Pesan Error jika Gagal                        |
| ---- | ----------------------------------- | --------------------------------------------- |
| V-1  | a < b                               | Batas bawah harus lebih kecil dari batas atas |
| V-2  | iterasi ≥ 1                         | Minimal 1 iterasi                             |
| V-3  | iterasi ≤ 100 (batas aman)          | Tidak boleh melebihi 100 iterasi              |
| V-4  | f(a) × f(b) < 0 (Teorema Bisection) | Tanda f(a) dan f(b) harus berbeda             |

---

## 📦 Struktur DTO (Data Transfer Object)

```python
# Satu baris di tabel iterasi
{
    "iterasi"      : 1,        # Nomor iterasi
    "batas_a"      : 0.00000,  # Nilai a (5 desimal)
    "batas_b"      : 1.00000,  # Nilai b (5 desimal)
    "titik_c"      : 0.50000,  # Titik tengah c (5 desimal)
    "f_a"          : 1.00000,  # f(a) (5 desimal)
    "f_b"          : -3.00000, # f(b) (5 desimal)
    "f_c"          : -1.37500, # f(c) (5 desimal)
    "galat_mutlak" : "-"       # "-" untuk iterasi pertama, float% berikutnya
}
```

---

## 🚀 Cara Menjalankan Aplikasi

```bash
# 1. Masuk ke direktori proyek
cd tugas_metnum

# 2. (Opsional) Buat virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Install dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
python app.py

# 5. Buka browser di:
#    http://localhost:5000
```

---

## 📐 Persamaan & Nilai Default

- **Persamaan:** `f(x) = x³ − 5x + 1`
- **Batas bawah (a):** `0`
- **Batas atas (b):** `1`
- **Jumlah iterasi:** `5`
- **Presisi tampilan:** 5 angka desimal

---

_Proyek Metode Numerik — Teknik Informatika_
