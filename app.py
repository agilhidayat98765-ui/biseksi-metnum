"""
app.py - Titik Masuk Aplikasi & Konfigurasi Flask
================================================
Aplikasi Web Metode Bagi Dua (Bisection Method)
Mata Kuliah: Metode Numerik - Teknik Informatika

Arsitektur: Clean Architecture dengan pemisahan concerns antara
Controller (routing HTTP), Service (logika matematika), dan Template (UI).
"""

from flask import Flask
from controllers.bisection_controller import bisection_bp

# ──────────────────────────────────────────────
# Inisialisasi Aplikasi Flask
# ──────────────────────────────────────────────
def create_app() -> Flask:
    """
    Factory function untuk membuat dan mengonfigurasi instance Flask.
    Pendekatan Application Factory memudahkan pengujian dan skalabilitas.
    """
    app = Flask(__name__)

    # Konfigurasi keamanan: secret key untuk session/flash messages
    app.config["SECRET_KEY"] = "metode-numerik-bisection-2024-secret"

    # Konfigurasi debug hanya aktif saat pengembangan
    app.config["DEBUG"] = True

    # Daftarkan Blueprint dari Controller
    app.register_blueprint(bisection_bp)

    return app


# ──────────────────────────────────────────────
# Titik Masuk Aplikasi
# ──────────────────────────────────────────────
if __name__ == "__main__":
    app = create_app()
    # Jalankan server pengembangan di port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
