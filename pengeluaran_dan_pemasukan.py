

from datetime import datetime

from tui import (
    ABU,
    BOLD,
    HIJAU,
    KUNING,
    MERAH,
    PUTIH,
    RESET,
    TEAL,
    UNGU,
    cetak_error,
    cetak_info,
    cetak_sukses,
    header_halaman,
    jeda,
    kotak_menu,
)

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
    header_halaman("TAMBAH PEMASUKAN", f"Saldo saat ini: {format_rp(data['saldo'])}", warna=HIJAU)

    while True:
        nominal = input_nominal(
            f"{TEAL}▸{RESET} Masukkan nominal pemasukan (Rp) {ABU}(ketik 'batal' untuk kembali){RESET}: "
        )
        if nominal is None:
            cetak_info("Input pemasukan dibatalkan.")
            jeda()
            return False

        status = konfirmasi_nominal("Nominal pemasukan", nominal)
        if status == "ulang":
            continue
        if status == "batal":
            cetak_info("Input pemasukan dibatalkan.")
            jeda()
            return False

        catatan = input(f"{TEAL}▸{RESET} Catatan/sumber pemasukan {ABU}(opsional, Enter untuk lewati){RESET}: ").strip()
        data["saldo"] += nominal
        data["pemasukan"] += nominal
        _catat_riwayat(data, "pemasukan", "Pemasukan", nominal, catatan)
        print()
        cetak_sukses(f"Pemasukan {format_rp(nominal)} berhasil ditambahkan!")
        cetak_info(f"Saldo terbaru: {BOLD}{format_rp(data['saldo'])}{RESET}")
        jeda()
        return True


def menu_pemasukan(data):
    """Menu interaktif untuk menambah pemasukan."""
    while True:
        header_halaman("MENU PEMASUKAN", f"Saldo saat ini: {format_rp(data['saldo'])}", warna=HIJAU)
        kotak_menu(
            "PILIHAN PEMASUKAN",
            [
                f"{HIJAU}[1]{RESET} {BOLD}Tambah Pemasukan{RESET}  {ABU}(Catat uang masuk baru){RESET}",
                f"{ABU}[2]{RESET} Kembali ke Menu Utama",
            ],
            warna=HIJAU,
        )

        pilihan = input_pilihan(f"{TEAL}▸{RESET} Pilih menu (1/2): ", ["1", "2"])
        if pilihan == "1":
            tambah_pemasukan(data)
        else:
            return


# --------------------------------------------------------------- PENGELUARAN
def input_pengeluaran(data, kategori):
    """
    Input nominal pengeluaran untuk satu kategori dengan konfirmasi nominal.
    Return True jika tercatat, False jika gagal/dibatalkan.
    """
    data.setdefault("rincian_pengeluaran", {}).setdefault(kategori, 0)

    header_halaman(f"CATAT PENGELUARAN: {kategori.upper()}", f"Saldo saat ini: {format_rp(data['saldo'])}", warna=MERAH)

    if data["saldo"] <= 0:
        cetak_error("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu.")
        jeda()
        return False

    while True:
        nominal = input_nominal(
            f"{TEAL}▸{RESET} Masukkan nominal pengeluaran (Rp) {ABU}(ketik 'batal' untuk kembali){RESET}: "
        )
        if nominal is None:
            cetak_info("Input pengeluaran dibatalkan.")
            jeda()
            return False

        if nominal > data["saldo"]:
            cetak_error(
                f"Saldo tidak mencukupi (sisa saldo: {format_rp(data['saldo'])}). "
                "Masukkan nominal lebih kecil atau ketik 'batal'."
            )
            continue

        status = konfirmasi_nominal(f"Pengeluaran ({kategori})", nominal)
        if status == "ulang":
            continue
        if status == "batal":
            cetak_info("Input pengeluaran dibatalkan.")
            jeda()
            return False

        catatan = input(f"{TEAL}▸{RESET} Catatan pengeluaran {ABU}(opsional, Enter untuk lewati){RESET}: ").strip()
        print()
        _catat_pengeluaran(data, kategori, nominal, catatan)
        cetak_sukses(f"Berhasil mencatat {format_rp(nominal)} untuk {kategori}.")
        cetak_info(f"Sisa saldo: {BOLD}{format_rp(data['saldo'])}{RESET}")
        jeda()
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
        header_halaman("MENU PENGELUARAN", f"Sisa saldo tersedia: {format_rp(data['saldo'])}", warna=MERAH)
        baris_kat = []
        for i, nama in enumerate(KATEGORI, start=1):
            nilai_kat = data.get("rincian_pengeluaran", {}).get(nama, 0)
            baris_kat.append(f"{MERAH}[{i}]{RESET} {nama:<25} {ABU}│{RESET} Total: {PUTIH}{format_rp(nilai_kat)}{RESET}")
        baris_kat.append(f"{ABU}[{len(KATEGORI) + 1}]{RESET} Kembali ke Menu Utama")

        kotak_menu("PILIH KATEGORI PENGELUARAN", baris_kat, warna=MERAH)

        valid = [str(n) for n in range(1, len(KATEGORI) + 2)]
        pilihan = input_pilihan(f"{TEAL}▸{RESET} Pilih kategori (1-{len(KATEGORI) + 1}): ", valid)

        if pilihan == str(len(KATEGORI) + 1):
            return

        kategori = KATEGORI[int(pilihan) - 1]
        input_pengeluaran(data, kategori)


