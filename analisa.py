"""
analisa.py - Modul analisa keuangan & konfirmasi selesai.
"""
from pengeluaran_dan_pemasukan import format_rp


def total_pengeluaran(data):
    """Hitung total pengeluaran (mendukung angka total maupun dictionary kategori)."""
    pengeluaran = data.get("pengeluaran", 0)
    if isinstance(pengeluaran, dict):
        return sum(pengeluaran.values())
    return pengeluaran


def menu_analisa(data):
    """Tampilkan menu analisa keuangan pengguna."""
    while True:
        print("\n=== ANALISA ===")
        print("1. Saldo, tabungan & uang darurat")
        print("2. Perbandingan pemasukan dan pengeluaran")
        print("3. Rincian pengeluaran per kategori")
        print("4. Kembali ke menu utama")
        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan == "1":
            print("\n--- Saldo, Tabungan & Uang Darurat ---")
            print("Saldo        :", format_rp(data.get("saldo", 0)))
            print("Tabungan     :", format_rp(data.get("tabungan", 0)))
            print("Uang Darurat :", format_rp(data.get("uang_darurat", 0)))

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
                for kategori, nilai in rincian.items():
                    print(f"- {kategori:<20}: {format_rp(nilai)}")

        elif pilihan == "4":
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
