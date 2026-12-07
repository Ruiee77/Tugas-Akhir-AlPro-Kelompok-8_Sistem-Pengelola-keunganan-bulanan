
# ---------------------------------------------------------------- DATA AWAL
KATEGORI = [
    "Makan & Minum Perbulan",
    "Transportasi",
    "Pendidikan",
    "Komunikasi",
    "Perawatan Diri",
    "Kesehatan",
    "Tagihan",
    "Lain-lain",
]


def buat_data():
    """Dict data bersama yang dipakai semua menu."""
    return {
        "saldo": 0,
        "pemasukan": 0,
        "pengeluaran": 0,
        "tabungan": 0,
        "uang_darurat": 0,
        "rincian_pengeluaran": {k: 0 for k in KATEGORI},
    }


# ---------------------------------------------------------------- HELPER
def rp(angka):
    """Format angka ke gaya Rupiah: 1500000 -> Rp 1.500.000"""
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def input_nominal(pesan):
    """Minta nominal (angka bulat > 0). Return int, atau None jika batal."""
    while True:
        try:
            teks = input(pesan).strip().lower()
            if teks in ("batal", "b"):
                return None
            # izinkan penulisan "Rp 50.000" / "50.000" / "50000"
            teks = teks.replace("rp", "").replace(".", "").replace(" ", "")
            nominal = int(teks)
            if nominal <= 0:
                print("Nominal harus lebih dari 0.")
            else:
                return nominal
        except ValueError:
            print("Input tidak valid. Masukkan angka saja (ketik 'batal' untuk membatalkan).")


def input_pilihan(pesan, valid):
    """Minta pilihan menu sampai valid. `valid` = daftar string yang diterima."""
    while True:
        pilihan = input(pesan).strip().lower()
        if pilihan in valid:
            return pilihan
        print("Pilihan tidak tersedia, coba lagi.")


# ---------------------------------------------------------------- PENGELUARAN
def input_pengeluaran(data, kategori):
    """
    Input nominal pengeluaran untuk satu kategori.
    Return True jika tercatat, False jika gagal/dibatalkan.
    """
    print(f"\n--- Pengeluaran: {kategori} ---")
    print(f"Saldo anda saat ini: {rp(data['saldo'])}")

    # saldo kosong -> langsung tolak
    if data["saldo"] <= 0:
        print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu")
        return False

    nominal = input_nominal("Masukkan nominal pengeluaran (Rp): ")
    if nominal is None:
        print("Input dibatalkan.")
        return False

    # saldo kurang dari nominal -> tolak
    if nominal > data["saldo"]:
        print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu")
        return False

    data["saldo"] -= nominal
    data["pengeluaran"] += nominal
    data["rincian_pengeluaran"][kategori] += nominal
    print(f"Berhasil mencatat {rp(nominal)} untuk {kategori}.")
    print(f"Sisa saldo: {rp(data['saldo'])}")
    return True


def menu_pengeluaran(data):
    """
    Menu list pengeluaran (8 kategori + Kembali).
    Setelah input, user bisa 'keluar' (kembali ke menu utama) atau
    'merubah pengeluaran lain' (pilih kategori lain) tanpa balik ke menu utama.
    """
    while True:
        print("\n===== LIST PENGELUARAN =====")
        for i, nama in enumerate(KATEGORI, start=1):
            print(f"{i}. {nama}")
        print(f"{len(KATEGORI) + 1}. Kembali")

        valid = [str(n) for n in range(1, len(KATEGORI) + 2)]
        pilihan = input_pilihan("Pilih kategori (1-9): ", valid)

        # pilihan Kembali -> kembali ke menu utama
        if pilihan == str(len(KATEGORI) + 1):
            print("Kembali ke menu utama...")
            return

        kategori = KATEGORI[int(pilihan) - 1]

        # lanjut input untuk kategori terpilih, ulangi selama user mau "merubah pengeluaran lain"
        while True:
            input_pengeluaran(data, kategori)

            print("\nKetik 'keluar' untuk kembali ke menu utama")
            print("Ketik 'merubah pengeluaran lain' untuk memilih kategori lain")
            aksi = input_pilihan("Pilihan anda: ", ["keluar", "merubah pengeluaran lain"])

            if aksi == "keluar":
                print("Keluar dari menu pengeluaran...")
                return
            # aksi == "merubah pengeluaran lain" -> tampilkan daftar kategori lagi
            break


# ---------------------------------------------------------------- SISA UANG
def alokasi_saldo(data, tujuan, kunci):
    """Pindahkan sebagian saldo ke `kunci` ('uang_darurat' / 'tabungan')."""
    print(f"\n--- Alokasi ke {tujuan} ---")
    print(f"Saldo tersedia: {rp(data['saldo'])}")

    if data["saldo"] <= 0:
        print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu")
        return False

    nominal = input_nominal(f"Masukkan nominal untuk {tujuan} (Rp): ")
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
        print("\n===== MENU UJI (bagian Nadib) =====")
        print("1. Pengeluaran")
        print("2. Sisa uang")
        print("3. Selesai")
        p = input_pilihan("Pilih (1-3): ", ["1", "2", "3"])
        if p == "1":
            menu_pengeluaran(data_uji)
        elif p == "2":
            menu_sisa_uang(data_uji)
        else:
            break