# ---------------------------------------------------------- RIWAYAT & BUDGET
def _tampilkan_riwayat(daftar_riwayat, judul="DAFTAR TRANSAKSI"):
    """Cetak daftar transaksi di dalam kotak rapi."""
    if not daftar_riwayat:
        kotak_menu(judul, [f"{ABU}Belum ada transaksi yang sesuai.{RESET}"], warna=KUNING)
        return
    baris = []
    for idx, item in enumerate(daftar_riwayat, start=1):
        tgl = item.get("tanggal", "-")
        tipe = item.get("tipe", "-")
        ikon = f"{HIJAU}▲ IN {RESET}" if tipe == "pemasukan" else f"{MERAH}▼ OUT{RESET}"
        kat = item.get("kategori", "-")[:18]
        nom = format_rp(item.get("nominal", 0))
        cat = item.get("catatan", "")
        teks_cat = f" {ABU}({cat[:14]}){RESET}" if cat else ""
        baris.append(f"{KUNING}[{idx}]{RESET} {ABU}{tgl}{RESET} {ikon} {kat:<18} {BOLD}{nom}{RESET}{teks_cat}")
    kotak_menu(judul, baris, warna=KUNING)


def _hapus_transaksi(data):
    """Hapus satu transaksi dari riwayat dan kembalikan saldo/totalnya."""
    riwayat = data.get("riwayat", [])
    if not riwayat:
        cetak_info("Riwayat kosong.")
        jeda()
        return

    header_halaman("HAPUS TRANSAKSI", "Pilih nomor transaksi yang ingin dibatalkan", warna=MERAH)
    _tampilkan_riwayat(riwayat, "PILIH TRANSAKSI UNTUK DIHAPUS")
    pilih = input(f"{TEAL}▸{RESET} Masukkan nomor transaksi {ABU}('batal' untuk kembali){RESET}: ").strip().lower()
    if pilih in ("batal", "b"):
        return
    if not pilih.isdigit() or not (1 <= int(pilih) <= len(riwayat)):
        cetak_error("Nomor transaksi tidak valid.")
        jeda()
        return

    item = riwayat[int(pilih) - 1]
    nominal = item.get("nominal", 0)
    tipe = item.get("tipe")
    kat = item.get("kategori", "Lain-lain")

    konfirmasi = input_pilihan(
        f"{KUNING}▸{RESET} Hapus transaksi {tipe} {kat} sebesar {format_rp(nominal)}? (y/n): ",
        ["y", "ya", "yes", "n", "tidak", "no"],
    )
    if konfirmasi not in ("y", "ya", "yes"):
        cetak_info("Penghapusan dibatalkan.")
        jeda()
        return

    if tipe == "pemasukan":
        if data["saldo"] < nominal:
            cetak_error("Tidak bisa dihapus karena saldo saat ini lebih kecil dari nominal pemasukan tersebut.")
            jeda()
            return
        data["saldo"] -= nominal
        data["pemasukan"] = max(0, data["pemasukan"] - nominal)
    elif tipe == "pengeluaran":
        data["saldo"] += nominal
        data["pengeluaran"] = max(0, data["pengeluaran"] - nominal)
        rincian = data.setdefault("rincian_pengeluaran", {})
        rincian[kat] = max(0, rincian.get(kat, 0) - nominal)

    riwayat.pop(int(pilih) - 1)
    cetak_sukses("Transaksi berhasil dihapus dan saldo diperbarui.")
    jeda()


