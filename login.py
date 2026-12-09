"""
File users.json dicari di folder yang SAMA dengan login.py.
Bisa membaca dua format isi users.json:
  1) {"budi": "1234"}                                  (password teks biasa)
  2) {"budi": {"salt": "...", "hash": "..."}}          (hasil aplikasi versi sebelumnya)
"""
import hashlib
import hmac
import json
import os

FILE_AKUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")
ITERASI_HASH = 100_000


# ------------------------------------------------------------ baca / simpan
def muat_akun():
    """Baca users.json -> dictionary akun. Return {} jika belum ada / rusak."""
    if not os.path.exists(FILE_AKUN):
        return {}
    try:
        with open(FILE_AKUN, encoding="utf-8") as f:
            akun = json.load(f)
        if not isinstance(akun, dict):
            raise ValueError("format tidak sesuai")
        return akun
    except (ValueError, OSError):
        # File rusak: dicadangkan supaya tidak tertimpa, lalu mulai dari kosong
        print("Peringatan: users.json rusak, dicadangkan sebagai users.json.rusak")
        try:
            os.replace(FILE_AKUN, FILE_AKUN + ".rusak")
        except OSError:
            pass
        return {}


def simpan_akun(akun):
    """Simpan dictionary akun ke users.json (tulis ke file sementara dulu)."""
    sementara = FILE_AKUN + ".tmp"
    with open(sementara, "w", encoding="utf-8") as f:
        json.dump(akun, f, indent=2)
    os.replace(sementara, FILE_AKUN)


def _sinkron(akun):
    """Masukkan isi users.json ke dictionary akun (tanpa menimpa yang sudah ada)."""
    for username, tersimpan in muat_akun().items():
        akun.setdefault(username, tersimpan)


def _cocok(tersimpan, password):
    """Cek password terhadap data tersimpan (teks biasa atau salt+hash)."""
    if isinstance(tersimpan, str):
        return tersimpan == password
    if isinstance(tersimpan, dict) and "salt" in tersimpan and "hash" in tersimpan:
        try:
            salt = bytes.fromhex(tersimpan["salt"])
        except ValueError:
            return False
        hasil = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERASI_HASH)
        return hmac.compare_digest(hasil.hex(), str(tersimpan["hash"]))
    return False


def _buat_hash(password):
    """Buat dictionary {salt, hash} menggunakan PBKDF2-HMAC-SHA256."""
    salt = os.urandom(16)
    hasil = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERASI_HASH)
    return {"salt": salt.hex(), "hash": hasil.hex()}


# ------------------------------------------------------------------- daftar
def daftar(akun):
    """
    Minta input username & password baru, simpan ke dictionary akun
    DAN ke users.json (ter-hash dengan PBKDF2-HMAC-SHA256).

    Return:
        True  -> akun berhasil didaftarkan
        False -> gagal (kosong / username sudah terdaftar / gagal menyimpan)
    """
    _sinkron(akun)  # pastikan akun lama di users.json ikut terbaca (tidak tertimpa)

    username = input("Username baru : ").strip()
    password = input("Password baru : ").strip()

    if not username or not password:
        print("Username dan password tidak boleh kosong")
        return False

    if username in akun:
        print("Username sudah terdaftar")
        return False

    akun[username] = _buat_hash(password)
    try:
        simpan_akun(akun)
    except OSError:
        del akun[username]
        print("Gagal menyimpan akun ke users.json")
        return False

    print("Pendaftaran berhasil")
    return True


def ganti_password(akun, username):
    """Ubah password untuk `username` yang sedang login."""
    _sinkron(akun)
    if username not in akun:
        print("Akun tidak ditemukan.")
        return False

    password_lama = input("Password lama : ").strip()
    if not _cocok(akun[username], password_lama):
        print("Password lama salah.")
        return False

    password_baru = input("Password baru : ").strip()
    if not password_baru:
        print("Password baru tidak boleh kosong.")
        return False

    data_lama = akun[username]
    akun[username] = _buat_hash(password_baru)
    try:
        simpan_akun(akun)
    except OSError:
        akun[username] = data_lama
        print("Gagal menyimpan password baru ke users.json.")
        return False

    print("Password berhasil diperbarui.")
    return True


