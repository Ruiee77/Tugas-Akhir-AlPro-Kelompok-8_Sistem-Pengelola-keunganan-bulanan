"""
Aplikasi Keuangan Sederhana
Login + Dashboard + Main (terintegrasi)
"""

USERNAME_BENAR = "GOAT"
PASSWORD_BENAR = "1312"
BATAS_INPUT_SALAH = 3  # keluar otomatis jika salah pilih menu 3x berturut-turut


def format_rupiah(angka):
    """Ubah angka jadi format Rp 1.000.000"""
    return "Rp {:,.0f}".format(angka).replace(",", ".")


# ---------------------------------------------------------------- LOGIN
def login():
    """Ulangi sampai username dan password benar."""
    print("=" * 40)
    print("            LOGIN APLIKASI")
    print("=" * 40)
    while True:
        username = input("Username : ").strip()
        password = input("Password : ").strip()

        if username == USERNAME_BENAR and password == PASSWORD_BENAR:
            print("\nLogin berhasil! Selamat datang,", username, "\n")
            return username
        print("username atau password salah\n")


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


# ----------------------------------------------------------------- MENU
def tampil_menu():
    print("-" * 40)
    print("MENU")
    print("1. Lihat Dashboard")
    print("2. Tambah Pemasukan")
    print("3. Tambah Pengeluaran")
    print("4. Menabung")
    print("5. Analisa")
    print("0. Keluar")
    print("-" * 40)
    
    
    # ------------------------------------------------------------- ANALISA
def menu_analisa(data):
    while True:
        print("\n=== ANALISA ===")
        print("1. Saldo & tabungan")
        print("2. Perbandingan pemasukan dan pengeluaran")
        print("3. Kembali ke menu")
        pilihan = input("Pilih menu (1-3): ").strip()

        if pilihan == "1":
            print("\n--- Saldo & Tabungan ---")
            print("Saldo    :", format_rupiah(data["saldo"]))
            print("Tabungan :", format_rupiah(data["tabungan"]))

        elif pilihan == "2":
            pemasukan = data["pemasukan"]
            pengeluaran = data["pengeluaran"]
            selisih = pemasukan - pengeluaran

            print("\n--- Pemasukan vs Pengeluaran ---")
            print("Pemasukan   :", format_rupiah(pemasukan))
            print("Pengeluaran :", format_rupiah(pengeluaran))

            if pengeluaran > pemasukan:
                print("PERINGATAN: Pengeluaran melebihi pemasukan!")
                print("Kekurangan  :", format_rupiah(abs(selisih)))
            else:
                print("Aman, pengeluaran masih di bawah pemasukan.")
                print("Sisa        :", format_rupiah(selisih))

        elif pilihan == "3":
            return
        else:
            print("Pilihan tidak valid, coba lagi.")


# ----------------------------------------------------------------- MAIN
def main():
    data = {"saldo": 0, "pemasukan": 0, "pengeluaran": 0, "tabungan": 0}

    try:
        login()
        tampil_dashboard(data)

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
            elif pilihan == "5":
                menu_analisa(data)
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

    except (KeyboardInterrupt, EOFError):
        # Ctrl+C / input terputus -> keluar dengan rapi
        print("\nProgram dihentikan.")


if __name__ == "__main__":
    main()