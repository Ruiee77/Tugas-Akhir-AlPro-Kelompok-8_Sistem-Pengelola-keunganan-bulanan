"""
menu_nadib_apdet.py - Modul alokasi sisa uang (Uang Darurat & Tabungan).
"""
from pengeluaran_dan_pemasukan import (
    buat_data,
    input_nominal,
    input_pilihan,
    rp,
)
from tui import (
    ABU,
    BOLD,
    HIJAU,
    KUNING,
    PUTIH,
    RESET,
    TEAL,
    UNGU,
    bar_progres,
    cetak_error,
    cetak_info,
    cetak_sukses,
    header_halaman,
    jeda,
    kotak_menu,
)


# ---------------------------------------------------------------- SISA UANG
def alokasi_saldo(data, tujuan, kunci):
    """Pindahkan sebagian saldo ke `kunci` ('uang_darurat' / 'tabungan')."""
    header_halaman(f"ALOKASI KE {tujuan.upper()}", f"Saldo tersedia: {rp(data['saldo'])}", warna=UNGU)

    if data["saldo"] <= 0:
        cetak_error("Saldo anda tidak mencukupi. Isi pemasukan anda terlebih dahulu.")
        jeda()
        return False

    nominal = input_nominal(
        f"{TEAL}▸{RESET} Masukkan nominal untuk {tujuan} (Rp) {ABU}('batal' untuk kembali){RESET}: "
    )
    if nominal is None:
        cetak_info("Input dibatalkan.")
        jeda()
        return False

    if nominal > data["saldo"]:
        cetak_error("Saldo anda tidak mencukupi untuk alokasi tersebut.")
        jeda()
        return False

    data["saldo"] -= nominal
    data[kunci] += nominal
    print()
    cetak_sukses(f"Berhasil mengalokasikan {rp(nominal)} ke {tujuan}.")
    cetak_info(f"Sisa saldo: {BOLD}{rp(data['saldo'])}{RESET}")
    jeda()
    return True


def tarik_alokasi(data, asal, kunci):
    """Tarik sebagian dana dari `kunci` ('uang_darurat' / 'tabungan') kembali ke saldo."""
    tersedia = data.get(kunci, 0)
    header_halaman(f"TARIK DANA DARI {asal.upper()}", f"Dana {asal} tersedia: {rp(tersedia)}", warna=KUNING)

    if tersedia <= 0:
        cetak_error(f"Dana {asal} kosong.")
        jeda()
        return False

    nominal = input_nominal(
        f"{TEAL}▸{RESET} Nominal penarikan dari {asal} (Rp) {ABU}('batal' untuk kembali){RESET}: "
    )
    if nominal is None:
        cetak_info("Penarikan dibatalkan.")
        jeda()
        return False

    if nominal > tersedia:
        cetak_error(f"Dana {asal} tidak mencukupi untuk penarikan tersebut.")
        jeda()
        return False

    data[kunci] -= nominal
    data["saldo"] += nominal
    print()
    cetak_sukses(f"Berhasil menarik {rp(nominal)} dari {asal} ke saldo.")
    cetak_info(f"Saldo terbaru: {BOLD}{rp(data['saldo'])}{RESET}")
    jeda()
    return True


def _format_progres(nilai, target, warna=UNGU):
    """Tampilkan progress bar target jika target > 0."""
    if target <= 0:
        return f"{ABU}(Target belum diatur){RESET}"
    return f"{bar_progres(nilai, target, 16, warna)} {ABU}Target: {rp(target)}{RESET}"


def atur_target(data):
    """Atur target nominal untuk Uang Darurat atau Tabungan."""
    header_halaman("ATUR TARGET DANA", "Tetapkan target untuk Tabungan atau Uang Darurat", warna=UNGU)
    kotak_menu(
        "PILIH TARGET",
        [
            f"{KUNING}[1]{RESET} Target Uang Darurat",
            f"{UNGU}[2]{RESET} Target Tabungan",
            f"{ABU}[3]{RESET} Kembali",
        ],
        warna=UNGU,
    )
    pilih = input_pilihan(f"{TEAL}▸{RESET} Pilih (1-3): ", ["1", "2", "3"])
    if pilih == "3":
        return

    label = "Uang Darurat" if pilih == "1" else "Tabungan"
    kunci = "target_uang_darurat" if pilih == "1" else "target_tabungan"
    nominal = input_nominal(f"{TEAL}▸{RESET} Masukkan target {label} (Rp) {ABU}('batal' untuk kembali){RESET}: ")
    if nominal is not None:
        data[kunci] = nominal
        cetak_sukses(f"Target {label} diatur menjadi {rp(nominal)}.")
        jeda()


def menu_sisa_uang(data):
    """Menu sisa uang: alokasi/tarik dana uang darurat & tabungan, serta atur target."""
    while True:
        prog_darurat = _format_progres(data["uang_darurat"], data.get("target_uang_darurat", 0), KUNING)
        prog_tabungan = _format_progres(data["tabungan"], data.get("target_tabungan", 0), UNGU)

        header_halaman("TABUNGAN & UANG DARURAT", f"Saldo utama tersedia: {rp(data['saldo'])}", warna=UNGU)
        kotak_menu(
            "STATUS DANA SIMPANAN",
            [
                f"Saldo Utama  : {BOLD}{TEAL}{rp(data['saldo'])}{RESET}",
                f"Uang Darurat : {BOLD}{KUNING}{rp(data['uang_darurat'])}{RESET}  {prog_darurat}",
                f"Tabungan     : {BOLD}{UNGU}{rp(data['tabungan'])}{RESET}  {prog_tabungan}",
            ],
            warna=UNGU,
        )
        kotak_menu(
            "PILIHAN AKSI",
            [
                f"{KUNING}[1]{RESET} Alokasi ke Uang Darurat    {KUNING}[3]{RESET} Tarik dari Uang Darurat ke Saldo",
                f"{UNGU}[2]{RESET} Alokasi ke Tabungan        {UNGU}[4]{RESET} Tarik dari Tabungan ke Saldo",
                f"{HIJAU}[5]{RESET} Atur Target Tabungan / Uang Darurat",
                f"{ABU}[6]{RESET} Kembali ke Menu Utama",
            ],
            warna=TEAL,
        )

        pilihan = input_pilihan(f"{TEAL}▸{RESET} Pilih menu (1-6): ", ["1", "2", "3", "4", "5", "6"])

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