# -------------------------------------------------------------------- login
def login_user(akun):
    """
    Minta input username & password, cek ke dictionary akun (yang sudah
    disinkronkan dengan users.json).

    Return:
        str  -> username jika login berhasil
        None -> gagal (menampilkan "Username atau password salah")
    """
    _sinkron(akun)

    username = input("Username : ").strip()
    password = input("Password : ").strip()

    if username in akun and _cocok(akun[username], password):
        print("Login berhasil")
        return username

    print("Username atau password salah")
    return None


def login(akun):
    """
    Minta input username & password, cek ke dictionary akun (yang sudah
    disinkronkan dengan users.json).

    Return:
        True  -> username dan password benar
        False -> salah (menampilkan "Username atau password salah")
    """
    return login_user(akun) is not None


# ---------------------------------------------------------------------------
# Kode tes: hanya jalan kalau file ini dijalankan langsung (python login.py),
# TIDAK jalan saat di-import dari main.py.
# Tes memakai file sementara, jadi users.json aslimu tidak tersentuh.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import tempfile
    from unittest.mock import patch

    def jalankan(fungsi, akun, inputs):
        """Jalankan fungsi dengan input palsu, kembalikan hasilnya."""
        with patch("builtins.input", side_effect=inputs):
            return fungsi(akun)

    with tempfile.TemporaryDirectory() as folder_tes:
        FILE_AKUN = os.path.join(folder_tes, "users.json")  # arahkan ke file sementara

        print("--- Belum ada users.json ---")
        assert jalankan(login, {}, ["budi", "1234"]) is False

        print("\n--- Tes daftar ---")
        akun_uji = {}
        assert jalankan(daftar, akun_uji, ["budi", "1234"]) is True
        assert isinstance(akun_uji["budi"], dict)
        assert "salt" in akun_uji["budi"] and "hash" in akun_uji["budi"]
        with open(FILE_AKUN, encoding="utf-8") as f:
            tersimpan_file = json.load(f)
            assert tersimpan_file == akun_uji                # tersimpan di file

        assert jalankan(daftar, akun_uji, ["budi", "9999"]) is False   # username dobel
        assert muat_akun() == akun_uji                                   # tidak tertimpa
        assert jalankan(daftar, akun_uji, ["", "1234"]) is False        # username kosong
        assert jalankan(daftar, akun_uji, ["ani", ""]) is False         # password kosong

        print("\n--- Tes login ---")
        assert jalankan(login, akun_uji, ["budi", "1234"]) is True      # benar
        assert jalankan(login, akun_uji, ["budi", "salah"]) is False    # password salah
        assert jalankan(login, akun_uji, ["tidakada", "1234"]) is False  # user tidak ada

        print("\n--- Tes ganti password ---")
        assert jalankan(lambda a: ganti_password(a, "budi"), akun_uji, ["salah", "5678"]) is False
        assert jalankan(lambda a: ganti_password(a, "budi"), akun_uji, ["1234", "5678"]) is True
        assert jalankan(login, akun_uji, ["budi", "5678"]) is True
        assert jalankan(lambda a: ganti_password(a, "budi"), akun_uji, ["5678", "1234"]) is True

        print("\n--- Tes 'program ditutup lalu dibuka lagi' ---")
        akun_baru = {}                                   # memori kosong, seperti program baru
        assert jalankan(login, akun_baru, ["budi", "1234"]) is True

        print("\n--- Tes daftar akun kedua tidak menghapus akun lama ---")
        assert jalankan(daftar, {}, ["ani", "abcd"]) is True            # akun={} tapi file berisi budi
        assert set(muat_akun()) == {"budi", "ani"}

        print("\n--- Tes format lama (salt + hash dari aplikasi sebelumnya) ---")
        salt = bytes.fromhex("00112233445566778899aabbccddeeff")
        hash_lama = hashlib.pbkdf2_hmac("sha256", b"rahasia1", salt, ITERASI_HASH).hex()
        simpan_akun({"dina": {"salt": salt.hex(), "hash": hash_lama}})
        assert jalankan(login, {}, ["dina", "rahasia1"]) is True
        assert jalankan(login, {}, ["dina", "salah"]) is False

        print("\n--- Tes users.json rusak ---")
        with open(FILE_AKUN, "w", encoding="utf-8") as f:
            f.write("{bukan json")
        assert jalankan(login, {}, ["budi", "1234"]) is False           # tidak crash
        assert os.path.exists(FILE_AKUN + ".rusak")                     # dicadangkan

    print("\nSemua tes lolos!")
