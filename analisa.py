
import os

from pengeluaran_dan_pemasukan import format_rp
from tui import (
    ABU,
    BIRU,
    BOLD,
    HIJAU,
    KUNING,
    MERAH,
    PUTIH,
    RESET,
    TEAL,
    UNGU,
    cetak_error,
    header_halaman,
    jeda,
    kotak_menu,
)


def total_pengeluaran(data):
    """Hitung total pengeluaran (mendukung angka total maupun dictionary kategori)."""
    pengeluaran = data.get("pengeluaran", 0)
    if isinstance(pengeluaran, dict):
        return sum(pengeluaran.values())
    return pengeluaran


def _cetak_batang(label, nilai, nilai_maks, total_acuan=0, lebar=24, warna=TEAL):
    """Buat satu baris grafik batang blok Unicode berwarna untuk terminal."""
    panjang = int(round((nilai / nilai_maks) * lebar)) if nilai_maks > 0 else 0
    batang = f"{warna}{'█' * panjang}{ABU}{'░' * (lebar - panjang)}{RESET}"
    persen = f" {PUTIH}{(nilai / total_acuan) * 100:5.1f}%{RESET}" if total_acuan > 0 else ""
    return f"{label:<22} [{batang}]{persen}  {BOLD}{format_rp(nilai)}{RESET}"


def tampil_grafik_ringkasan(data):
    """Tampilkan grafik batang terminal berwarna untuk Ringkasan Keuangan."""
    item = [
        ("Pemasukan", data.get("pemasukan", 0), HIJAU),
        ("Pengeluaran", total_pengeluaran(data), MERAH),
        ("Saldo", data.get("saldo", 0), TEAL),
        ("Tabungan", data.get("tabungan", 0), UNGU),
        ("Uang Darurat", data.get("uang_darurat", 0), KUNING),
    ]
    maks = max((v for _, v, _ in item), default=0)
    print()
    if maks <= 0:
        kotak_menu("GRAFIK RINGKASAN KEUANGAN", [f"{ABU}Belum ada data nominal untuk ditampilkan.{RESET}"])
        return
    baris = [_cetak_batang(label, nilai, maks, warna=wrn) for label, nilai, wrn in item]
    kotak_menu("GRAFIK RINGKASAN KEUANGAN", baris, warna=TEAL)


def tampil_grafik_kategori(data):
    """Tampilkan grafik batang terminal berwarna untuk proporsi pengeluaran per kategori."""
    rincian = data.get("rincian_pengeluaran", {})
    aktif = sorted(((k, v) for k, v in rincian.items() if v > 0), key=lambda x: x[1], reverse=True)
    print()
    if not aktif:
        kotak_menu("GRAFIK PENGELUARAN PER KATEGORI", [f"{ABU}Belum ada pengeluaran yang tercatat.{RESET}"], warna=MERAH)
        return
    total = sum(v for _, v in aktif)
    maks = aktif[0][1]
    palet = [MERAH, KUNING, TEAL, UNGU, BIRU, HIJAU]
    baris = [
        _cetak_batang(kategori[:22], nilai, maks, total_acuan=total, warna=palet[i % len(palet)])
        for i, (kategori, nilai) in enumerate(aktif)
    ]
    kotak_menu("GRAFIK PENGELUARAN PER KATEGORI", baris, warna=MERAH)


