"""
web_app.py - Server Web Lokal untuk Aplikasi Kelola Uang.
Menyajikan antarmuka web (web_ui.html) di browser dan menghubungkannya
dengan users.json serta keuangan.json menggunakan modul bawaan Python.
"""
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import secrets
import threading
import webbrowser

from analisa import total_pengeluaran
from login import _buat_hash, _cocok, muat_akun, simpan_akun
from main import muat_data_pengguna, simpan_data_pengguna
from pengeluaran_dan_pemasukan import KATEGORI

DIR_PROYEK = os.path.dirname(os.path.abspath(__file__))
FILE_HTML = os.path.join(DIR_PROYEK, "web_ui.html")
HOST = "127.0.0.1"
PORT = 8080

SESI_AKTIF = {}
KUNCI_SESI = threading.Lock()


def _parse_nominal(nilai):
    """Validasi nominal harus bilangan bulat > 0."""
    if isinstance(nilai, (int, float)) and not isinstance(nilai, bool):
        angka = int(nilai)
        return angka if angka > 0 else None
    if isinstance(nilai, str):
        bersih = nilai.strip().lower().replace("rp", "").replace(".", "").replace(",", "").replace(" ", "")
        if bersih.isdigit():
            angka = int(bersih)
            return angka if angka > 0 else None
    return None


