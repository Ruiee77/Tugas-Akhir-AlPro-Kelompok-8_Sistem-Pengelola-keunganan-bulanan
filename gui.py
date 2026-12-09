"""
gui.py - Antarmuka Grafis (UI) Desktop untuk Aplikasi Kelola Uang.
Menggunakan Tkinter dengan tema Dark Fintech (terinspirasi dari Finance Tracker)
dan navigasi Dashboard di sidebar kiri. Terhubung langsung dengan users.json & keuangan.json.
"""
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from analisa import simpan_grafik_visual, total_pengeluaran
from login import _buat_hash, _cocok, muat_akun, simpan_akun
from main import muat_data_pengguna, simpan_data_pengguna
from pengeluaran_dan_pemasukan import KATEGORI, format_rp

# Palet warna Dark Fintech (sesuai referensi)
BG_MAIN = "#1A1A2E"
BG_SIDEBAR = "#121324"
BG_CARD = "#16213E"
BG_INPUT = "#121324"
BORDER_CARD = "#272B45"
SIDEBAR_HOVER = "#1F2947"

TEXT_MAIN = "#F7FFF7"
TEXT_MUTED = "#9EABB8"

ACCENT_TEAL = "#4ECDC4"
ACCENT_CORAL = "#FF6B6B"
ACCENT_PURPLE = "#A78BFA"
ACCENT_AMBER = "#FBBF24"
ACCENT_BLUE = "#38BDF8"

PALET_KATEGORI = [
    "#4ECDC4",
    "#FF6B6B",
    "#A78BFA",
    "#FBBF24",
    "#38BDF8",
    "#34D399",
    "#F472B6",
    "#FB923C",
]


def _parse_nominal(teks):
    """Ubah input seperti '50.000' atau 'Rp 50000' menjadi int > 0, atau None."""
    bersih = teks.strip().lower().replace("rp", "").replace(".", "").replace(",", "").replace(" ", "")
    if not bersih.isdigit():
        return None
    nilai = int(bersih)
    return nilai if nilai > 0 else None


