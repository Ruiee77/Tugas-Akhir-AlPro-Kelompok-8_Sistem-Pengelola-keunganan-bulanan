
import json
import os

from analisa import menu_analisa, menu_grafik
from login import daftar, ganti_password, login_user
from menu_nadib_apdet import menu_sisa_uang
from pengeluaran_dan_pemasukan import (
    buat_data,
    menu_budget,
    menu_pemasukan,
    menu_pengeluaran,
    menu_riwayat,
    rp,
)

BATAS_INPUT_SALAH = 3   # salah pilih menu 3x berturut-turut -> keluar otomatis
BATAS_LOGIN_SALAH = 3   # salah login 3x berturut-turut -> kembali ke menu awal
FILE_KEUANGAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keuangan.json")


# ---------------------------------------------------- SIMPAN / MUAT DATA USER
def _normalisasi_data(mentah):
    """Pastikan struktur data user lengkap sesuai buat_data()."""
    standar = buat_data()
    if not isinstance(mentah, dict):
        return standar

    for kunci in (
        "saldo",
        "pemasukan",
        "pengeluaran",
        "tabungan",
        "uang_darurat",
        "target_tabungan",
        "target_uang_darurat",
    ):
        nilai = mentah.get(kunci, 0)
        if isinstance(nilai, (int, float)):
            standar[kunci] = nilai

    for kunci_dict in ("rincian_pengeluaran", "budget"):
        isi_mentah = mentah.get(kunci_dict)
        if isinstance(isi_mentah, dict):
            for kategori, nilai in isi_mentah.items():
                if isinstance(nilai, (int, float)):
                    standar[kunci_dict][kategori] = nilai

    riwayat_mentah = mentah.get("riwayat")
    if isinstance(riwayat_mentah, list):
        standar["riwayat"] = [item for item in riwayat_mentah if isinstance(item, dict)]

    return standar


def muat_semua_keuangan():
    """Baca keuangan.json -> dictionary {username: data}. Return {} jika belum ada / rusak."""
    if not os.path.exists(FILE_KEUANGAN):
        return {}
    try:
        with open(FILE_KEUANGAN, encoding="utf-8") as f:
            semua = json.load(f)
        if not isinstance(semua, dict):
            raise ValueError("format tidak sesuai")
        return semua
    except (ValueError, OSError):
        print("Peringatan: keuangan.json rusak, dicadangkan sebagai keuangan.json.rusak")
        try:
            os.replace(FILE_KEUANGAN, FILE_KEUANGAN + ".rusak")
        except OSError:
            pass
        return {}


def simpan_semua_keuangan(semua):
    """Simpan dictionary data semua pengguna ke keuangan.json secara atomik."""
    sementara = FILE_KEUANGAN + ".tmp"
    with open(sementara, "w", encoding="utf-8") as f:
        json.dump(semua, f, indent=2)
    os.replace(sementara, FILE_KEUANGAN)


def muat_data_pengguna(username):
    """Muat data keuangan milik `username`, atau buat data baru jika belum ada."""
    semua = muat_semua_keuangan()
    return _normalisasi_data(semua.get(username))


def simpan_data_pengguna(username, data):
    """Simpan data keuangan milik `username` ke keuangan.json."""
    semua = muat_semua_keuangan()
    semua[username] = _normalisasi_data(data)
    try:
        simpan_semua_keuangan(semua)
    except OSError:
        print("Peringatan: gagal menyimpan data keuangan ke keuangan.json.")


# ------------------------------------------------------------------ DASHBOARD
def tampil_dashboard(data, username=None):
    """Tampilkan ringkasan saldo, pemasukan, pengeluaran, tabungan, dan uang darurat."""
    print("\n" + "=" * 40)
    if username:
        print(f"          DASHBOARD ({username})")
    else:
        print("               DASHBOARD")
    print("=" * 40)
    print(f"Saldo        : {rp(data['saldo'])}")
    print(f"Pemasukan    : {rp(data['pemasukan'])}")
    print(f"Pengeluaran  : {rp(data['pengeluaran'])}")
    print(f"Tabungan     : {rp(data['tabungan'])}")
    print(f"Uang Darurat : {rp(data.get('uang_darurat', 0))}")
    print("=" * 40 + "\n")


