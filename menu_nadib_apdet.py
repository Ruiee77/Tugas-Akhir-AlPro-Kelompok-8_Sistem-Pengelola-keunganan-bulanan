"""
menu_nadib_apdet.py - Modul alokasi sisa uang (Uang Darurat & Tabungan).
"""
from pengeluaran_dan_pemasukan import (
    buat_data,
    input_nominal,
    input_pilihan,
    rp,
)


# ---------------------------------------------------------------- SISA UANG
def alokasi_saldo(data, tujuan, kunci):
    """Pindahkan sebagian saldo ke `kunci` ('uang_darurat' / 'tabungan')."""
    print(f"\n--- Alokasi ke {tujuan} ---")
    print(f"Saldo tersedia: {rp(data['saldo'])}")

    if data["saldo"] <= 0:
        print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu")
        return False

    nominal = input_nominal(
        f"Masukkan nominal untuk {tujuan} (Rp) (ketik 'batal' untuk kembali): "
    )
    if nominal is None:
        print("Input dibatalkan.")
        return False

    if nominal > data["saldo"]:
        print("Saldo anda tidak mencukupi untuk alokasi tersebut.")
        return False

    data["saldo"] -= nominal
    data[kunci] += nominal
    print(f"Berhasil mengalokasikan {rp(nominal)} ke {tujuan}.")
    print(f"Sisa saldo: {rp(data['saldo'])}")
    return True


def menu_sisa_uang(data):
    """Menu sisa uang: alokasi saldo ke uang darurat / tabungan, plus Kembali."""
    while True:
        print("\n===== SISA UANG =====")
        print(f"Saldo         : {rp(data['saldo'])}")
        print(f"Uang darurat  : {rp(data['uang_darurat'])}")
        print(f"Tabungan      : {rp(data['tabungan'])}")
        print("-----------------------")
        print("1. Uang darurat")
        print("2. Tabungan")
        print("3. Kembali")

        pilihan = input_pilihan("Pilih menu (1-3): ", ["1", "2", "3"])

        if pilihan == "1":
            alokasi_saldo(data, "Uang Darurat", "uang_darurat")
        elif pilihan == "2":
            alokasi_saldo(data, "Tabungan", "tabungan")
        else:
            print("Kembali ke menu utama...")
            return


# ---------------------------------------------------------------- MODE UJI
if __name__ == "__main__":
    data_uji = buat_data()
    data_uji["saldo"] = data_uji["pemasukan"] = 5_000_000  # contoh saldo awal

    while True:
        print("\n===== MENU UJI (Sisa Uang) =====")
        print("1. Sisa uang")
        print("2. Selesai")
        p = input_pilihan("Pilih (1-2): ", ["1", "2"])
        if p == "1":
            menu_sisa_uang(data_uji)
        else:
            break