class KelolaUangApp(tk.Tk):
    """Jendela utama aplikasi Kelola Uang dengan tema Dark Fintech."""

    def __init__(self):
        super().__init__()
        self.title("Kelola Uang - Finance Tracker Pro")
        self.geometry("1120x700")
        self.minsize(960, 600)
        self.configure(bg=BG_MAIN)

        self.username = None
        self.data = None
        self.halaman_aktif = None
        self.tombol_nav = {}

        self._atur_gaya()
        self.protocol("WM_DELETE_WINDOW", self._saat_tutup)
        self.tampilkan_login()

    def _atur_gaya(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Dark.Treeview",
            background=BG_CARD,
            foreground=TEXT_MAIN,
            fieldbackground=BG_CARD,
            bordercolor=BORDER_CARD,
            borderwidth=0,
            rowheight=28,
            font=("Segoe UI", 9),
        )
        style.map(
            "Dark.Treeview",
            background=[("selected", "#27375D")],
            foreground=[("selected", ACCENT_TEAL)],
        )
        style.configure(
            "Dark.Treeview.Heading",
            background=BG_INPUT,
            foreground=TEXT_MUTED,
            bordercolor=BORDER_CARD,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Dark.Treeview.Heading", background=[("active", SIDEBAR_HOVER)])

        style.configure(
            "Dark.TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_INPUT,
            foreground=TEXT_MAIN,
            arrowcolor=ACCENT_TEAL,
            bordercolor=BORDER_CARD,
            padding=5,
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", BG_INPUT)],
            foreground=[("readonly", TEXT_MAIN)],
            selectbackground=[("readonly", BG_INPUT)],
            selectforeground=[("readonly", TEXT_MAIN)],
        )

        style.configure(
            "Teal.Horizontal.TProgressbar",
            troughcolor=BG_INPUT,
            background=ACCENT_TEAL,
            bordercolor=BORDER_CARD,
            thickness=10,
        )
        style.configure(
            "Dark.TRadiobutton",
            background=BG_MAIN,
            foreground=TEXT_MAIN,
            font=("Segoe UI", 9),
        )
        style.map("Dark.TRadiobutton", background=[("active", BG_MAIN)], foreground=[("selected", ACCENT_TEAL)])

    def _buat_entry_gelap(self, parent, width=32, show=""):
        """Buat kotak input gelap sesuai tema referensi."""
        return tk.Entry(
            parent,
            width=width,
            show=show,
            bg=BG_INPUT,
            fg=TEXT_MAIN,
            insertbackground=ACCENT_TEAL,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER_CARD,
            highlightcolor=ACCENT_TEAL,
            font=("Segoe UI", 10),
        )

    def _buat_kartu(self, parent, padx=18, pady=16):
        """Buat container kartu dengan warna dan border sesuai referensi."""
        return tk.Frame(
            parent,
            bg=BG_CARD,
            padx=padx,
            pady=pady,
            highlightthickness=1,
            highlightbackground=BORDER_CARD,
        )

    def _bersihkan_root(self):
        for widget in self.winfo_children():
            widget.destroy()

    def _simpan(self):
        if self.username and self.data is not None:
            simpan_data_pengguna(self.username, self.data)

    def _saat_tutup(self):
        self._simpan()
        self.destroy()

    # ------------------------------------------------------------ HALAMAN LOGIN
    def tampilkan_login(self):
        self._bersihkan_root()
        self.username = None
        self.data = None

        wadah = tk.Frame(self, bg=BG_MAIN)
        wadah.pack(expand=True, fill="both")

        kartu = self._buat_kartu(wadah, padx=36, pady=32)
        kartu.place(relx=0.5, rely=0.5, anchor="center", width=400)

        badge = tk.Frame(kartu, bg=BG_CARD)
        badge.pack(pady=(0, 6))
        tk.Label(
            badge,
            text="KELOLA UANG",
            font=("Segoe UI", 18, "bold"),
            bg=BG_CARD,
            fg=TEXT_MAIN,
        ).pack(side="left")
        tk.Label(
            badge,
            text=" Pro ",
            font=("Segoe UI", 9, "bold"),
            bg=BG_INPUT,
            fg=ACCENT_TEAL,
            padx=6,
            pady=2,
        ).pack(side="left", padx=(8, 0))

        tk.Label(
            kartu,
            text="Pengatur Keuangan, Tabungan & Target Impian",
            font=("Segoe UI", 9),
            bg=BG_CARD,
            fg=TEXT_MUTED,
        ).pack(pady=(0, 22))

        tk.Label(kartu, text="Username", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(anchor="w")
        ent_user = self._buat_entry_gelap(kartu, width=36)
        ent_user.pack(fill="x", pady=(5, 14), ipady=6)
        ent_user.focus_set()

        tk.Label(kartu, text="Password", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(anchor="w")
        ent_pass = self._buat_entry_gelap(kartu, width=36, show="*")
        ent_pass.pack(fill="x", pady=(5, 20), ipady=6)

        def proses_login(_event=None):
            user = ent_user.get().strip()
            pw = ent_pass.get().strip()
            if not user or not pw:
                messagebox.showwarning("Peringatan", "Username dan password tidak boleh kosong.")
                return
            akun = muat_akun()
            if user in akun and _cocok(akun[user], pw):
                self.username = user
                self.data = muat_data_pengguna(user)
                self.tampilkan_utama()
            else:
                messagebox.showerror("Gagal Login", "Username atau password salah.")

        def proses_daftar():
            user = ent_user.get().strip()
            pw = ent_pass.get().strip()
            if not user or not pw:
                messagebox.showwarning("Peringatan", "Isi username dan password baru terlebih dahulu.")
                return
            akun = muat_akun()
            if user in akun:
                messagebox.showerror("Gagal Daftar", "Username sudah terdaftar.")
                return
            akun[user] = _buat_hash(pw)
            try:
                simpan_akun(akun)
            except OSError:
                messagebox.showerror("Error", "Gagal menyimpan akun ke users.json.")
                return
            messagebox.showinfo("Berhasil", f"Akun '{user}' berhasil didaftarkan. Silakan klik Login.")

        ent_pass.bind("<Return>", proses_login)

        tk.Button(
            kartu,
            text="Masuk ke Dashboard",
            command=proses_login,
            bg=ACCENT_TEAL,
            fg=BG_MAIN,
            activebackground="#3dbfb6",
            activeforeground=BG_MAIN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            pady=9,
        ).pack(fill="x", pady=(0, 8))

        tk.Button(
            kartu,
            text="Daftar Akun Baru",
            command=proses_daftar,
            bg=BORDER_CARD,
            fg=TEXT_MAIN,
            activebackground=SIDEBAR_HOVER,
            activeforeground=TEXT_MAIN,
            font=("Segoe UI", 10),
            relief="flat",
            cursor="hand2",
            pady=8,
        ).pack(fill="x")

    # ------------------------------------------------------------ KERANGKA UTAMA
    def tampilkan_utama(self):
        self._bersihkan_root()

        # Sidebar Dashboard di sisi kiri
        sidebar = tk.Frame(
            self,
            bg=BG_SIDEBAR,
            width=240,
            highlightthickness=1,
            highlightbackground=BORDER_CARD,
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Header Branding Sidebar
        brand = tk.Frame(sidebar, bg=BG_SIDEBAR, padx=16, pady=18)
        brand.pack(fill="x")
        tk.Label(
            brand,
            text="Finance Tracker",
            font=("Segoe UI", 14, "bold"),
            bg=BG_SIDEBAR,
            fg=TEXT_MAIN,
        ).pack(anchor="w")
        tk.Label(
            brand,
            text=f"Akun aktif: {self.username}",
            font=("Segoe UI", 9),
            bg=BG_SIDEBAR,
            fg=ACCENT_TEAL,
        ).pack(anchor="w", pady=(2, 0))

        tk.Frame(sidebar, height=1, bg=BORDER_CARD).pack(fill="x", padx=14, pady=(0, 10))

        tk.Label(
            sidebar,
            text="MENU DASHBOARD",
            font=("Segoe UI", 8, "bold"),
            bg=BG_SIDEBAR,
            fg=TEXT_MUTED,
            anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 6))

        # Area utama di sisi kanan
        kanan = tk.Frame(self, bg=BG_MAIN)
        kanan.pack(side="right", expand=True, fill="both")

        # Top Header Bar
        topbar = tk.Frame(
            kanan,
            bg=BG_CARD,
            padx=22,
            pady=14,
            highlightthickness=1,
            highlightbackground=BORDER_CARD,
        )
        topbar.pack(fill="x", padx=20, pady=(16, 10))

        judul_box = tk.Frame(topbar, bg=BG_CARD)
        judul_box.pack(side="left")
        self.lbl_judul = tk.Label(judul_box, text="Dashboard", font=("Segoe UI", 15, "bold"), bg=BG_CARD, fg=TEXT_MAIN)
        self.lbl_judul.pack(anchor="w")
        self.lbl_subjudul = tk.Label(
            judul_box, text="Ringkasan keuangan pribadi Anda", font=("Segoe UI", 9), bg=BG_CARD, fg=TEXT_MUTED
        )
        self.lbl_subjudul.pack(anchor="w")

        aksi_box = tk.Frame(topbar, bg=BG_CARD)
        aksi_box.pack(side="right")
        tk.Button(
            aksi_box,
            text="+ Pengeluaran",
            command=lambda: self._buka_halaman("pengeluaran", self._halaman_pengeluaran),
            bg=ACCENT_CORAL,
            fg=BG_MAIN,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2",
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            aksi_box,
            text="+ Pemasukan",
            command=lambda: self._buka_halaman("pemasukan", self._halaman_pemasukan),
            bg=ACCENT_TEAL,
            fg=BG_MAIN,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2",
        ).pack(side="right")

        self.konten = tk.Frame(kanan, bg=BG_MAIN)
        self.konten.pack(expand=True, fill="both", padx=20, pady=(4, 18))

        menu_items = [
            ("dashboard", "Dashboard Utama", self._halaman_dashboard),
            ("pemasukan", "Pemasukan", self._halaman_pemasukan),
            ("pengeluaran", "Pengeluaran", self._halaman_pengeluaran),
            ("alokasi", "Tabungan & Darurat", self._halaman_alokasi),
            ("grafik", "Grafik & Analisa", self._halaman_grafik),
            ("riwayat", "Riwayat Transaksi", self._halaman_riwayat),
            ("budget", "Anggaran (Budget)", self._halaman_budget),
            ("akun", "Pengaturan Akun", self._halaman_akun),
        ]

        self.tombol_nav = {}
        for kunci, label, builder in menu_items:
            btn = tk.Button(
                sidebar,
                text=f"  {label}",
                anchor="w",
                font=("Segoe UI", 10),
                bg=BG_SIDEBAR,
                fg=TEXT_MUTED,
                activebackground=SIDEBAR_HOVER,
                activeforeground=TEXT_MAIN,
                relief="flat",
                bd=0,
                padx=16,
                pady=9,
                cursor="hand2",
                command=lambda k=kunci, fn=builder: self._buka_halaman(k, fn),
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.tombol_nav[kunci] = btn

        tk.Button(
            sidebar,
            text="  Logout / Ganti Akun",
            anchor="w",
            font=("Segoe UI", 10, "bold"),
            bg="#2D1B2E",
            fg=ACCENT_CORAL,
            activebackground="#422138",
            activeforeground=ACCENT_CORAL,
            relief="flat",
            bd=0,
            padx=16,
            pady=10,
            cursor="hand2",
            command=self._logout,
        ).pack(side="bottom", fill="x", padx=10, pady=14)

        self._buka_halaman("dashboard", self._halaman_dashboard)

    def _buka_halaman(self, kunci, builder):
        self.halaman_aktif = kunci
        for k, btn in self.tombol_nav.items():
            if k == kunci:
                btn.configure(bg=SIDEBAR_HOVER, fg=ACCENT_TEAL, font=("Segoe UI", 10, "bold"))
            else:
                btn.configure(bg=BG_SIDEBAR, fg=TEXT_MUTED, font=("Segoe UI", 10))
        for widget in self.konten.winfo_children():
            widget.destroy()
        builder()

    def _set_header(self, judul, subjudul):
        self.lbl_judul.configure(text=judul)
        self.lbl_subjudul.configure(text=subjudul)

    def _logout(self):
        self._simpan()
        self.tampilkan_login()

    def _buat_kartu_metrik(self, parent, judul, nilai, warna, kolom):
        kartu = self._buat_kartu(parent, padx=14, pady=12)
        kartu.grid(row=0, column=kolom, sticky="nsew", padx=5)
        tk.Frame(kartu, height=3, bg=warna).pack(fill="x", pady=(0, 8))
        tk.Label(kartu, text=judul, font=("Segoe UI", 9), bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w")
        tk.Label(kartu, text=format_rp(nilai), font=("Segoe UI", 13, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w", pady=(4, 0)
        )

    # --------------------------------------------------------------- DASHBOARD
    def _halaman_dashboard(self):
        self._set_header("Dashboard Keuangan", f"Ringkasan dana & grafik visual untuk akun {self.username}")

        baris_kartu = tk.Frame(self.konten, bg=BG_MAIN)
        baris_kartu.pack(fill="x", pady=(0, 12))
        for i in range(5):
            baris_kartu.columnconfigure(i, weight=1)

        pemasukan = self.data.get("pemasukan", 0)
        pengeluaran = total_pengeluaran(self.data)
        tabungan = self.data.get("tabungan", 0)
        darurat = self.data.get("uang_darurat", 0)

        self._buat_kartu_metrik(baris_kartu, "Saldo Tersedia", self.data.get("saldo", 0), ACCENT_BLUE, 0)
        self._buat_kartu_metrik(baris_kartu, "Total Pemasukan", pemasukan, ACCENT_TEAL, 1)
        self._buat_kartu_metrik(baris_kartu, "Total Pengeluaran", pengeluaran, ACCENT_CORAL, 2)
        self._buat_kartu_metrik(baris_kartu, "Tabungan", tabungan, ACCENT_PURPLE, 3)
        self._buat_kartu_metrik(baris_kartu, "Uang Darurat", darurat, ACCENT_AMBER, 4)

        # Dua panel grafik berdampingan di Dashboard
        baris_grafik = tk.Frame(self.konten, bg=BG_MAIN)
        baris_grafik.pack(fill="both", expand=True)
        baris_grafik.columnconfigure(0, weight=1)
        baris_grafik.columnconfigure(1, weight=1)
        baris_grafik.rowconfigure(0, weight=1)

        kiri = self._buat_kartu(baris_grafik, padx=16, pady=14)
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        hdr_kiri = tk.Frame(kiri, bg=BG_CARD)
        hdr_kiri.pack(fill="x", pady=(0, 8))
        tk.Label(hdr_kiri, text="Ringkasan Arus Dana", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            side="left"
        )
        if pemasukan > 0:
            rasio = ((tabungan + darurat) / pemasukan) * 100
            tk.Label(
                hdr_kiri,
                text=f"Saving Rate: {rasio:.1f}%",
                font=("Segoe UI", 9, "bold"),
                bg=BG_CARD,
                fg=ACCENT_TEAL if rasio >= 20 else ACCENT_AMBER,
            ).pack(side="right")

        kanvas_kiri = tk.Canvas(kiri, bg=BG_CARD, highlightthickness=0)
        kanvas_kiri.pack(fill="both", expand=True)
        kanvas_kiri.bind("<Configure>", lambda _e: self._gambar_bar_ringkasan(kanvas_kiri))

        kanan = self._buat_kartu(baris_grafik, padx=16, pady=14)
        kanan.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        tk.Label(
            kanan, text="Proporsi Pengeluaran", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=TEXT_MAIN
        ).pack(anchor="w", pady=(0, 8))
        kanvas_kanan = tk.Canvas(kanan, bg=BG_CARD, highlightthickness=0)
        kanvas_kanan.pack(fill="both", expand=True)
        kanvas_kanan.bind("<Configure>", lambda _e: self._gambar_grafik_kategori(kanvas_kanan))

    # --------------------------------------------------------------- PEMASUKAN
    def _halaman_pemasukan(self):
        self._set_header("Tambah Pemasukan", f"Saldo tersedia saat ini: {format_rp(self.data['saldo'])}")

        kartu = self._buat_kartu(self.konten, padx=24, pady=22)
        kartu.pack(anchor="nw", fill="x")

        tk.Label(kartu, text="Nominal Pemasukan (Rp)", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w"
        )
        ent_nom = self._buat_entry_gelap(kartu, width=38)
        ent_nom.pack(anchor="w", pady=(5, 14), ipady=6)

        tk.Label(
            kartu, text="Catatan / Sumber (opsional)", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN
        ).pack(anchor="w")
        ent_cat = self._buat_entry_gelap(kartu, width=52)
        ent_cat.pack(anchor="w", pady=(5, 18), ipady=6)

        def simpan_pemasukan():
            nominal = _parse_nominal(ent_nom.get())
            if nominal is None:
                messagebox.showerror("Input Tidak Valid", "Masukkan nominal angka bulat lebih dari 0.")
                return
            if not messagebox.askyesno("Konfirmasi", f"Tambahkan pemasukan sebesar {format_rp(nominal)}?"):
                return
            self.data["saldo"] += nominal
            self.data["pemasukan"] += nominal
            self.data.setdefault("riwayat", []).append(
                {
                    "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tipe": "pemasukan",
                    "kategori": "Pemasukan",
                    "nominal": nominal,
                    "catatan": ent_cat.get().strip(),
                }
            )
            self._simpan()
            messagebox.showinfo("Berhasil", f"Pemasukan {format_rp(nominal)} ditambahkan!")
            self._buka_halaman("pemasukan", self._halaman_pemasukan)

        tk.Button(
            kartu,
            text="Simpan Pemasukan",
            command=simpan_pemasukan,
            bg=ACCENT_TEAL,
            fg=BG_MAIN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=9,
            cursor="hand2",
        ).pack(anchor="w")

    # ------------------------------------------------------------- PENGELUARAN
    def _halaman_pengeluaran(self):
        self._set_header("Catat Pengeluaran", f"Sisa saldo saat ini: {format_rp(self.data['saldo'])}")

        kartu = self._buat_kartu(self.konten, padx=24, pady=22)
        kartu.pack(anchor="nw", fill="x")

        tk.Label(kartu, text="Kategori Pengeluaran", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w"
        )
        cmb_kat = ttk.Combobox(
            kartu, values=KATEGORI, state="readonly", style="Dark.TCombobox", font=("Segoe UI", 10), width=35
        )
        cmb_kat.current(0)
        cmb_kat.pack(anchor="w", pady=(5, 14))

        tk.Label(kartu, text="Nominal Pengeluaran (Rp)", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w"
        )
        ent_nom = self._buat_entry_gelap(kartu, width=38)
        ent_nom.pack(anchor="w", pady=(5, 14), ipady=6)

        tk.Label(kartu, text="Catatan (opsional)", font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w"
        )
        ent_cat = self._buat_entry_gelap(kartu, width=52)
        ent_cat.pack(anchor="w", pady=(5, 18), ipady=6)

        def simpan_pengeluaran():
            if self.data["saldo"] <= 0:
                messagebox.showwarning("Saldo Kosong", "Saldo tidak mencukupi. Isi pemasukan terlebih dahulu.")
                return
            nominal = _parse_nominal(ent_nom.get())
            if nominal is None:
                messagebox.showerror("Input Tidak Valid", "Masukkan nominal angka bulat lebih dari 0.")
                return
            if nominal > self.data["saldo"]:
                messagebox.showerror("Saldo Kurang", f"Sisa saldo hanya {format_rp(self.data['saldo'])}.")
                return
            kategori = cmb_kat.get()
            if not messagebox.askyesno("Konfirmasi", f"Catat pengeluaran {kategori} sebesar {format_rp(nominal)}?"):
                return

            rincian = self.data.setdefault("rincian_pengeluaran", {})
            rincian[kategori] = rincian.get(kategori, 0) + nominal
            self.data["saldo"] -= nominal
            self.data["pengeluaran"] += nominal
            self.data.setdefault("riwayat", []).append(
                {
                    "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "tipe": "pengeluaran",
                    "kategori": kategori,
                    "nominal": nominal,
                    "catatan": ent_cat.get().strip(),
                }
            )
            self._simpan()

            batas = self.data.get("budget", {}).get(kategori, 0)
            pesan = f"Pengeluaran {format_rp(nominal)} untuk {kategori} tercatat."
            if batas > 0 and rincian[kategori] > batas:
                messagebox.showwarning(
                    "Melebihi Anggaran!",
                    f"{pesan}\n\nPERINGATAN: Total '{kategori}' ({format_rp(rincian[kategori])}) "
                    f"melebihi batas anggaran ({format_rp(batas)})!",
                )
            elif batas > 0 and rincian[kategori] >= batas * 0.8:
                messagebox.showinfo(
                    "Mendekati Anggaran",
                    f"{pesan}\n\nInfo: Sudah mencapai {rincian[kategori] / batas * 100:.0f}% dari anggaran.",
                )
            else:
                messagebox.showinfo("Berhasil", pesan)

            self._buka_halaman("pengeluaran", self._halaman_pengeluaran)

        tk.Button(
            kartu,
            text="Simpan Pengeluaran",
            command=simpan_pengeluaran,
            bg=ACCENT_CORAL,
            fg=BG_MAIN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=9,
            cursor="hand2",
        ).pack(anchor="w")

    # ------------------------------------------------------ TABUNGAN & DARURAT
    def _halaman_alokasi(self):
        self._set_header("Tabungan & Uang Darurat", f"Saldo tersedia: {format_rp(self.data['saldo'])}")

        atas = tk.Frame(self.konten, bg=BG_MAIN)
        atas.pack(fill="x", pady=(0, 14))
        atas.columnconfigure(0, weight=1)
        atas.columnconfigure(1, weight=1)

        for idx, (judul, kunci, k_target, warna) in enumerate(
            [
                ("Tabungan", "tabungan", "target_tabungan", ACCENT_PURPLE),
                ("Uang Darurat", "uang_darurat", "target_uang_darurat", ACCENT_AMBER),
            ]
        ):
            nilai = self.data.get(kunci, 0)
            target = self.data.get(k_target, 0)
            kartu = self._buat_kartu(atas, padx=18, pady=16)
            kartu.grid(row=0, column=idx, sticky="nsew", padx=5)
            tk.Label(kartu, text=judul, font=("Segoe UI", 10, "bold"), bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w")
            tk.Label(kartu, text=format_rp(nilai), font=("Segoe UI", 15, "bold"), bg=BG_CARD, fg=warna).pack(
                anchor="w", pady=(4, 8)
            )
            if target > 0:
                persen = min(100.0, (nilai / target) * 100)
                bar = ttk.Progressbar(kartu, maximum=100, value=persen, style="Teal.Horizontal.TProgressbar")
                bar.pack(fill="x", pady=(0, 6))
                tk.Label(
                    kartu,
                    text=f"Target: {format_rp(target)} ({persen:.0f}%)",
                    font=("Segoe UI", 9),
                    bg=BG_CARD,
                    fg=TEXT_MUTED,
                ).pack(anchor="w")
            else:
                tk.Label(kartu, text="Target belum diatur", font=("Segoe UI", 9), bg=BG_CARD, fg=TEXT_MUTED).pack(
                    anchor="w"
                )

        form = self._buat_kartu(self.konten, padx=20, pady=18)
        form.pack(fill="x")

        tk.Label(form, text="Kelola Dana & Target", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w", pady=(0, 12)
        )

        baris = tk.Frame(form, bg=BG_CARD)
        baris.pack(fill="x", pady=(0, 14))

        tk.Label(baris, text="Tujuan/Sumber:", bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        cmb_tujuan = ttk.Combobox(
            baris, values=["Tabungan", "Uang Darurat"], state="readonly", style="Dark.TCombobox", width=18
        )
        cmb_tujuan.current(0)
        cmb_tujuan.pack(side="left", padx=(8, 18))

        tk.Label(baris, text="Nominal (Rp):", bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        ent_nom = self._buat_entry_gelap(baris, width=24)
        ent_nom.pack(side="left", padx=8, ipady=4)

        def proses(aksi):
            nominal = _parse_nominal(ent_nom.get())
            if nominal is None:
                messagebox.showerror("Input Tidak Valid", "Masukkan nominal angka bulat lebih dari 0.")
                return
            label = cmb_tujuan.get()
            kunci = "tabungan" if label == "Tabungan" else "uang_darurat"

            if aksi == "alokasi":
                if nominal > self.data["saldo"]:
                    messagebox.showerror("Saldo Kurang", "Saldo utama tidak mencukupi.")
                    return
                self.data["saldo"] -= nominal
                self.data[kunci] += nominal
                pesan = f"Berhasil mengalokasikan {format_rp(nominal)} ke {label}."
            elif aksi == "tarik":
                if nominal > self.data[kunci]:
                    messagebox.showerror("Dana Kurang", f"Dana {label} tidak mencukupi.")
                    return
                self.data[kunci] -= nominal
                self.data["saldo"] += nominal
                pesan = f"Berhasil menarik {format_rp(nominal)} dari {label} ke Saldo."
            else:
                k_target = "target_tabungan" if label == "Tabungan" else "target_uang_darurat"
                self.data[k_target] = nominal
                pesan = f"Target {label} diatur menjadi {format_rp(nominal)}."

            self._simpan()
            messagebox.showinfo("Berhasil", pesan)
            self._buka_halaman("alokasi", self._halaman_alokasi)

        tombol_bar = tk.Frame(form, bg=BG_CARD)
        tombol_bar.pack(anchor="w")
        for teks, aksi, warna in [
            ("Alokasikan dari Saldo", "alokasi", ACCENT_TEAL),
            ("Tarik ke Saldo", "tarik", ACCENT_AMBER),
            ("Set sebagai Target", "target", ACCENT_PURPLE),
        ]:
            tk.Button(
                tombol_bar,
                text=teks,
                command=lambda a=aksi: proses(a),
                bg=warna,
                fg=BG_MAIN,
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                padx=14,
                pady=8,
                cursor="hand2",
            ).pack(side="left", padx=(0, 8))

    # -------------------------------------------------------- GRAFIK & ANALISA
    def _halaman_grafik(self):
        self._set_header("Grafik & Analisa Keuangan", "Visualisasi proporsi pengeluaran dan ringkasan arus dana")

        toolbar = tk.Frame(self.konten, bg=BG_MAIN)
        toolbar.pack(fill="x", pady=(0, 10))

        self.mode_grafik = tk.StringVar(value="kategori")

        def ganti_mode(mode):
            self.mode_grafik.set(mode)
            self._gambar_grafik_utama()

        for teks, mode, warna in [
            ("Pengeluaran per Kategori", "kategori", ACCENT_TEAL),
            ("Ringkasan Keuangan", "ringkasan", ACCENT_PURPLE),
        ]:
            tk.Button(
                toolbar,
                text=teks,
                command=lambda m=mode: ganti_mode(m),
                bg=warna,
                fg=BG_MAIN,
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                padx=14,
                pady=7,
                cursor="hand2",
            ).pack(side="left", padx=(0, 8))

        def ekspor_png():
            try:
                import matplotlib  # noqa: F401
            except ImportError:
                messagebox.showinfo(
                    "Info matplotlib",
                    "Library 'matplotlib' belum terpasang.\n"
                    "Grafik interaktif di layar ini sudah berjalan tanpa library tambahan.\n"
                    "Jika ingin ekspor PNG, jalankan: pip install matplotlib",
                )
                return
            simpan_grafik_visual(self.data)

        tk.Button(
            toolbar,
            text="Ekspor PNG (matplotlib)",
            command=ekspor_png,
            bg=BORDER_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 9),
            relief="flat",
            padx=12,
            pady=7,
            cursor="hand2",
        ).pack(side="right")

        wadah = self._buat_kartu(self.konten, padx=16, pady=14)
        wadah.pack(fill="both", expand=True)

        self.kanvas_grafik = tk.Canvas(wadah, bg=BG_CARD, highlightthickness=0)
        self.kanvas_grafik.pack(fill="both", expand=True)
        self.kanvas_grafik.bind("<Configure>", lambda _e: self._gambar_grafik_utama())

    def _gambar_grafik_utama(self):
        if not hasattr(self, "kanvas_grafik"):
            return
        if self.mode_grafik.get() == "ringkasan":
            self._gambar_bar_ringkasan(self.kanvas_grafik)
        else:
            self._gambar_grafik_kategori(self.kanvas_grafik)

    def _gambar_bar_ringkasan(self, kanvas):
        kanvas.delete("all")
        w = max(kanvas.winfo_width(), 380)
        h = max(kanvas.winfo_height(), 220)

        items = [
            ("Pemasukan", self.data.get("pemasukan", 0), ACCENT_TEAL),
            ("Pengeluaran", total_pengeluaran(self.data), ACCENT_CORAL),
            ("Saldo", self.data.get("saldo", 0), ACCENT_BLUE),
            ("Tabungan", self.data.get("tabungan", 0), ACCENT_PURPLE),
            ("Darurat", self.data.get("uang_darurat", 0), ACCENT_AMBER),
        ]
        maks = max((v for _, v, _ in items), default=0)
        if maks <= 0:
            kanvas.create_text(
                w / 2, h / 2, text="Belum ada data keuangan untuk ditampilkan.", font=("Segoe UI", 10), fill=TEXT_MUTED
            )
            return

        pad_kiri, pad_kanan, pad_atas, pad_bawah = 28, 24, 30, 38
        area_h = max(h - pad_atas - pad_bawah, 60)
        area_w = max(w - pad_kiri - pad_kanan, 120)
        slot = area_w / len(items)
        bar_w = min(slot * 0.52, 64)

        for garis in range(1, 4):
            yg = h - pad_bawah - (area_h * garis / 3)
            kanvas.create_line(pad_kiri, yg, w - pad_kanan, yg, fill=BORDER_CARD, dash=(3, 3))

        kanvas.create_line(pad_kiri, h - pad_bawah, w - pad_kanan, h - pad_bawah, fill=BORDER_CARD, width=2)

        for idx, (label, nilai, warna) in enumerate(items):
            cx = pad_kiri + slot * (idx + 0.5)
            tinggi = (nilai / maks) * area_h
            x0, x1 = cx - bar_w / 2, cx + bar_w / 2
            y1 = h - pad_bawah
            y0 = y1 - tinggi

            kanvas.create_rectangle(x0, y0, x1, y1, fill=warna, outline="")
            kanvas.create_text(cx, y0 - 10, text=format_rp(nilai), font=("Segoe UI", 8, "bold"), fill=TEXT_MAIN)
            kanvas.create_text(cx, y1 + 15, text=label, font=("Segoe UI", 9), fill=TEXT_MUTED)

    def _gambar_grafik_kategori(self, kanvas):
        kanvas.delete("all")
        w = max(kanvas.winfo_width(), 420)
        h = max(kanvas.winfo_height(), 240)

        rincian = self.data.get("rincian_pengeluaran", {})
        aktif = sorted(((k, v) for k, v in rincian.items() if v > 0), key=lambda x: x[1], reverse=True)
        if not aktif:
            kanvas.create_text(
                w / 2, h / 2, text="Belum ada pengeluaran yang tercatat.", font=("Segoe UI", 10), fill=TEXT_MUTED
            )
            return

        total = sum(v for _, v in aktif)
        diameter = min(w * 0.34, h * 0.68, 200)
        cx = max(diameter / 2 + 20, w * 0.23)
        cy = h / 2
        r = diameter / 2

        sudut_mulai = 0
        for idx, (_kat, nilai) in enumerate(aktif):
            sudut = (nilai / total) * 360
            warna = PALET_KATEGORI[idx % len(PALET_KATEGORI)]
            if len(aktif) == 1:
                kanvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=warna, outline=BG_CARD, width=2)
            else:
                kanvas.create_arc(
                    cx - r,
                    cy - r,
                    cx + r,
                    cy + r,
                    start=sudut_mulai,
                    extent=sudut,
                    fill=warna,
                    outline=BG_CARD,
                    width=2,
                )
            sudut_mulai += sudut

        r_dalam = r * 0.55
        kanvas.create_oval(cx - r_dalam, cy - r_dalam, cx + r_dalam, cy + r_dalam, fill=BG_CARD, outline="")
        kanvas.create_text(cx, cy - 8, text="Total", font=("Segoe UI", 8), fill=TEXT_MUTED)
        kanvas.create_text(cx, cy + 9, text=format_rp(total), font=("Segoe UI", 9, "bold"), fill=TEXT_MAIN)

        x_mulai = cx + r + 26
        lebar_bar_maks = max(w - x_mulai - 115, 60)
        maks_nilai = aktif[0][1]
        tinggi_bar = min(18, max(12, (h - 40) / max(len(aktif), 1) - 12))
        y_mulai = max(24, (h - len(aktif) * (tinggi_bar + 12)) / 2)

        for idx, (kat, nilai) in enumerate(aktif):
            warna = PALET_KATEGORI[idx % len(PALET_KATEGORI)]
            y = y_mulai + idx * (tinggi_bar + 12)
            persen = (nilai / total) * 100
            panjang = (nilai / maks_nilai) * lebar_bar_maks

            kanvas.create_text(
                x_mulai, y - 2, text=f"{kat} ({persen:.1f}%)", anchor="sw", font=("Segoe UI", 8, "bold"), fill=TEXT_MAIN
            )
            kanvas.create_rectangle(x_mulai, y, x_mulai + lebar_bar_maks, y + tinggi_bar, fill=BG_INPUT, outline="")
            kanvas.create_rectangle(x_mulai, y, x_mulai + panjang, y + tinggi_bar, fill=warna, outline="")
            kanvas.create_text(
                x_mulai + lebar_bar_maks + 8,
                y + tinggi_bar / 2,
                text=format_rp(nilai),
                anchor="w",
                font=("Segoe UI", 8),
                fill=TEXT_MUTED,
            )

    # ------------------------------------------------------- RIWAYAT TRANSAKSI
    def _halaman_riwayat(self):
        self._set_header("Riwayat Transaksi", "Daftar lengkap transaksi pemasukan dan pengeluaran")

        baris = tk.Frame(self.konten, bg=BG_MAIN)
        baris.pack(fill="x", pady=(0, 10))

        filter_var = tk.StringVar(value="semua")
        kolom = ("idx", "tanggal", "tipe", "kategori", "nominal", "catatan")
        wadah_tabel = self._buat_kartu(self.konten, padx=8, pady=8)
        tabel = ttk.Treeview(wadah_tabel, columns=kolom, show="headings", selectmode="browse", style="Dark.Treeview")
        for k, judul, lebar in [
            ("idx", "No", 45),
            ("tanggal", "Tanggal", 130),
            ("tipe", "Tipe", 100),
            ("kategori", "Kategori", 190),
            ("nominal", "Nominal", 130),
            ("catatan", "Catatan", 220),
        ]:
            tabel.heading(k, text=judul)
            tabel.column(k, width=lebar, anchor="w")

        def muat_tabel():
            for row in tabel.get_children():
                tabel.delete(row)
            f = filter_var.get()
            for idx, item in enumerate(self.data.get("riwayat", [])):
                if f != "semua" and item.get("tipe") != f:
                    continue
                tabel.insert(
                    "",
                    "end",
                    iid=str(idx),
                    values=(
                        idx + 1,
                        item.get("tanggal", "-"),
                        item.get("tipe", "-"),
                        item.get("kategori", "-"),
                        format_rp(item.get("nominal", 0)),
                        item.get("catatan", ""),
                    ),
                )

        for teks, val in [("Semua", "semua"), ("Pemasukan", "pemasukan"), ("Pengeluaran", "pengeluaran")]:
            ttk.Radiobutton(
                baris, text=teks, value=val, variable=filter_var, command=muat_tabel, style="Dark.TRadiobutton"
            ).pack(side="left", padx=(0, 14))

        def hapus_terpilih():
            sel = tabel.selection()
            if not sel:
                messagebox.showinfo("Info", "Pilih satu transaksi pada tabel terlebih dahulu.")
                return
            idx = int(sel[0])
            riwayat = self.data.get("riwayat", [])
            item = riwayat[idx]
            nominal = item.get("nominal", 0)
            tipe = item.get("tipe")
            kat = item.get("kategori", "Lain-lain")

            if not messagebox.askyesno("Konfirmasi", f"Hapus transaksi {tipe} ({kat}) sebesar {format_rp(nominal)}?"):
                return
            if tipe == "pemasukan":
                if self.data["saldo"] < nominal:
                    messagebox.showerror("Gagal", "Saldo saat ini lebih kecil dari nominal pemasukan tersebut.")
                    return
                self.data["saldo"] -= nominal
                self.data["pemasukan"] = max(0, self.data["pemasukan"] - nominal)
            elif tipe == "pengeluaran":
                self.data["saldo"] += nominal
                self.data["pengeluaran"] = max(0, self.data["pengeluaran"] - nominal)
                rincian = self.data.setdefault("rincian_pengeluaran", {})
                rincian[kat] = max(0, rincian.get(kat, 0) - nominal)

            riwayat.pop(idx)
            self._simpan()
            muat_tabel()

        tk.Button(
            baris,
            text="Hapus Transaksi Terpilih",
            command=hapus_terpilih,
            bg=ACCENT_CORAL,
            fg=BG_MAIN,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(side="right")

        wadah_tabel.pack(fill="both", expand=True)
        tabel.pack(fill="both", expand=True)
        muat_tabel()

    # ------------------------------------------------------- ANGGARAN (BUDGET)
    def _halaman_budget(self):
        self._set_header("Anggaran (Budget) per Kategori", "Atur batas pengeluaran agar keuangan tetap terkontrol")

        wadah_tabel = self._buat_kartu(self.konten, padx=8, pady=8)
        wadah_tabel.pack(fill="x", pady=(0, 14))

        kolom = ("kategori", "terpakai", "batas", "status")
        tabel = ttk.Treeview(wadah_tabel, columns=kolom, show="headings", height=9, style="Dark.Treeview")
        for k, judul, lebar in [
            ("kategori", "Kategori", 230),
            ("terpakai", "Terpakai", 160),
            ("batas", "Batas Anggaran", 160),
            ("status", "Status", 180),
        ]:
            tabel.heading(k, text=judul)
            tabel.column(k, width=lebar, anchor="w")
        tabel.pack(fill="x")

        def muat_budget():
            for r in tabel.get_children():
                tabel.delete(r)
            budget = self.data.setdefault("budget", {k: 0 for k in KATEGORI})
            rincian = self.data.get("rincian_pengeluaran", {})
            for kat in KATEGORI:
                terpakai = rincian.get(kat, 0)
                batas = budget.get(kat, 0)
                if batas <= 0:
                    status = "Belum diatur"
                elif terpakai > batas:
                    status = f"Melebihi ({terpakai / batas * 100:.0f}%)"
                else:
                    status = f"Aman ({terpakai / batas * 100:.0f}%)"
                tabel.insert(
                    "",
                    "end",
                    values=(kat, format_rp(terpakai), format_rp(batas) if batas > 0 else "-", status),
                )

        form = self._buat_kartu(self.konten, padx=18, pady=16)
        form.pack(fill="x")

        tk.Label(form, text="Kategori:", bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        cmb_kat = ttk.Combobox(form, values=KATEGORI, state="readonly", style="Dark.TCombobox", width=26)
        cmb_kat.current(0)
        cmb_kat.pack(side="left", padx=(8, 16))

        tk.Label(form, text="Batas (Rp):", bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        ent_nom = self._buat_entry_gelap(form, width=22)
        ent_nom.pack(side="left", padx=8, ipady=4)

        def simpan_batas():
            nominal = _parse_nominal(ent_nom.get())
            if nominal is None:
                messagebox.showerror("Input Tidak Valid", "Masukkan nominal angka bulat lebih dari 0.")
                return
            kat = cmb_kat.get()
            self.data.setdefault("budget", {})[kat] = nominal
            self._simpan()
            muat_budget()
            ent_nom.delete(0, "end")
            messagebox.showinfo("Berhasil", f"Batas anggaran '{kat}' diatur menjadi {format_rp(nominal)}.")

        tk.Button(
            form,
            text="Simpan Anggaran",
            command=simpan_batas,
            bg=ACCENT_TEAL,
            fg=BG_MAIN,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
        ).pack(side="left", padx=8)

        muat_budget()

    # --------------------------------------------------------- PENGATURAN AKUN
    def _halaman_akun(self):
        self._set_header("Pengaturan Akun", f"Login sebagai: {self.username}")

        kartu = self._buat_kartu(self.konten, padx=24, pady=22)
        kartu.pack(anchor="nw", fill="x")

        tk.Label(kartu, text="Ganti Password", font=("Segoe UI", 11, "bold"), bg=BG_CARD, fg=TEXT_MAIN).pack(
            anchor="w", pady=(0, 14)
        )

        tk.Label(kartu, text="Password Lama", font=("Segoe UI", 9), bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w")
        ent_lama = self._buat_entry_gelap(kartu, width=36, show="*")
        ent_lama.pack(anchor="w", pady=(5, 12), ipady=5)

        tk.Label(kartu, text="Password Baru", font=("Segoe UI", 9), bg=BG_CARD, fg=TEXT_MUTED).pack(anchor="w")
        ent_baru = self._buat_entry_gelap(kartu, width=36, show="*")
        ent_baru.pack(anchor="w", pady=(5, 18), ipady=5)

        def ubah():
            lama = ent_lama.get().strip()
            baru = ent_baru.get().strip()
            if not lama or not baru:
                messagebox.showwarning("Peringatan", "Password lama dan baru tidak boleh kosong.")
                return
            akun = muat_akun()
            if self.username not in akun or not _cocok(akun[self.username], lama):
                messagebox.showerror("Gagal", "Password lama salah.")
                return
            akun[self.username] = _buat_hash(baru)
            try:
                simpan_akun(akun)
            except OSError:
                messagebox.showerror("Error", "Gagal menyimpan ke users.json.")
                return
            ent_lama.delete(0, "end")
            ent_baru.delete(0, "end")
            messagebox.showinfo("Berhasil", "Password berhasil diperbarui.")

        tk.Button(
            kartu,
            text="Perbarui Password",
            command=ubah,
            bg=ACCENT_TEAL,
            fg=BG_MAIN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
        ).pack(anchor="w")


if __name__ == "__main__":
    app = KelolaUangApp()
    app.mainloop()
