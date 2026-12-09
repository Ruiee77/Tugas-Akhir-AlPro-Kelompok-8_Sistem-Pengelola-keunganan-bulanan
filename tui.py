"""
tui.py - Modul Tampilan Terminal (Text UI) yang rapi, berwarna, dan terstruktur.
Menggunakan kode ANSI dan karakter box-drawing Unicode (100% library bawaan Python).
"""
import os
import re

# Aktifkan dukungan ANSI escape code pada terminal Windows (CMD / PowerShell)
if os.name == "nt":
    os.system("")

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

TEAL = "\033[96m"
HIJAU = "\033[92m"
MERAH = "\033[91m"
KUNING = "\033[93m"
UNGU = "\033[95m"
BIRU = "\033[94m"
PUTIH = "\033[97m"
ABU = "\033[90m"

_RE_ANSI = re.compile(r"\033\[[0-9;]*m")


def _panjang_tampil(teks):
    """Hitung panjang teks tanpa kode warna ANSI."""
    return len(_RE_ANSI.sub("", str(teks)))


def _pad(teks, lebar, rata="kiri"):
    """Tambahkan spasi sesuai lebar visual (mengabaikan kode ANSI)."""
    s = str(teks)
    sisa = max(0, lebar - _panjang_tampil(s))
    if rata == "kanan":
        return (" " * sisa) + s
    if rata == "tengah":
        kiri = sisa // 2
        kanan = sisa - kiri
        return (" " * kiri) + s + (" " * kanan)
    return s + (" " * sisa)