def simpan_grafik_visual(data):
    """Buat grafik visual (PNG) menggunakan matplotlib jika tersedia."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nLibrary 'matplotlib' belum terpasang.")
        print("Jalankan: pip install matplotlib")
        print("Sementara gunakan Grafik Terminal (opsi 1 atau 2).")
        return

    rincian = {k: v for k, v in data.get("rincian_pengeluaran", {}).items() if v > 0}
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    label_ringkasan = ["Pemasukan", "Pengeluaran", "Saldo", "Tabungan", "Darurat"]
    nilai_ringkasan = [
        data.get("pemasukan", 0),
        total_pengeluaran(data),
        data.get("saldo", 0),
        data.get("tabungan", 0),
        data.get("uang_darurat", 0),
    ]
    axes[0].bar(label_ringkasan, nilai_ringkasan, color=["#2ecc71", "#e74c3c", "#3498db", "#9b59b6", "#f39c12"])
    axes[0].set_title("Ringkasan Keuangan")
    axes[0].set_ylabel("Nominal (Rp)")
    axes[0].tick_params(axis="x", rotation=20)

    if rincian:
        axes[1].pie(rincian.values(), labels=rincian.keys(), autopct="%1.1f%%", startangle=140)
        axes[1].set_title("Proporsi Pengeluaran")
    else:
        axes[1].text(0.5, 0.5, "Belum ada pengeluaran", ha="center", va="center")
        axes[1].set_title("Proporsi Pengeluaran")

    plt.tight_layout()
    jalur_output = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grafik_keuangan.png")
    plt.savefig(jalur_output, dpi=150)
    print(f"\nGrafik visual berhasil disimpan ke: {jalur_output}")
    try:
        plt.show()
    except Exception:
        pass
    finally:
        plt.close(fig)


def menu_grafik(data):
    """Submenu untuk menampilkan berbagai grafik keuangan."""
    while True:
        header_halaman("GRAFIK KEUANGAN", "Visualisasi ringkasan dana dan pengeluaran per kategori", warna=TEAL)
        kotak_menu(
            "PILIHAN GRAFIK",
            [
                f"{TEAL}[1]{RESET} Grafik Batang Terminal: Ringkasan Keuangan",
                f"{MERAH}[2]{RESET} Grafik Batang Terminal: Pengeluaran per Kategori",
                f"{UNGU}[3]{RESET} Grafik Visual PNG (matplotlib)",
                f"{ABU}[4]{RESET} Kembali",
            ],
            warna=TEAL,
        )
        pilihan = input(f"{TEAL}▸{RESET} Pilih grafik (1-4): ").strip()

        if pilihan == "1":
            header_halaman("GRAFIK RINGKASAN KEUANGAN", warna=TEAL)
            tampil_grafik_ringkasan(data)
            jeda()
        elif pilihan == "2":
            header_halaman("GRAFIK PENGELUARAN PER KATEGORI", warna=MERAH)
            tampil_grafik_kategori(data)
            jeda()
        elif pilihan == "3":
            simpan_grafik_visual(data)
            jeda()
        elif pilihan == "4":
            return
        else:
            cetak_error("Pilihan tidak valid, coba lagi.")
            jeda()


def menu_analisa(data):
    """Tampilkan menu analisa keuangan pengguna."""
    while True:
        header_halaman("ANALISA KEUANGAN", "Rasio simpan, perbandingan arus kas & proporsi kategori", warna=TEAL)
        kotak_menu(
            "PILIHAN ANALISA",
            [
                f"{TEAL}[1]{RESET} Saldo, Tabungan, Uang Darurat & Rasio Simpan",
                f"{HIJAU}[2]{RESET} Perbandingan Pemasukan dan Pengeluaran",
                f"{MERAH}[3]{RESET} Rincian & Persentase Pengeluaran per Kategori",
                f"{UNGU}[4]{RESET} Grafik Pengeluaran per Kategori",
                f"{ABU}[5]{RESET} Kembali ke Menu Utama",
            ],
            warna=TEAL,
        )
        pilihan = input(f"{TEAL}▸{RESET} Pilih menu (1-5): ").strip()

        if pilihan == "1":
            pemasukan = data.get("pemasukan", 0)
            tabungan = data.get("tabungan", 0)
            darurat = data.get("uang_darurat", 0)
            baris = [
                f"Saldo        : {BOLD}{TEAL}{format_rp(data.get('saldo', 0))}{RESET}",
                f"Tabungan     : {BOLD}{UNGU}{format_rp(tabungan)}{RESET}",
                f"Uang Darurat : {BOLD}{KUNING}{format_rp(darurat)}{RESET}",
            ]
            if pemasukan > 0:
                rasio = ((tabungan + darurat) / pemasukan) * 100
                status = f"{HIJAU}Sehat (>= 20%){RESET}" if rasio >= 20 else f"{KUNING}Perlu ditingkatkan (< 20%){RESET}"
                baris.append(f"Rasio Simpan : {BOLD}{rasio:.1f}%{RESET} dari pemasukan ({status})")
            header_halaman("ANALISA SALDO & SIMPANAN", warna=TEAL)
            kotak_menu("SALDO, TABUNGAN & UANG DARURAT", baris, warna=TEAL)
            jeda()

        elif pilihan == "2":
            pemasukan = data.get("pemasukan", 0)
            pengeluaran = total_pengeluaran(data)
            selisih = pemasukan - pengeluaran

            baris = [
                f"Pemasukan   : {HIJAU}{format_rp(pemasukan)}{RESET}",
                f"Pengeluaran : {MERAH}{format_rp(pengeluaran)}{RESET}",
            ]
            if pengeluaran > pemasukan:
                baris.append(f"{MERAH}{BOLD}PERINGATAN: Pengeluaran melebihi pemasukan!{RESET}")
                baris.append(f"Kekurangan  : {MERAH}{format_rp(abs(selisih))}{RESET}")
            else:
                baris.append(f"{HIJAU}Aman, pengeluaran masih di bawah pemasukan.{RESET}")
                baris.append(f"Sisa        : {TEAL}{format_rp(selisih)}{RESET}")
            header_halaman("PEMASUKAN VS PENGELUARAN", warna=HIJAU)
            kotak_menu("PERBANDINGAN ARUS KAS", baris, warna=HIJAU)
            jeda()

        elif pilihan == "3":
            rincian = data.get("rincian_pengeluaran", {})
            header_halaman("RINCIAN PENGELUARAN PER KATEGORI", warna=MERAH)
            if not rincian:
                kotak_menu("RINCIAN PENGELUARAN", [f"{ABU}Belum ada data rincian pengeluaran.{RESET}"], warna=MERAH)
            else:
                total = sum(rincian.values())
                urut = sorted(rincian.items(), key=lambda x: x[1], reverse=True)
                baris = []
                for kategori, nilai in urut:
                    persen = (nilai / total * 100) if total > 0 else 0
                    baris.append(f"- {kategori:<24} : {format_rp(nilai):<14} ({persen:5.1f}%)")
                if urut and urut[0][1] > 0:
                    baris.append(f"{KUNING}Kategori terbesar: {urut[0][0]} ({format_rp(urut[0][1])}){RESET}")
                kotak_menu("RINCIAN PENGELUARAN", baris, warna=MERAH)
            jeda()

        elif pilihan == "4":
            header_halaman("GRAFIK PENGELUARAN PER KATEGORI", warna=MERAH)
            tampil_grafik_kategori(data)
            jeda()

        elif pilihan == "5":
            return

        else:
            cetak_error("Pilihan tidak valid, coba lagi.")
            jeda()


def selesai():
    """Return True kalau user mau berhenti, False kalau lanjut."""
    while True:
        jawab = input("\nApakah anda ingin selesai? (yes/no): ").strip().lower()
        if jawab == "yes":
            print("Terima kasih telah menggunakan program ini.")
            return True
        if jawab == "no":
            return False
        print("Ketik 'yes' atau 'no' saja.")


if __name__ == "__main__":
    data_uji = {
        "saldo": 1500000,
        "pemasukan": 2000000,
        "pengeluaran": 500000,
        "tabungan": 300000,
        "uang_darurat": 200000,
        "rincian_pengeluaran": {
            "Makanan & Minuman": 300000,
            "Transportasi": 200000,
        },
    }

    while True:
        print("\n=== DASHBOARD ===")
        print("Saldo       :", format_rp(data_uji["saldo"]))
        print("Pemasukan   :", format_rp(data_uji["pemasukan"]))
        print("Pengeluaran :", format_rp(total_pengeluaran(data_uji)))
        print("Tabungan    :", format_rp(data_uji["tabungan"]))

        menu_analisa(data_uji)
        if selesai():
            break
