
# FORMAT RP
def format_rp(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")


# Fungsi bantu: hitung total pengeluaran
# jaga-jaga jika pengeluaran disimpan per kategori
def total_pengeluaran(data):
    pengeluaran = data["pengeluaran"]
    if isinstance(pengeluaran, dict):
        return sum(pengeluaran.values())
    return pengeluaran


# MENU ANALISA
def menu_analisa(data):
    while True:
        print("\n=== ANALISA ===")
        print("1. Saldo & tabungan")
        print("2. Perbandingan pemasukan dan pengeluaran")
        print("3. Kembali ke menu")
        pilihan = input("Pilih menu (1-3): ")

        if pilihan == "1":
            print("\n--- Saldo & Tabungan ---")
            print("Saldo    :", format_rp(data["saldo"]))
            print("Tabungan :", format_rp(data["tabungan"]))

        elif pilihan == "2":
            pemasukan = data["pemasukan"]
            pengeluaran = total_pengeluaran(data)
            selisih = pemasukan - pengeluaran

            print("\n--- Pemasukan vs Pengeluaran ---")
            print("Pemasukan   :", format_rp(pemasukan))
            print("Pengeluaran :", format_rp(pengeluaran))

            if pengeluaran > pemasukan:
                print("PERINGATAN: Pengeluaran melebihi pemasukan!")
                print("Kekurangan  :", format_rp(abs(selisih)))
            else:
                print("Aman, pengeluaran masih di bawah pemasukan.")
                print("Sisa        :", format_rp(selisih))

        elif pilihan == "3":
            return

        else:
            print("Pilihan tidak valid, coba lagi.")


# MENU UTAMA
def menu_utama(data):
    while True:
        print("\n=== MENU UTAMA ===")
        print("1. Pemasukan")
        print("2. Pengeluaran")
        print("3. Sisa uang")
        print("4. Analisa")
        print("5. Kembali ke Dashboard")
        pilihan = input("Pilih menu (1-5): ")

        if pilihan == "1":
            # TODO: sambungkan ke menu_pemasukan(data) dari file pemasukan
            # menu_pemasukan(data)
            print("(menu pemasukan belum tersambung)")
        elif pilihan == "2":
            # TODO: menu_pengeluaran(data)
            print("(menu pengeluaran belum tersambung)")
        elif pilihan == "3":
            # TODO: menu_sisa_uang(data)
            print("(menu sisa uang belum tersambung)")
        elif pilihan == "4":
            menu_analisa(data)
        elif pilihan == "5":
            return  
        else:
            print("Pilihan tidak valid, coba lagi.")




# SELESAI
def selesai():
    """Return True kalau user mau berhenti, False kalau lanjut."""
    while True:
        jawab = input("\nApakah anda ingin selesai? (yes/no): ").strip().lower()
        if jawab == "yes":
            print("Terima kasih telah menggunakan program ini.")
            return True
        elif jawab == "no":
            return False
        else:
            print("Ketik 'yes' atau 'no' saja.")



# data uji coba
if __name__ == "__main__":
    data = {
        "saldo": 1500000,
        "pemasukan": 2000000,
        "pengeluaran": 500000,
        "tabungan": 300000,
        "dana_darurat": 200000,
    }

    while True:
        print("\n=== DASHBOARD ===")
        print("Saldo       :", format_rp(data["saldo"]))
        print("Pemasukan   :", format_rp(data["pemasukan"]))
        print("Pengeluaran :", format_rp(total_pengeluaran(data)))
        print("Tabungan    :", format_rp(data["tabungan"]))

        menu_utama(data)
        if selesai():
            break