def bersihkan_layar():
    """Bersihkan layar terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def jeda(pesan="Tekan Enter untuk melanjutkan..."):
    """Tahan layar sebelum kembali ke menu."""
    try:
        input(f"\n{ABU}{pesan}{RESET}")
    except (KeyboardInterrupt, EOFError):
        pass


def cetak_sukses(pesan):
    print(f"{HIJAU}{BOLD}[OK]{RESET} {HIJAU}{pesan}{RESET}")


def cetak_error(pesan):
    print(f"{MERAH}{BOLD}[!]{RESET} {MERAH}{pesan}{RESET}")


def cetak_info(pesan):
    print(f"{TEAL}{BOLD}[i]{RESET} {TEAL}{pesan}{RESET}")


def banner_aplikasi(username=None):
    """Tampilkan header aplikasi bergaya dashboard di bagian atas terminal."""
    lebar = 76
    print(f"{TEAL}╔{'═' * lebar}╗{RESET}")
    judul = f"{BOLD}{PUTIH}  KELOLA UANG PRO{RESET} {TEAL}│{RESET} {ABU}Aplikasi Manajemen Keuangan Pribadi{RESET}"
    print(f"{TEAL}║{RESET}{_pad(judul, lebar)}{TEAL}║{RESET}")
    if username:
        info = f"  {HIJAU}●{RESET} Akun Aktif: {BOLD}{PUTIH}{username}{RESET}"
    else:
        info = f"  {KUNING}●{RESET} {ABU}Silakan login atau daftar untuk memulai{RESET}"
    print(f"{TEAL}║{RESET}{_pad(info, lebar)}{TEAL}║{RESET}")
    print(f"{TEAL}╚{'═' * lebar}╝{RESET}")


def header_halaman(judul, subjudul=None, warna=TEAL):
    """Bersihkan layar dan tampilkan header halaman submenu yang rapi."""
    bersihkan_layar()
    lebar = 76
    print(f"{warna}╔{'═' * lebar}╗{RESET}")
    print(f"{warna}║{RESET}{_pad(f'  {BOLD}{PUTIH}{judul}{RESET}', lebar)}{warna}║{RESET}")
    if subjudul:
        print(f"{warna}║{RESET}{_pad(f'  {ABU}{subjudul}{RESET}', lebar)}{warna}║{RESET}")
    print(f"{warna}╚{'═' * lebar}╝{RESET}")


def kotak_menu(judul, daftar_baris, lebar=76, warna=TEAL):
    """Render daftar menu atau informasi di dalam kotak Unicode rapi."""
    print(f"{warna}┌─ {BOLD}{PUTIH}{judul}{RESET} {warna}{'─' * max(1, lebar - len(judul) - 4)}┐{RESET}")
    for baris in daftar_baris:
        print(f"{warna}│{RESET} {_pad(baris, lebar - 2)} {warna}│{RESET}")
    print(f"{warna}└{'─' * lebar}┘{RESET}")


def bar_progres(nilai, maks, lebar=22, warna=TEAL):
    """Buat progress bar blok Unicode berwarna."""
    if maks <= 0:
        isi = 0
        persen = 0.0
    else:
        rasio = min(1.0, max(0.0, nilai / maks))
        isi = int(round(rasio * lebar))
        persen = (nilai / maks) * 100
    blok = f"{warna}{'█' * isi}{ABU}{'░' * (lebar - isi)}{RESET}"
    return f"[{blok}] {persen:5.1f}%"


def tampil_dashboard_kaya(data, username=None, format_rp=None):
    """Tampilkan dashboard lengkap dengan kartu metrik, grafik mini, dan riwayat terbaru."""
    if format_rp is None:
        format_rp = lambda x: f"Rp {x:,.0f}".replace(",", ".")

    saldo = data.get("saldo", 0)
    pemasukan = data.get("pemasukan", 0)
    pengeluaran = data.get("pengeluaran", 0)
    tabungan = data.get("tabungan", 0)
    darurat = data.get("uang_darurat", 0)
    target_tab = data.get("target_tabungan", 0)
    target_dar = data.get("target_uang_darurat", 0)

    lebar = 76
    banner_aplikasi(username)

    # Panel 1: Ringkasan Saldo & Arus Kas
    kolom_kiri = [
        f"{ABU}Saldo Tersedia :{RESET} {BOLD}{TEAL}{format_rp(saldo)}{RESET}",
        f"{ABU}Pemasukan      :{RESET} {HIJAU}{format_rp(pemasukan)}{RESET}",
        f"{ABU}Pengeluaran    :{RESET} {MERAH}{format_rp(pengeluaran)}{RESET}",
    ]
    kolom_kanan = [
        f"{ABU}Tabungan       :{RESET} {UNGU}{format_rp(tabungan)}{RESET}",
        f"{ABU}Uang Darurat   :{RESET} {KUNING}{format_rp(darurat)}{RESET}",
    ]
    if pemasukan > 0:
        saving_rate = ((tabungan + darurat) / pemasukan) * 100
        warna_sr = HIJAU if saving_rate >= 20 else KUNING
        kolom_kanan.append(f"{ABU}Saving Rate    :{RESET} {warna_sr}{saving_rate:.1f}%{RESET}")
    else:
        kolom_kanan.append(f"{ABU}Saving Rate    :{RESET} {ABU}0.0%{RESET}")

    print(f"{BIRU}┌─ {BOLD}{PUTIH}RINGKASAN KEUANGAN{RESET} {BIRU}{'─' * 55}┐{RESET}")
    for i in range(3):
        kiri_pad = _pad("  " + kolom_kiri[i], 37)
        kanan_pad = _pad(kolom_kanan[i], 37)
        print(f"{BIRU}│{RESET}{kiri_pad}{BIRU}│{RESET} {kanan_pad}{BIRU}│{RESET}")
    print(f"{BIRU}└{'─' * 37}┴{'─' * 38}┘{RESET}")

    # Panel 2: Target Dana (jika ada)
    if target_tab > 0 or target_dar > 0:
        baris_target = []
        if target_tab > 0:
            baris_target.append(f"Tabungan     {bar_progres(tabungan, target_tab, 20, UNGU)}  ({format_rp(tabungan)} / {format_rp(target_tab)})")
        if target_dar > 0:
            baris_target.append(f"Uang Darurat {bar_progres(darurat, target_dar, 20, KUNING)}  ({format_rp(darurat)} / {format_rp(target_dar)})")
        kotak_menu("PROGRES TARGET DANA", baris_target, lebar=lebar, warna=UNGU)

    # Panel 3: Mini Grafik Arus Dana
    item_grafik = [
        ("Pemasukan", pemasukan, HIJAU),
        ("Pengeluaran", pengeluaran, MERAH),
        ("Saldo", saldo, TEAL),
        ("Tabungan", tabungan, UNGU),
        ("Uang Darurat", darurat, KUNING),
    ]
    maks_g = max((v for _, v, _ in item_grafik), default=0)
    baris_grafik = []
    if maks_g <= 0:
        baris_grafik.append(f"{ABU}Belum ada data transaksi untuk ditampilkan dalam grafik.{RESET}")
    else:
        for lbl, val, wrn in item_grafik:
            isi = int(round((val / maks_g) * 26))
            batang = f"{wrn}{'█' * isi}{ABU}{'░' * (26 - isi)}{RESET}"
            baris_grafik.append(f"{_pad(lbl, 13)} {batang}  {PUTIH}{format_rp(val)}{RESET}")
    kotak_menu("GRAFIK RINGKASAN DANA", baris_grafik, lebar=lebar, warna=TEAL)

    # Panel 4: 3 Transaksi Terakhir
    riwayat = data.get("riwayat", [])
    if riwayat:
        terbaru = list(reversed(riwayat))[:3]
        baris_riwayat = []
        for r in terbaru:
            tipe = r.get("tipe", "-")
            ikon = f"{HIJAU}▲ IN {RESET}" if tipe == "pemasukan" else f"{MERAH}▼ OUT{RESET}"
            tgl = r.get("tanggal", "-")
            kat = r.get("kategori", "-")[:20]
            nom = format_rp(r.get("nominal", 0))
            baris_riwayat.append(f"{ABU}{tgl}{RESET}  {ikon}  {_pad(kat, 20)}  {BOLD}{nom}{RESET}")
        kotak_menu("TRANSAKSI TERBARU", baris_riwayat, lebar=lebar, warna=ABU)
