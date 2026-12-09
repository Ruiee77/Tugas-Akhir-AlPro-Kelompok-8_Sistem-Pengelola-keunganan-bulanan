

from datetime import datetime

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
        "riwayat": [],
        "budget": {k: 0 for k in KATEGORI},
        "target_tabungan": 0,
        "target_uang_darurat": 0,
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


def _catat_riwayat(data, tipe, kategori, nominal, catatan=""):
    """Tambahkan satu entri transaksi ke daftar riwayat."""
    riwayat = data.setdefault("riwayat", [])
    riwayat.append(
        {
            "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "tipe": tipe,
            "kategori": kategori,
            "nominal": nominal,
            "catatan": catatan.strip(),
        }
    )


def _catat_pengeluaran(data, kategori, nominal, catatan=""):
    """Kurangi saldo dan catat total, rincian kategori, serta riwayat pengeluaran."""
    rincian = data.setdefault("rincian_pengeluaran", {})
    rincian[kategori] = rincian.get(kategori, 0) + nominal
    data["saldo"] -= nominal
    data["pengeluaran"] += nominal
    _catat_riwayat(data, "pengeluaran", kategori, nominal, catatan)

    batas = data.get("budget", {}).get(kategori, 0)
    if batas > 0:
        terpakai = rincian[kategori]
        if terpakai > batas:
            print(
                f"PERINGATAN: Pengeluaran '{kategori}' ({format_rp(terpakai)}) "
                f"melebihi anggaran ({format_rp(batas)})!"
            )
        elif terpakai >= batas * 0.8:
            print(
                f"Info: Pengeluaran '{kategori}' sudah mencapai "
                f"{terpakai / batas * 100:.0f}% dari anggaran ({format_rp(batas)})."
            )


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

        catatan = input("Catatan/sumber pemasukan (opsional, Enter untuk lewati): ").strip()
        data["saldo"] += nominal
        data["pemasukan"] += nominal
        _catat_riwayat(data, "pemasukan", "Pemasukan", nominal, catatan)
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

        catatan = input("Catatan pengeluaran (opsional, Enter untuk lewati): ").strip()
        _catat_pengeluaran(data, kategori, nominal, catatan)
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


# ---------------------------------------------------------- RIWAYAT & BUDGET
def _tampilkan_riwayat(daftar_riwayat):
    """Cetak daftar transaksi dengan nomor urut."""
    if not daftar_riwayat:
        print("Belum ada transaksi yang sesuai.")
        return
    print("\nNo | Tanggal          | Tipe        | Kategori               | Nominal        | Catatan")
    print("-" * 92)
    for idx, item in enumerate(daftar_riwayat, start=1):
        tgl = item.get("tanggal", "-")
        tipe = item.get("tipe", "-")
        kat = item.get("kategori", "-")[:22]
        nom = format_rp(item.get("nominal", 0))
        cat = item.get("catatan", "")
        print(f"{idx:<2} | {tgl:<16} | {tipe:<11} | {kat:<22} | {nom:<14} | {cat}")


def _hapus_transaksi(data):
    """Hapus satu transaksi dari riwayat dan kembalikan saldo/totalnya."""
    riwayat = data.get("riwayat", [])
    if not riwayat:
        print("Riwayat kosong.")
        return

    _tampilkan_riwayat(riwayat)
    pilih = input("Masukkan nomor transaksi yang ingin dihapus ('batal' untuk kembali): ").strip().lower()
    if pilih in ("batal", "b"):
        return
    if not pilih.isdigit() or not (1 <= int(pilih) <= len(riwayat)):
        print("Nomor transaksi tidak valid.")
        return

    item = riwayat[int(pilih) - 1]
    nominal = item.get("nominal", 0)
    tipe = item.get("tipe")
    kat = item.get("kategori", "Lain-lain")

    konfirmasi = input_pilihan(
        f"Hapus transaksi {tipe} {kat} sebesar {format_rp(nominal)}? (y/n): ",
        ["y", "ya", "yes", "n", "tidak", "no"],
    )
    if konfirmasi not in ("y", "ya", "yes"):
        print("Penghapusan dibatalkan.")
        return

    if tipe == "pemasukan":
        if data["saldo"] < nominal:
            print("Tidak bisa dihapus karena saldo saat ini lebih kecil dari nominal pemasukan tersebut.")
            return
        data["saldo"] -= nominal
        data["pemasukan"] = max(0, data["pemasukan"] - nominal)
    elif tipe == "pengeluaran":
        data["saldo"] += nominal
        data["pengeluaran"] = max(0, data["pengeluaran"] - nominal)
        rincian = data.setdefault("rincian_pengeluaran", {})
        rincian[kat] = max(0, rincian.get(kat, 0) - nominal)

    riwayat.pop(int(pilih) - 1)
    print("Transaksi berhasil dihapus dan saldo diperbarui.")


def menu_riwayat(data):
    """Menu untuk melihat, memfilter, atau menghapus riwayat transaksi."""
    while True:
        print("\n===== RIWAYAT TRANSAKSI =====")
        print("1. Lihat semua riwayat")
        print("2. Filter pemasukan saja")
        print("3. Filter pengeluaran saja")
        print("4. Hapus / batalkan transaksi")
        print("5. Kembali")

        pilihan = input_pilihan("Pilih menu (1-5): ", ["1", "2", "3", "4", "5"])
        riwayat = data.get("riwayat", [])
        if pilihan == "1":
            _tampilkan_riwayat(riwayat)
        elif pilihan == "2":
            _tampilkan_riwayat([r for r in riwayat if r.get("tipe") == "pemasukan"])
        elif pilihan == "3":
            _tampilkan_riwayat([r for r in riwayat if r.get("tipe") == "pengeluaran"])
        elif pilihan == "4":
            _hapus_transaksi(data)
        else:
            return


def menu_budget(data):
    """Menu untuk mengatur batas anggaran (budget) per kategori pengeluaran."""
    budget = data.setdefault("budget", {k: 0 for k in KATEGORI})
    rincian = data.get("rincian_pengeluaran", {})

    while True:
        print("\n===== ANGGARAN (BUDGET) PER KATEGORI =====")
        for i, nama in enumerate(KATEGORI, start=1):
            batas = budget.get(nama, 0)
            terpakai = rincian.get(nama, 0)
            status_batas = format_rp(batas) if batas > 0 else "Belum diatur"
            print(f"{i}. {nama:<24} | Terpakai: {format_rp(terpakai):<13} | Batas: {status_batas}")
        print(f"{len(KATEGORI) + 1}. Kembali")

        valid = [str(n) for n in range(1, len(KATEGORI) + 2)]
        pilihan = input_pilihan(f"Pilih kategori untuk atur batas (1-{len(KATEGORI) + 1}): ", valid)
        if pilihan == str(len(KATEGORI) + 1):
            return

        kategori = KATEGORI[int(pilihan) - 1]
        nominal = input_nominal(f"Masukkan batas anggaran untuk {kategori} (Rp) ('batal' untuk kembali): ")
        if nominal is not None:
            budget[kategori] = nominal
            print(f"Anggaran {kategori} diatur menjadi {format_rp(nominal)}.")


if __name__ == "__main__":
    data_test = buat_data()

    print("=== TES 1: Menu Pemasukan ===")
    menu_pemasukan(data_test)

    print("\n=== TES 2: Menu Pengeluaran ===")
    menu_pengeluaran(data_test)

    print("\nData akhir setelah pengujian:", data_test)
