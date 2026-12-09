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


def tarik_alokasi(data, asal, kunci):
    """Tarik sebagian dana dari `kunci` ('uang_darurat' / 'tabungan') kembali ke saldo."""
    print(f"\n--- Tarik dari {asal} ---")
    tersedia = data.get(kunci, 0)
    print(f"Dana {asal} tersedia: {rp(tersedia)}")

    if tersedia <= 0:
        print(f"Dana {asal} kosong.")
        return False

    nominal = input_nominal(
        f"Masukkan nominal penarikan dari {asal} (Rp) (ketik 'batal' untuk kembali): "
    )
    if nominal is None:
        print("Penarikan dibatalkan.")
        return False

    if nominal > tersedia:
        print(f"Dana {asal} tidak mencukupi untuk penarikan tersebut.")
        return False

    data[kunci] -= nominal
    data["saldo"] += nominal
    print(f"Berhasil menarik {rp(nominal)} dari {asal} ke saldo.")
    print(f"Saldo terbaru: {rp(data['saldo'])}")
    return True


def _format_progres(nilai, target):
    """Tampilkan teks progres target jika target > 0."""
    if target <= 0:
        return ""
    persen = min(100.0, (nilai / target) * 100)
    return f" (Target: {rp(target)} | {persen:.0f}%)"


def atur_target(data):
    """Atur target nominal untuk Uang Darurat atau Tabungan."""
    print("\n--- Atur Target Dana ---")
    print("1. Target Uang Darurat")
    print("2. Target Tabungan")
    print("3. Kembali")
    pilih = input_pilihan("Pilih (1-3): ", ["1", "2", "3"])
    if pilih == "3":
        return

    label = "Uang Darurat" if pilih == "1" else "Tabungan"
    kunci = "target_uang_darurat" if pilih == "1" else "target_tabungan"
    nominal = input_nominal(f"Masukkan target {label} (Rp) ('batal' untuk kembali): ")
    if nominal is not None:
        data[kunci] = nominal
        print(f"Target {label} diatur menjadi {rp(nominal)}.")


def menu_sisa_uang(data):
    """Menu sisa uang: alokasi/tarik dana uang darurat & tabungan, serta atur target."""
    while True:
        prog_darurat = _format_progres(data["uang_darurat"], data.get("target_uang_darurat", 0))
        prog_tabungan = _format_progres(data["tabungan"], data.get("target_tabungan", 0))

        print("\n===== SISA UANG =====")
        print(f"Saldo         : {rp(data['saldo'])}")
        print(f"Uang darurat  : {rp(data['uang_darurat'])}{prog_darurat}")
        print(f"Tabungan      : {rp(data['tabungan'])}{prog_tabungan}")
        print("-----------------------")
        print("1. Alokasi ke Uang darurat")
        print("2. Alokasi ke Tabungan")
        print("3. Tarik dari Uang darurat ke Saldo")
        print("4. Tarik dari Tabungan ke Saldo")
        print("5. Atur Target Tabungan / Uang Darurat")
        print("6. Kembali")

        pilihan = input_pilihan("Pilih menu (1-6): ", ["1", "2", "3", "4", "5", "6"])

        if pilihan == "1":
            alokasi_saldo(data, "Uang Darurat", "uang_darurat")
        elif pilihan == "2":
            alokasi_saldo(data, "Tabungan", "tabungan")
        elif pilihan == "3":
            tarik_alokasi(data, "Uang Darurat", "uang_darurat")
        elif pilihan == "4":
            tarik_alokasi(data, "Tabungan", "tabungan")
        elif pilihan == "5":
            atur_target(data)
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