class KelolaUangHandler(BaseHTTPRequestHandler):
    """Handler HTTP untuk halaman web dan endpoint API JSON."""

    def log_message(self, format, *args):
        # Ringkas log agar terminal tetap bersih
        return

    def _kirim_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _baca_json(self):
        panjang = int(self.headers.get("Content-Length", 0))
        if panjang <= 0:
            return {}
        mentah = self.rfile.read(panjang)
        try:
            data = json.loads(mentah.decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except (ValueError, UnicodeDecodeError):
            return {}

    def _ambil_username(self):
        auth = self.headers.get("Authorization", "")
        token = auth.replace("Bearer ", "").strip() if auth.startswith("Bearer ") else ""
        with KUNCI_SESI:
            return SESI_AKTIF.get(token), token

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            if not os.path.exists(FILE_HTML):
                self._kirim_json(404, {"ok": False, "pesan": "File web_ui.html tidak ditemukan."})
                return
            with open(FILE_HTML, "rb") as f:
                konten = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(konten)))
            self.end_headers()
            self.wfile.write(konten)
            return

        if self.path == "/api/data":
            username, _ = self._ambil_username()
            if not username:
                self._kirim_json(401, {"ok": False, "pesan": "Sesi tidak valid. Silakan login kembali."})
                return
            data = muat_data_pengguna(username)
            self._kirim_json(
                200,
                {
                    "ok": True,
                    "username": username,
                    "kategori": KATEGORI,
                    "data": data,
                    "total_pengeluaran": total_pengeluaran(data),
                },
            )
            return

        self._kirim_json(404, {"ok": False, "pesan": "Endpoint tidak ditemukan."})

    def do_POST(self):
        payload = self._baca_json()

        if self.path == "/api/login":
            user = str(payload.get("username", "")).strip()
            pw = str(payload.get("password", "")).strip()
            if not user or not pw:
                self._kirim_json(400, {"ok": False, "pesan": "Username dan password wajib diisi."})
                return
            akun = muat_akun()
            if user in akun and _cocok(akun[user], pw):
                token = secrets.token_hex(24)
                with KUNCI_SESI:
                    SESI_AKTIF[token] = user
                data = muat_data_pengguna(user)
                self._kirim_json(
                    200,
                    {
                        "ok": True,
                        "token": token,
                        "username": user,
                        "kategori": KATEGORI,
                        "data": data,
                    },
                )
                return
            self._kirim_json(401, {"ok": False, "pesan": "Username atau password salah."})
            return

        if self.path == "/api/register":
            user = str(payload.get("username", "")).strip()
            pw = str(payload.get("password", "")).strip()
            if not user or not pw:
                self._kirim_json(400, {"ok": False, "pesan": "Username dan password tidak boleh kosong."})
                return
            akun = muat_akun()
            if user in akun:
                self._kirim_json(409, {"ok": False, "pesan": "Username sudah terdaftar."})
                return
            akun[user] = _buat_hash(pw)
            try:
                simpan_akun(akun)
            except OSError:
                self._kirim_json(500, {"ok": False, "pesan": "Gagal menyimpan akun ke users.json."})
                return
            self._kirim_json(200, {"ok": True, "pesan": f"Akun '{user}' berhasil didaftarkan. Silakan login."})
            return

        if self.path == "/api/logout":
            _, token = self._ambil_username()
            with KUNCI_SESI:
                SESI_AKTIF.pop(token, None)
            self._kirim_json(200, {"ok": True})
            return

        username, _ = self._ambil_username()
        if not username:
            self._kirim_json(401, {"ok": False, "pesan": "Sesi berakhir. Silakan login kembali."})
            return

        data = muat_data_pengguna(username)

        if self.path == "/api/pemasukan":
            nominal = _parse_nominal(payload.get("nominal"))
            if nominal is None:
                self._kirim_json(400, {"ok": False, "pesan": "Nominal harus angka lebih dari 0."})
                return
            catatan = str(payload.get("catatan", "")).strip()
            data["saldo"] += nominal
            data["pemasukan"] += nominal
            data.setdefault("riwayat", []).append(
                {
                    "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tipe": "pemasukan",
                    "kategori": "Pemasukan",
                    "nominal": nominal,
                    "catatan": catatan,
                }
            )
            simpan_data_pengguna(username, data)
            self._kirim_json(200, {"ok": True, "pesan": "Pemasukan berhasil ditambahkan.", "data": data})
            return

        if self.path == "/api/pengeluaran":
            nominal = _parse_nominal(payload.get("nominal"))
            kategori = str(payload.get("kategori", "Lain-lain")).strip()
            catatan = str(payload.get("catatan", "")).strip()
            if nominal is None:
                self._kirim_json(400, {"ok": False, "pesan": "Nominal harus angka lebih dari 0."})
                return
            if data["saldo"] <= 0 or nominal > data["saldo"]:
                self._kirim_json(400, {"ok": False, "pesan": "Saldo tidak mencukupi untuk pengeluaran ini."})
                return

            rincian = data.setdefault("rincian_pengeluaran", {})
            rincian[kategori] = rincian.get(kategori, 0) + nominal
            data["saldo"] -= nominal
            data["pengeluaran"] += nominal
            data.setdefault("riwayat", []).append(
                {
                    "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tipe": "pengeluaran",
                    "kategori": kategori,
                    "nominal": nominal,
                    "catatan": catatan,
                }
            )
            simpan_data_pengguna(username, data)

            peringatan = None
            batas = data.get("budget", {}).get(kategori, 0)
            if batas > 0 and rincian[kategori] > batas:
                peringatan = f"Pengeluaran '{kategori}' telah melebihi batas anggaran!"
            elif batas > 0 and rincian[kategori] >= batas * 0.8:
                peringatan = f"Pengeluaran '{kategori}' sudah mencapai {rincian[kategori] / batas * 100:.0f}% anggaran."

            self._kirim_json(
                200,
                {
                    "ok": True,
                    "pesan": "Pengeluaran berhasil dicatat.",
                    "peringatan": peringatan,
                    "data": data,
                },
            )
            return

        if self.path == "/api/alokasi":
            aksi = payload.get("aksi")
            kunci = payload.get("kunci")
            nominal = _parse_nominal(payload.get("nominal"))
            if kunci not in ("tabungan", "uang_darurat") or nominal is None:
                self._kirim_json(400, {"ok": False, "pesan": "Data alokasi atau nominal tidak valid."})
                return

            label = "Tabungan" if kunci == "tabungan" else "Uang Darurat"
            if aksi == "alokasi":
                if nominal > data["saldo"]:
                    self._kirim_json(400, {"ok": False, "pesan": "Saldo utama tidak mencukupi."})
                    return
                data["saldo"] -= nominal
                data[kunci] += nominal
                pesan = f"Berhasil mengalokasikan dana ke {label}."
            elif aksi == "tarik":
                if nominal > data.get(kunci, 0):
                    self._kirim_json(400, {"ok": False, "pesan": f"Dana {label} tidak mencukupi."})
                    return
                data[kunci] -= nominal
                data["saldo"] += nominal
                pesan = f"Berhasil menarik dana dari {label} ke Saldo."
            elif aksi == "target":
                k_target = "target_tabungan" if kunci == "tabungan" else "target_uang_darurat"
                data[k_target] = nominal
                pesan = f"Target {label} berhasil diperbarui."
            else:
                self._kirim_json(400, {"ok": False, "pesan": "Aksi tidak dikenali."})
                return

            simpan_data_pengguna(username, data)
            self._kirim_json(200, {"ok": True, "pesan": pesan, "data": data})
            return

        if self.path == "/api/budget":
            kategori = str(payload.get("kategori", "")).strip()
            nominal = _parse_nominal(payload.get("nominal"))
            if not kategori or nominal is None:
                self._kirim_json(400, {"ok": False, "pesan": "Kategori dan nominal anggaran harus valid."})
                return
            data.setdefault("budget", {})[kategori] = nominal
            simpan_data_pengguna(username, data)
            self._kirim_json(200, {"ok": True, "pesan": f"Anggaran '{kategori}' berhasil disimpan.", "data": data})
            return

        if self.path == "/api/riwayat/hapus":
            idx = payload.get("index")
            riwayat = data.get("riwayat", [])
            if not isinstance(idx, int) or not (0 <= idx < len(riwayat)):
                self._kirim_json(400, {"ok": False, "pesan": "Indeks transaksi tidak valid."})
                return

            item = riwayat[idx]
            nominal = item.get("nominal", 0)
            tipe = item.get("tipe")
            kat = item.get("kategori", "Lain-lain")

            if tipe == "pemasukan":
                if data["saldo"] < nominal:
                    self._kirim_json(
                        400,
                        {"ok": False, "pesan": "Saldo saat ini lebih kecil dari nominal pemasukan tersebut."},
                    )
                    return
                data["saldo"] -= nominal
                data["pemasukan"] = max(0, data["pemasukan"] - nominal)
            elif tipe == "pengeluaran":
                data["saldo"] += nominal
                data["pengeluaran"] = max(0, data["pengeluaran"] - nominal)
                rincian = data.setdefault("rincian_pengeluaran", {})
                rincian[kat] = max(0, rincian.get(kat, 0) - nominal)

            riwayat.pop(idx)
            simpan_data_pengguna(username, data)
            self._kirim_json(200, {"ok": True, "pesan": "Transaksi dihapus dan saldo diperbarui.", "data": data})
            return

        if self.path == "/api/password":
            lama = str(payload.get("password_lama", "")).strip()
            baru = str(payload.get("password_baru", "")).strip()
            if not lama or not baru:
                self._kirim_json(400, {"ok": False, "pesan": "Password lama dan baru wajib diisi."})
                return
            akun = muat_akun()
            if username not in akun or not _cocok(akun[username], lama):
                self._kirim_json(401, {"ok": False, "pesan": "Password lama salah."})
                return
            akun[username] = _buat_hash(baru)
            try:
                simpan_akun(akun)
            except OSError:
                self._kirim_json(500, {"ok": False, "pesan": "Gagal menyimpan password baru."})
                return
            self._kirim_json(200, {"ok": True, "pesan": "Password berhasil diperbarui."})
            return

        self._kirim_json(404, {"ok": False, "pesan": "Endpoint tidak ditemukan."})


def jalankan_server():
    """Jalankan server web lokal dan buka browser secara otomatis."""
    server = ThreadingHTTPServer((HOST, PORT), KelolaUangHandler)
    url = f"http://{HOST}:{PORT}"
    print(f"Server Kelola Uang berjalan di: {url}")
    print("Tekan Ctrl+C di terminal untuk menghentikan server.")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    jalankan_server()
