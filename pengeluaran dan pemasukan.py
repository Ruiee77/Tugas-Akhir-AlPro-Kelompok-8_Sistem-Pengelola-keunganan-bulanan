def format_rp(angka) :
    return f"Rp {angka:,.0f}".replace(",", ".")

def input_pengeluaran(data, kategori) :
    if kategori not in data["pengeluaran"]:
        data["pengeluaran"][kategori] = 0

    print(f"\n--- Input Pengeluaran: {kategori} ---")
    print(f"Saldo tersedia: {format_rp(data['saldo'])}")
    print("Ketik 0 pada nominal jika selesai mengisi kategori ini.")
    
    while True :
        try :
            nominal = int(input(f"Masukan Nominal Pengeluaran ({kategori}): Rp "))
        except ValueError:
            print("Input tidak valid! Harap masukan angka saja")
            continue

        if nominal == 0 :
            print(f"Selesai mencatat pengeluaran untuk {kategori}")
            break
        if nominal < 0 :
            print("Nominal tidak boleh negatif")
            continue
        if nominal > data["saldo"] :
            print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu")
            break

        data["saldo"] -= nominal
        data["pengeluaran"][kategori] += nominal

        print(f"Berhasil mencatat {format_rp(nominal)} ke kategori {kategori}.")
        print(f"Sisa saldo saat ini : {format_rp(data['saldo'])}\n")

def menu_pemasukan(data):
    while True :
        print("\n====MENU PEMASUKAN====")
        print(f"Saldo saat ini : {format_rp(data['saldo'])}")
        print("1. Tambah Pemasukan")
        print("2. Kembali")

        pilihan = input("Pilih menu (1/2): ").strip()

        if pilihan == "1" :
            try :
                nominal = int(input("Masukan nominal uang masuk: Rp"))
            except ValueError:
                print("Input tidak valid! Harap masukan angka saja")
                continue

            if nominal <= 0 :
                print("Nominal pemasukan harus lebih dari 0.")
                continue

            data["saldo"] += nominal
            data["Pemasukan"] += nominal

            print(f"Pemasukan {format_rp(nominal)} berhasil ditambahkan1")
            print(f"Saldo terbaru: {format_rp(data['saldo'])}")

        elif pilihan == "2":
            print("Kembali ke menu...")
            break

        else:
            print("Pilihan tidak valid! Silahkan pilih 1 atau 2")

"""Simulasi uji coba"""

if __name__ == "__main__":
    data_test = {
        "saldo": 0,
        "pemasukan": 0,
        "tabungan": 0,
        "uang_darurat": 0,
        "pengeluaran": {
            "Makanan & Minuman": 0,
            "Transportasi": 0,
            "Kos / Kontrakan": 0,
            "Listrik & Air": 0,
            "Internet & Pulsa": 0,
            "Pendidikan / Kuliah": 0,
            "Kesehatan": 0,
            "Lainnya": 0
        }
    }

    print("=== TES 1: Pengeluaran saat saldo 0 ===")
    input_pengeluaran(data_test, "Makanan & Minuman")

    print("\n=== TES 2: Menu Pemasukan ===")
    menu_pemasukan(data_test)

    print("\n=== TES 3: Pengeluaran setelah isi saldo ===")
    input_pengeluaran(data_test, "Makanan & Minuman")

    print("\nData akhir setelah pengujian:", data_test)