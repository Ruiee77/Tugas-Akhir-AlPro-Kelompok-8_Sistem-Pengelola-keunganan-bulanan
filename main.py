"""
main.py - Aplikasi Keuangan Sederhana
Menggabungkan: Login (login.py) + Dashboard + Menu utama

Jalankan:  python main.py
(main.py dan login.py harus satu folder)
"""
from login import daftar, login

BATAS_INPUT_SALAH = 3   # salah pilih menu 3x berturut-turut -> keluar otomatis
BATAS_LOGIN_SALAH = 3   # salah login 3x berturut-turut -> kembali ke menu awal


def format_rupiah(angka):
    """Ubah angka jadi format Rp 1.000.000"""
    return "Rp {:,.0f}".format(angka).replace(",", ".")


# ------------------------------------------------------------ DASHBOARD
def tampil_dashboard(data):
    """Tampilkan saldo, pemasukan, pengeluaran, dan tabungan."""
    print("\n" + "=" * 40)
    print("               DASHBOARD")
    print("=" * 40)
    print(f"Saldo        : {format_rupiah(data['saldo'])}")
    print(f"Pemasukan    : {format_rupiah(data['pemasukan'])}")
    print(f"Pengeluaran  : {format_rupiah(data['pengeluaran'])}")
    print(f"Tabungan     : {format_rupiah(data['tabungan'])}")
    print("=" * 40 + "\n")


# ---------------------------------------------------------- TRANSAKSI
def baca_nominal(pesan):
    """Baca angka positif dari input. Return None jika tidak valid."""
    try:
        nilai = float(input(pesan))
    except ValueError:
        print("Input harus berupa angka.\n")
        return None
    if nilai <= 0:
        print("Nominal harus lebih dari 0.\n")
        return None
    return nilai


def tambah_pemasukan(data):
    nilai = baca_nominal("Jumlah pemasukan : ")
    if nilai is not None:
        data["pemasukan"] += nilai
        data["saldo"] += nilai
        print("Pemasukan berhasil ditambahkan.\n")


def tambah_pengeluaran(data):
    nilai = baca_nominal("Jumlah pengeluaran : ")
    if nilai is None:
        return
    if nilai > data["saldo"]:
        print("Saldo tidak cukup.\n")
        return
    data["pengeluaran"] += nilai
    data["saldo"] -= nilai
    print("Pengeluaran berhasil dicatat.\n")


def menabung(data):
    nilai = baca_nominal("Jumlah ditabung : ")
    if nilai is None:
        return
    if nilai > data["saldo"]:
        print("Saldo tidak cukup.\n")
        return
    data["tabungan"] += nilai
    data["saldo"] -= nilai
    print("Tabungan berhasil ditambah.\n")


# ------------------------------------------------------------ MENU AWAL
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
    Ulangi login sampai benar (pesan salah ditampilkan oleh login()).
    Setelah BATAS_LOGIN_SALAH kali salah, berhenti dan return False.
    """
    for _ in range(BATAS_LOGIN_SALAH):
        if login(akun):
            print()
            return True
    print("Terlalu banyak percobaan login. Kembali ke menu awal.\n")
    return False


def menu_awal(akun):
    """
    Menu Login / Daftar / Keluar.
    Return True  -> login berhasil, lanjut ke aplikasi
    Return False -> user keluar (manual atau otomatis)
    """
    input_salah = 0
    while True:
        tampil_menu_awal()
        pilihan = input("Pilih menu : ").strip()

        if pilihan == "1":
            if proses_login(akun):
                return True
        elif pilihan == "2":
            print()
            daftar(akun)
            print()
        elif pilihan == "0":
            # EXIT MANUAL
            print("Terima kasih, program selesai.")
            return False
        else:
            input_salah += 1
            print(f"Pilihan tidak valid ({input_salah}/{BATAS_INPUT_SALAH}).\n")
            if input_salah >= BATAS_INPUT_SALAH:
                # EXIT OTOMATIS
                print("Terlalu banyak input salah. Program keluar otomatis.")
                return False
            continue

        input_salah = 0  # reset jika input valid


# ---------------------------------------------------------- MENU UTAMA
def tampil_menu():
    print("-" * 40)
    print("MENU")
    print("1. Lihat Dashboard")
    print("2. Tambah Pemasukan")
    print("3. Tambah Pengeluaran")
    print("4. Menabung")
    print("0. Keluar")
    print("-" * 40)


def menu_utama(data):
    """Loop utama setelah login. Keluar manual (0) atau otomatis (salah 3x)."""
    input_salah = 0
    while True:
        tampil_menu()
        pilihan = input("Pilih menu : ").strip()

        if pilihan == "1":
            tampil_dashboard(data)
        elif pilihan == "2":
            tambah_pemasukan(data)
        elif pilihan == "3":
            tambah_pengeluaran(data)
        elif pilihan == "4":
            menabung(data)
        elif pilihan == "0":
            # EXIT MANUAL
            print("Terima kasih, program selesai.")
            break
        else:
            input_salah += 1
            print(f"Pilihan tidak valid ({input_salah}/{BATAS_INPUT_SALAH}).\n")
            if input_salah >= BATAS_INPUT_SALAH:
                # EXIT OTOMATIS
                print("Terlalu banyak input salah. Program keluar otomatis.")
                break
            continue

        input_salah = 0  # reset jika input valid


# ----------------------------------------------------------------- MAIN
def main():
    akun = {}   # data akun (dibaca/disimpan otomatis ke users.json oleh login.py)
    data = {"saldo": 0, "pemasukan": 0, "pengeluaran": 0, "tabungan": 0}  # data keuangan

    try:
        if not menu_awal(akun):
            return
        tampil_dashboard(data)
        menu_utama(data)
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C / input terputus -> keluar dengan rapi
        print("\nProgram dihentikan.")


if __name__ == "__main__":
    main()