# ------------------------------------------------------------------ MENU AWAL
def tampil_menu_awal():
    print("=" * 40)
    print("          APLIKASI KEUANGAN")
    print("=" * 40)
    print("1. Login")
    print("2. Daftar (belum punya akun)")
    print("0. Keluar")
    print("-" * 40)


def proses_login(akun):
    """
    Ulangi login sampai benar.
    Return username jika berhasil, atau None setelah BATAS_LOGIN_SALAH kali salah.
    """
    for _ in range(BATAS_LOGIN_SALAH):
        username = login_user(akun)
        if username:
            print()
            return username
    print("Terlalu banyak percobaan login. Kembali ke menu awal.\n")
    return None


def menu_awal(akun):
    """
    Menu Login / Daftar / Keluar.
    Return username (str) -> login berhasil
    Return None           -> user keluar (manual atau otomatis)
    """
    input_salah = 0
    while True:
        tampil_menu_awal()
        pilihan = input("Pilih menu : ").strip()

        if pilihan == "1":
            username = proses_login(akun)
            if username:
                return username
        elif pilihan == "2":
            print()
            daftar(akun)
            print()
        elif pilihan == "0":
            print("Terima kasih, program selesai.")
            return None
        else:
            input_salah += 1
            print(f"Pilihan tidak valid ({input_salah}/{BATAS_INPUT_SALAH}).\n")
            if input_salah >= BATAS_INPUT_SALAH:
                print("Terlalu banyak input salah. Program keluar otomatis.")
                return None
            continue

        input_salah = 0


# ----------------------------------------------------------------- MENU UTAMA
def tampil_menu():
    print("-" * 40)
    print("MENU UTAMA")
    print("1.  Lihat Dashboard")
    print("2.  Pemasukan")
    print("3.  Pengeluaran")
    print("4.  Sisa Uang (Tabungan & Uang Darurat)")
    print("5.  Analisa & Grafik Keuangan")
    print("6.  Grafik Keuangan")
    print("7.  Riwayat Transaksi")
    print("8.  Atur Anggaran (Budget)")
    print("9.  Ganti Password")
    print("10. Logout (Ganti Akun)")
    print("0.  Keluar")
    print("-" * 40)


def menu_utama(data, username=None, akun=None):
    """Loop utama setelah login. Return 'logout' jika ganti akun, atau 'keluar'."""
    input_salah = 0
    while True:
        tampil_menu()
        pilihan = input("Pilih menu : ").strip()

        if pilihan == "1":
            tampil_dashboard(data, username)
        elif pilihan == "2":
            menu_pemasukan(data)
        elif pilihan == "3":
            menu_pengeluaran(data)
        elif pilihan == "4":
            menu_sisa_uang(data)
        elif pilihan == "5":
            menu_analisa(data)
        elif pilihan == "6":
            menu_grafik(data)
        elif pilihan == "7":
            menu_riwayat(data)
        elif pilihan == "8":
            menu_budget(data)
        elif pilihan == "9":
            if akun is not None and username:
                ganti_password(akun, username)
            else:
                print("Fitur ganti password tidak tersedia pada mode ini.")
        elif pilihan == "10":
            print("Berhasil logout.\n")
            return "logout"
        elif pilihan == "0":
            print("Terima kasih, program selesai.")
            return "keluar"
        else:
            input_salah += 1
            print(f"Pilihan tidak valid ({input_salah}/{BATAS_INPUT_SALAH}).\n")
            if input_salah >= BATAS_INPUT_SALAH:
                print("Terlalu banyak input salah. Program keluar otomatis.")
                return "keluar"
            continue

        input_salah = 0
        if username:
            simpan_data_pengguna(username, data)


# ----------------------------------------------------------------------- MAIN
def main():
    akun = {}
    try:
        while True:
            username = menu_awal(akun)
            if not username:
                return
            data = muat_data_pengguna(username)
            aksi = "keluar"
            try:
                tampil_dashboard(data, username)
                aksi = menu_utama(data, username, akun)
            finally:
                simpan_data_pengguna(username, data)
            if aksi != "logout":
                return
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")


if __name__ == "__main__":
    main()
