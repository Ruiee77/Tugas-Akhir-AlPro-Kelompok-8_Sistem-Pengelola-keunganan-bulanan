
import os

from pengeluaran_dan_pemasukan import format_rp


def total_pengeluaran(data):
    """Hitung total pengeluaran (mendukung angka total maupun dictionary kategori)."""
    pengeluaran = data.get("pengeluaran", 0)
    if isinstance(pengeluaran, dict):
        return sum(pengeluaran.values())
    return pengeluaran


def _cetak_batang(label, nilai, nilai_maks, total_acuan=0, lebar=24):
    """Cetak satu baris grafik batang ASCII untuk terminal."""
    panjang = int(round((nilai / nilai_maks) * lebar)) if nilai_maks > 0 else 0
    batang = "#" * panjang + "-" * (lebar - panjang)
    persen = f" ({(nilai / total_acuan) * 100:5.1f}%)" if total_acuan > 0 else ""
    print(f"{label:<24} | [{batang}]{persen} {format_rp(nilai)}")


def tampil_grafik_ringkasan(data):
    """Tampilkan grafik batang terminal untuk Pemasukan, Pengeluaran, Saldo, Tabungan, Uang Darurat."""
    item = [
        ("Pemasukan", data.get("pemasukan", 0)),
        ("Pengeluaran", total_pengeluaran(data)),
        ("Saldo", data.get("saldo", 0)),
        ("Tabungan", data.get("tabungan", 0)),
        ("Uang Darurat", data.get("uang_darurat", 0)),
    ]
    maks = max((v for _, v in item), default=0)
    print("\n--- GRAFIK RINGKASAN KEUANGAN ---")
    if maks <= 0:
        print("Belum ada data nominal untuk ditampilkan dalam grafik.")
        return
    for label, nilai in item:
        _cetak_batang(label, nilai, maks)


def tampil_grafik_kategori(data):
    """Tampilkan grafik batang terminal untuk proporsi pengeluaran per kategori."""
    rincian = data.get("rincian_pengeluaran", {})
    aktif = sorted(((k, v) for k, v in rincian.items() if v > 0), key=lambda x: x[1], reverse=True)
    print("\n--- GRAFIK PENGELUARAN PER KATEGORI ---")
    if not aktif:
        print("Belum ada pengeluaran yang tercatat untuk ditampilkan.")
        return
    total = sum(v for _, v in aktif)
    maks = aktif[0][1]
    for kategori, nilai in aktif:
        _cetak_batang(kategori[:24], nilai, maks, total_acuan=total)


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
        print("\n=== GRAFIK KEUANGAN ===")
        print("1. Grafik Batang Terminal: Ringkasan Keuangan")
        print("2. Grafik Batang Terminal: Pengeluaran per Kategori")
        print("3. Grafik Visual PNG (matplotlib)")
        print("4. Kembali")
        pilihan = input("Pilih grafik (1-4): ").strip()

        if pilihan == "1":
            tampil_grafik_ringkasan(data)
        elif pilihan == "2":
            tampil_grafik_kategori(data)
        elif pilihan == "3":
            simpan_grafik_visual(data)
        elif pilihan == "4":
            return
        else:
            print("Pilihan tidak valid, coba lagi.")


def menu_analisa(data):
    """Tampilkan menu analisa keuangan pengguna."""
    while True:
        print("\n=== ANALISA & GRAFIK ===")
        print("1. Saldo, tabungan, uang darurat & rasio tabungan")
        print("2. Perbandingan pemasukan dan pengeluaran")
        print("3. Rincian & persentase pengeluaran per kategori")
        print("4. Grafik Keuangan")
        print("5. Kembali ke menu utama")
        pilihan = input("Pilih menu (1-5): ").strip()

        if pilihan == "1":
            pemasukan = data.get("pemasukan", 0)
            tabungan = data.get("tabungan", 0)
            darurat = data.get("uang_darurat", 0)
            print("\n--- Saldo, Tabungan & Uang Darurat ---")
            print("Saldo        :", format_rp(data.get("saldo", 0)))
            print("Tabungan     :", format_rp(tabungan))
            print("Uang Darurat :", format_rp(darurat))
            if pemasukan > 0:
                rasio = ((tabungan + darurat) / pemasukan) * 100
                status = "Sehat (>= 20%)" if rasio >= 20 else "Perlu ditingkatkan (< 20%)"
                print(f"Rasio Simpan : {rasio:.1f}% dari pemasukan ({status})")

        elif pilihan == "2":
            pemasukan = data.get("pemasukan", 0)
            pengeluaran = total_pengeluaran(data)
            selisih = pemasukan - pengeluaran

            print("\n--- Pemasukan vs Pengeluaran ---")
            print("Pemasukan   :", format_rp(pemasukan))
            print("Pengeluaran :", format_rp(pengeluaran))

            if pengeluaran > pemasukan:
                print("PERINGATAN: Pengeluaran melebihi pemasukan!")
                print("Kekurangan  :", format_rp(abs(selisih)))
            else:
                print("Aman, pengeluaran masih di bawah pemasukan.")
                print("Sisa        :", format_rp(selisih))

        elif pilihan == "3":
            rincian = data.get("rincian_pengeluaran", {})
            print("\n--- Rincian Pengeluaran ---")
            if not rincian:
                print("Belum ada data rincian pengeluaran.")
            else:
                total = sum(rincian.values())
                urut = sorted(rincian.items(), key=lambda x: x[1], reverse=True)
                for kategori, nilai in urut:
                    persen = (nilai / total * 100) if total > 0 else 0
                    print(f"- {kategori:<24}: {format_rp(nilai):<14} ({persen:5.1f}%)")
                if urut and urut[0][1] > 0:
                    print(f"Kategori terbesar: {urut[0][0]} ({format_rp(urut[0][1])})")

        elif pilihan == "4":
            menu_grafik(data)

        elif pilihan == "5":
            return

        else:
            print("Pilihan tidak valid, coba lagi.")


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
