"""
pengeluaran_dan_pemasukan.py - Modul pemasukan, pengeluaran, dan helper nominal.

Menggabungkan fungsi pemasukan dan pengeluaran yang sebelumnya tersebar di
main.py dan pengeluaran dan pemasukan.py dengan struktur data terpadu.
"""

KATEGORI_PENGELUARAN = [
    "Makanan & Minuman",
    "Transportasi",
    "Kos / Kontrakan",
    "Listrik & Air",
    "Internet & Pulsa",
    "Pendidikan / Kuliah",
    "Kesehatan",
    "Lainnya",
]


def buat_data():
    """Buat struktur data keuangan standar untuk satu pengguna."""
    return {
        "saldo": 0,
        "pemasukan": 0,
        "pengeluaran": 0,
        "tabungan": 0,
        "uang_darurat": 0,
        "rincian_pengeluaran": {k: 0 for k in KATEGORI_PENGELUARAN},
    }


def format_rp(angka):
    """Ubah angka menjadi format Rupiah: 1500000 -> Rp 1.500.000."""
    return f"Rp {angka:,.0f}".replace(",", ".")


def baca_nominal(pesan, allow_zero=False):
    """Baca nominal bulat dari input (mendukung '50000', '50.000', 'Rp 50.000')."""
    teks = input(pesan).strip().lower()
    teks = teks.replace("rp", "").replace(".", "").replace(" ", "")
    try:
        nominal = int(teks)
    except ValueError:
        print("Input tidak valid! Harap masukkan angka saja.\n")
        return None

    if nominal < 0:
        print("Nominal tidak boleh negatif.\n")
        return None
    if not allow_zero and nominal == 0:
        print("Nominal harus lebih dari 0.\n")
        return None
    return nominal


def _catat_pengeluaran(data, kategori, nominal):
    """Kurangi saldo dan catat total serta rincian pengeluaran per kategori."""
    rincian = data.setdefault("rincian_pengeluaran", {})
    rincian[kategori] = rincian.get(kategori, 0) + nominal
    data["saldo"] -= nominal
    data["pengeluaran"] += nominal


# ---------------------------------------------------------------- PEMASUKAN
def tambah_pemasukan(data):
    """Tambah satu transaksi pemasukan ke saldo dan total pemasukan."""
    nominal = baca_nominal("Masukkan nominal uang masuk: Rp ")
    if nominal is None:
        return False

    data["saldo"] += nominal
    data["pemasukan"] += nominal
    print(f"Pemasukan {format_rp(nominal)} berhasil ditambahkan!")
    print(f"Saldo terbaru: {format_rp(data['saldo'])}\n")
    return True


def menu_pemasukan(data):
    """Menu interaktif untuk menambah pemasukan."""
    while True:
        print("\n==== MENU PEMASUKAN ====")
        print(f"Saldo saat ini : {format_rp(data['saldo'])}")
        print("1. Tambah Pemasukan")
        print("2. Kembali")

        pilihan = input("Pilih menu (1/2): ").strip()
        if pilihan == "1":
            tambah_pemasukan(data)
        elif pilihan == "2":
            print("Kembali ke menu...")
            break
        else:
            print("Pilihan tidak valid! Silakan pilih 1 atau 2.")


# -------------------------------------------------------------- PENGELUARAN
def tambah_pengeluaran(data, kategori="Lainnya"):
    """Catat satu transaksi pengeluaran ke kategori tertentu."""
    nominal = baca_nominal(f"Masukkan nominal pengeluaran ({kategori}): Rp ")
    if nominal is None:
        return False
    if nominal > data["saldo"]:
        print("Saldo tidak cukup. Isi pemasukan terlebih dahulu.\n")
        return False

    _catat_pengeluaran(data, kategori, nominal)
    print(f"Berhasil mencatat {format_rp(nominal)} ke kategori {kategori}.")
    print(f"Sisa saldo saat ini: {format_rp(data['saldo'])}\n")
    return True


def input_pengeluaran(data, kategori):
    """Loop input pengeluaran untuk satu kategori sampai user mengetik 0."""
    data.setdefault("rincian_pengeluaran", {}).setdefault(kategori, 0)

    print(f"\n--- Input Pengeluaran: {kategori} ---")
    print(f"Saldo tersedia: {format_rp(data['saldo'])}")
    print("Ketik 0 pada nominal jika selesai mengisi kategori ini.")

    while True:
        nominal = baca_nominal(
            f"Masukkan nominal pengeluaran ({kategori}): Rp ",
            allow_zero=True,
        )
        if nominal is None:
            continue
        if nominal == 0:
            print(f"Selesai mencatat pengeluaran untuk {kategori}.")
            break
        if nominal > data["saldo"]:
            print("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu.")
            break

        _catat_pengeluaran(data, kategori, nominal)
        print(f"Berhasil mencatat {format_rp(nominal)} ke kategori {kategori}.")
        print(f"Sisa saldo saat ini : {format_rp(data['saldo'])}\n")


def menu_pengeluaran(data):
    """Menu interaktif untuk memilih kategori pengeluaran lalu mencatatnya."""
    while True:
        print("\n==== MENU PENGELUARAN ====")
        print(f"Saldo saat ini : {format_rp(data['saldo'])}")
        for idx, kategori in enumerate(KATEGORI_PENGELUARAN, start=1):
            print(f"{idx}. {kategori}")
        print("0. Kembali")

        pilihan = input(f"Pilih kategori (0-{len(KATEGORI_PENGELUARAN)}): ").strip()
        if pilihan == "0":
            print("Kembali ke menu...")
            break
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(KATEGORI_PENGELUARAN):
            kategori = KATEGORI_PENGELUARAN[int(pilihan) - 1]
            input_pengeluaran(data, kategori)
        else:
            print("Pilihan tidak valid! Silakan pilih nomor kategori yang tersedia.")


if __name__ == "__main__":
    data_test = buat_data()

    print("=== TES 1: Pengeluaran saat saldo 0 ===")
    input_pengeluaran(data_test, "Makanan & Minuman")

    print("\n=== TES 2: Menu Pemasukan ===")
    menu_pemasukan(data_test)

    print("\n=== TES 3: Menu Pengeluaran ===")
    menu_pengeluaran(data_test)

    print("\nData akhir setelah pengujian:", data_test)
