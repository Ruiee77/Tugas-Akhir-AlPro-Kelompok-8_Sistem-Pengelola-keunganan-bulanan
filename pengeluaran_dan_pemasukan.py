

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


# -------------------------------------------------------------------- HELPER
def format_rp(angka):
    """Format angka ke gaya Rupiah: 1500000 -> Rp 1.500.000"""
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


rp = format_rp


def input_pilihan(pesan, valid):
    """Minta pilihan menu sampai valid. `valid` = daftar string yang diterima."""
    while True:
        pilihan = input(pesan).strip().lower()
        if pilihan in valid:
            return pilihan
        print("Pilihan tidak tersedia, coba lagi.")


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
            print("Input tidak valid. Masukkan angka saja (ketik 'batal' untuk kembali).")


def konfirmasi_nominal(label, nominal):
    """
    Konfirmasi apakah nominal yang diinput sudah benar.
    Return: 'ya' (lanjut), 'ulang' (input ulang), atau 'batal' (kembali ke menu).
    """
    print(f"{label}: {format_rp(nominal)}")
    jawab = input_pilihan(
        "Apakah nominal sudah benar? (y/n, atau 'batal' untuk kembali): ",
        ["y", "ya", "yes", "n", "tidak", "no", "batal", "b"],
    )
    if jawab in ("y", "ya", "yes"):
        return "ya"
    if jawab in ("batal", "b"):
        return "batal"
    print("Silakan masukkan kembali nominal.")
    return "ulang"


def _catat_pengeluaran(data, kategori, nominal):
    """Kurangi saldo dan catat total serta rincian pengeluaran per kategori."""
    rincian = data.setdefault("rincian_pengeluaran", {})
    rincian[kategori] = rincian.get(kategori, 0) + nominal
    data["saldo"] -= nominal
    data["pengeluaran"] += nominal


# ----------------------------------------------------------------- PEMASUKAN
def tambah_pemasukan(data):
    """
    Input nominal pemasukan dengan konfirmasi kebenaran nominal.
    User dapat mengetik 'batal' untuk kembali ke menu pemasukan.
    """
    print("\n--- Tambah Pemasukan ---")
    print(f"Saldo saat ini: {format_rp(data['saldo'])}")

    while True:
        nominal = input_nominal(
            "Masukkan nominal pemasukan (Rp) (ketik 'batal' untuk kembali): "
        )
        if nominal is None:
            print("Input pemasukan dibatalkan.")
            return False

        status = konfirmasi_nominal("Nominal pemasukan", nominal)
        if status == "ulang":
            continue
        if status == "batal":
            print("Input pemasukan dibatalkan.")
            return False

        data["saldo"] += nominal
        data["pemasukan"] += nominal
        print(f"Pemasukan {format_rp(nominal)} berhasil ditambahkan!")
        print(f"Saldo terbaru: {format_rp(data['saldo'])}")
        return True


def menu_pemasukan(data):
    """Menu interaktif untuk menambah pemasukan."""
    while True:
        print("\n==== MENU PEMASUKAN ====")
        print(f"Saldo saat ini : {format_rp(data['saldo'])}")
        print("1. Tambah Pemasukan")
        print("2. Kembali")

        pilihan = input_pilihan("Pilih menu (1/2): ", ["1", "2"])
        if pilihan == "1":
            tambah_pemasukan(data)
        else:
            print("Kembali ke menu utama...")
            return


# --------------------------------------------------------------- PENGELUARAN
def input_pengeluaran(data, kategori):
    """
    Input nominal pengeluaran untuk satu kategori dengan konfirmasi nominal.
    Return True jika tercatat, False jika gagal/dibatalkan.
    """
    data.setdefault("rincian_pengeluaran", {}).setdefault(kategori, 0)

    print(f"\n--- Pengeluaran: {kategori} ---")
    print(f"Saldo anda saat ini: {format_rp(data['saldo'])}")

    if data["saldo"] <= 0:
        print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu.")
        return False

    while True:
        nominal = input_nominal(
            "Masukkan nominal pengeluaran (Rp) (ketik 'batal' untuk kembali): "
        )
        if nominal is None:
            print("Input pengeluaran dibatalkan.")
            return False

        if nominal > data["saldo"]:
            print(
                f"Saldo anda tidak mencukupi (sisa saldo: {format_rp(data['saldo'])}). "
                "Masukkan nominal lebih kecil atau ketik 'batal'."
            )
            continue

        status = konfirmasi_nominal(f"Pengeluaran ({kategori})", nominal)
        if status == "ulang":
            continue
        if status == "batal":
            print("Input pengeluaran dibatalkan.")
            return False

        _catat_pengeluaran(data, kategori, nominal)
        print(f"Berhasil mencatat {format_rp(nominal)} untuk {kategori}.")
        print(f"Sisa saldo: {format_rp(data['saldo'])}")
        return True


def tambah_pengeluaran(data, kategori="Lain-lain"):
    """Catat satu transaksi pengeluaran ke kategori tertentu."""
    return input_pengeluaran(data, kategori)


def menu_pengeluaran(data):
    """
    Menu list pengeluaran (8 kategori + Kembali).
    Setelah input atau batal, daftar kategori ditampilkan kembali.
    """
    while True:
        print("\n===== LIST PENGELUARAN =====")
        print(f"Sisa saldo: {format_rp(data['saldo'])}")
        for i, nama in enumerate(KATEGORI, start=1):
            nilai_kat = data.get("rincian_pengeluaran", {}).get(nama, 0)
            print(f"{i}. {nama}: {format_rp(nilai_kat)}")
        print(f"{len(KATEGORI) + 1}. Kembali")

        valid = [str(n) for n in range(1, len(KATEGORI) + 2)]
        pilihan = input_pilihan(f"Pilih kategori (1-{len(KATEGORI) + 1}): ", valid)

        if pilihan == str(len(KATEGORI) + 1):
            print("Kembali ke menu utama...")
            return

        kategori = KATEGORI[int(pilihan) - 1]
        input_pengeluaran(data, kategori)


if __name__ == "__main__":
    data_test = buat_data()

    print("=== TES 1: Menu Pemasukan ===")
    menu_pemasukan(data_test)

    print("\n=== TES 2: Menu Pengeluaran ===")
    menu_pengeluaran(data_test)

    print("\nData akhir setelah pengujian:", data_test)