def menu_riwayat(data):
    """Menu untuk melihat, memfilter, atau menghapus riwayat transaksi."""
    while True:
        header_halaman("RIWAYAT TRANSAKSI", "Lihat, filter, atau hapus catatan transaksi", warna=KUNING)
        kotak_menu(
            "PILIHAN RIWAYAT",
            [
                f"{KUNING}[1]{RESET} Lihat Semua Riwayat",
                f"{HIJAU}[2]{RESET} Filter Pemasukan Saja",
                f"{MERAH}[3]{RESET} Filter Pengeluaran Saja",
                f"{MERAH}[4]{RESET} Hapus / Batalkan Transaksi",
                f"{ABU}[5]{RESET} Kembali ke Menu Utama",
            ],
            warna=KUNING,
        )

        pilihan = input_pilihan(f"{TEAL}▸{RESET} Pilih menu (1-5): ", ["1", "2", "3", "4", "5"])
        riwayat = data.get("riwayat", [])
        if pilihan == "1":
            header_halaman("SEMUA RIWAYAT TRANSAKSI", warna=KUNING)
            _tampilkan_riwayat(riwayat)
            jeda()
        elif pilihan == "2":
            header_halaman("RIWAYAT PEMASUKAN", warna=HIJAU)
            _tampilkan_riwayat([r for r in riwayat if r.get("tipe") == "pemasukan"], "DAFTAR PEMASUKAN")
            jeda()
        elif pilihan == "3":
            header_halaman("RIWAYAT PENGELUARAN", warna=MERAH)
            _tampilkan_riwayat([r for r in riwayat if r.get("tipe") == "pengeluaran"], "DAFTAR PENGELUARAN")
            jeda()
        elif pilihan == "4":
            _hapus_transaksi(data)
        else:
            return


def menu_budget(data):
    """Menu untuk mengatur batas anggaran (budget) per kategori pengeluaran."""
    budget = data.setdefault("budget", {k: 0 for k in KATEGORI})
    rincian = data.get("rincian_pengeluaran", {})

    while True:
        header_halaman("ANGGARAN (BUDGET) PER KATEGORI", "Atur batas pengeluaran agar keuangan tetap terkontrol", warna=UNGU)
        baris = []
        for i, nama in enumerate(KATEGORI, start=1):
            batas = budget.get(nama, 0)
            terpakai = rincian.get(nama, 0)
            if batas <= 0:
                status = f"{ABU}Belum diatur{RESET}"
            elif terpakai > batas:
                status = f"{MERAH}Melebihi ({format_rp(batas)}){RESET}"
            else:
                status = f"{HIJAU}{format_rp(batas)}{RESET}"
            baris.append(f"{UNGU}[{i}]{RESET} {nama:<24} {ABU}│{RESET} Terpakai: {format_rp(terpakai):<13} {ABU}│{RESET} Batas: {status}")
        baris.append(f"{ABU}[{len(KATEGORI) + 1}]{RESET} Kembali ke Menu Utama")

        kotak_menu("DAFTAR ANGGARAN KATEGORI", baris, warna=UNGU)

        valid = [str(n) for n in range(1, len(KATEGORI) + 2)]
        pilihan = input_pilihan(f"{TEAL}▸{RESET} Pilih kategori untuk atur batas (1-{len(KATEGORI) + 1}): ", valid)
        if pilihan == str(len(KATEGORI) + 1):
            return

        kategori = KATEGORI[int(pilihan) - 1]
        nominal = input_nominal(f"{TEAL}▸{RESET} Batas anggaran untuk {kategori} (Rp) {ABU}('batal' untuk kembali){RESET}: ")
        if nominal is not None:
            budget[kategori] = nominal
            cetak_sukses(f"Anggaran {kategori} diatur menjadi {format_rp(nominal)}.")
            jeda()


if __name__ == "__main__":
    data_test = buat_data()

    print("=== TES 1: Menu Pemasukan ===")
    menu_pemasukan(data_test)

    print("\n=== TES 2: Menu Pengeluaran ===")
    menu_pengeluaran(data_test)

    print("\nData akhir setelah pengujian:", data_test)
