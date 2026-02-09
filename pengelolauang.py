"""
Program Pengatur Keuangan Pribadi
Aplikasi manajemen keuangan sederhana dengan fitur lengkap
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path


class PengelolKeuangan:
    def __init__(self, file_data="data_keuangan.json"):
        self.file_data = file_data
        self.transaksi = []
        self.kategori_pengeluaran = [
            "Makanan",
            "Transportasi",
            "Hiburan",
            "Pendidikan",
            "Kesehatan",
            "Utilitas",
            "Belanja",
            "Lainnya"
        ]
        self.kategori_pemasukan = [
            "Gaji",
            "Bonus",
            "Penjualan",
            "Investasi",
            "Hadiah",
            "Lainnya"
        ]
        self.muat_data()

    def muat_data(self):
        """Muat data transaksi dari file JSON"""
        if os.path.exists(self.file_data):
            try:
                with open(self.file_data, 'r', encoding='utf-8') as f:
                    self.transaksi = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.transaksi = []
        else:
            self.transaksi = []

    def simpan_data(self):
        """Simpan data transaksi ke file JSON"""
        try:
            with open(self.file_data, 'w', encoding='utf-8') as f:
                json.dump(self.transaksi, f, ensure_ascii=False, indent=2)
            return True
        except IOError:
            return False

    def tambah_transaksi(self, jenis, jumlah, kategori, deskripsi="", tanggal=None):
        """Tambah transaksi baru"""
        if tanggal is None:
            tanggal = datetime.now().strftime("%Y-%m-%d")
        
        transaksi_baru = {
            "id": len(self.transaksi) + 1,
            "jenis": jenis,  # "Pemasukan" atau "Pengeluaran"
            "jumlah": jumlah,
            "kategori": kategori,
            "deskripsi": deskripsi,
            "tanggal": tanggal
        }
        self.transaksi.append(transaksi_baru)
        self.simpan_data()
        return transaksi_baru

    def hapus_transaksi(self, id_transaksi):
        """Hapus transaksi berdasarkan ID"""
        self.transaksi = [t for t in self.transaksi if t["id"] != id_transaksi]
        # Renumber ID
        for i, t in enumerate(self.transaksi, 1):
            t["id"] = i
        self.simpan_data()
        return True

    def lihat_semua_transaksi(self):
        """Tampilkan semua transaksi"""
        if not self.transaksi:
            return "Tidak ada transaksi."
        
        output = "\n" + "=" * 100 + "\n"
        output += f"{'ID':<5} {'Tanggal':<12} {'Jenis':<12} {'Kategori':<15} {'Jumlah':<15} {'Deskripsi':<30}\n"
        output += "-" * 100 + "\n"
        
        for t in self.transaksi:
            jenis = t["jenis"]
            if jenis == "Pemasukan":
                jumlah_str = f"+ Rp {t['jumlah']:,.0f}"
            else:
                jumlah_str = f"- Rp {t['jumlah']:,.0f}"
            
            output += f"{t['id']:<5} {t['tanggal']:<12} {jenis:<12} {t['kategori']:<15} {jumlah_str:<15} {t['deskripsi'][:29]:<30}\n"
        
        output += "=" * 100 + "\n"
        return output

    def hitung_total(self, jenis=None):
        """Hitung total pemasukan/pengeluaran"""
        if jenis:
            return sum(t["jumlah"] for t in self.transaksi if t["jenis"] == jenis)
        return sum(t["jumlah"] for t in self.transaksi if t["jenis"] == "Pemasukan") - \
               sum(t["jumlah"] for t in self.transaksi if t["jenis"] == "Pengeluaran")

    def lihat_ringkasan(self):
        """Tampilkan ringkasan keuangan"""
        total_pemasukan = self.hitung_total("Pemasukan")
        total_pengeluaran = self.hitung_total("Pengeluaran")
        saldo = total_pemasukan - total_pengeluaran
        
        output = "\n" + "=" * 60 + "\n"
        output += "RINGKASAN KEUANGAN\n"
        output += "=" * 60 + "\n"
        output += f"Total Pemasukan    : Rp {total_pemasukan:>15,.0f}\n"
        output += f"Total Pengeluaran  : Rp {total_pengeluaran:>15,.0f}\n"
        output += "-" * 60 + "\n"
        
        if saldo >= 0:
            output += f"Saldo              : Rp {saldo:>15,.0f} ✓\n"
        else:
            output += f"Saldo              : Rp {saldo:>15,.0f} ✗\n"
        
        output += "=" * 60 + "\n"
        return output

    def lihat_pengeluaran_per_kategori(self):
        """Tampilkan pengeluaran berdasarkan kategori"""
        pengeluaran = [t for t in self.transaksi if t["jenis"] == "Pengeluaran"]
        
        if not pengeluaran:
            return "Tidak ada pengeluaran."
        
        kategori_dict = {}
        for t in pengeluaran:
            kat = t["kategori"]
            kategori_dict[kat] = kategori_dict.get(kat, 0) + t["jumlah"]
        
        output = "\n" + "=" * 50 + "\n"
        output += "PENGELUARAN PER KATEGORI\n"
        output += "=" * 50 + "\n"
        
        total = sum(kategori_dict.values())
        for kat, jumlah in sorted(kategori_dict.items(), key=lambda x: x[1], reverse=True):
            persentase = (jumlah / total * 100) if total > 0 else 0
            bar_length = int(persentase / 2)
            bar = "█" * bar_length
            output += f"{kat:<15} : Rp {jumlah:>12,.0f} ({persentase:>5.1f}%) {bar}\n"
        
        output += "-" * 50 + "\n"
        output += f"{'Total':<15} : Rp {total:>12,.0f}\n"
        output += "=" * 50 + "\n"
        
        return output

    def filter_periode(self, mulai, akhir):
        """Filter transaksi berdasarkan periode"""
        hasil = []
        tanggal_mulai = datetime.strptime(mulai, "%Y-%m-%d")
        tanggal_akhir = datetime.strptime(akhir, "%Y-%m-%d")
        
        for t in self.transaksi:
            tanggal = datetime.strptime(t["tanggal"], "%Y-%m-%d")
            if tanggal_mulai <= tanggal <= tanggal_akhir:
                hasil.append(t)
        
        return hasil

    def laporan_bulanan(self, bulan, tahun):
        """Buat laporan bulanan"""
        tanggal_mulai = f"{tahun}-{bulan:02d}-01"
        
        # Tentukan tanggal akhir bulan
        if bulan == 12:
            tanggal_akhir = f"{tahun + 1}-01-01"
        else:
            tanggal_akhir = f"{tahun}-{bulan + 1:02d}-01"
        
        tanggal_akhir_obj = datetime.strptime(tanggal_akhir, "%Y-%m-%d") - timedelta(days=1)
        tanggal_akhir = tanggal_akhir_obj.strftime("%Y-%m-%d")
        
        transaksi_periode = self.filter_periode(tanggal_mulai, tanggal_akhir)
        
        if not transaksi_periode:
            return f"Tidak ada transaksi untuk Bulan {bulan}/{tahun}"
        
        total_pemasukan = sum(t["jumlah"] for t in transaksi_periode if t["jenis"] == "Pemasukan")
        total_pengeluaran = sum(t["jumlah"] for t in transaksi_periode if t["jenis"] == "Pengeluaran")
        saldo = total_pemasukan - total_pengeluaran
        
        output = "\n" + "=" * 70 + "\n"
        output += f"LAPORAN BULANAN - {datetime.strptime(tanggal_mulai, '%Y-%m-%d').strftime('%B %Y')}\n"
        output += "=" * 70 + "\n"
        output += f"Total Pemasukan    : Rp {total_pemasukan:>15,.0f}\n"
        output += f"Total Pengeluaran  : Rp {total_pengeluaran:>15,.0f}\n"
        output += "-" * 70 + "\n"
        output += f"Saldo              : Rp {saldo:>15,.0f}\n"
        output += "=" * 70 + "\n"
        
        return output


def bersihkan_layar():
    """Bersihkan layar terminal"""
    os.system('clear' if os.name == 'posix' else 'cls')


def tampilkan_header():
    """Tampilkan header aplikasi"""
    print("\n" + "=" * 70)
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  💰 PROGRAM PENGATUR KEUANGAN PRIBADI 💰".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "═" * 68 + "╝")
    print("=" * 70 + "\n")


def tampilkan_menu():
    """Tampilkan menu utama"""
    print("\n┌─ MENU UTAMA ─────────────────────────────────────────────┐")
    print("│                                                           │")
    print("│  1. Tambah Pemasukan                                      │")
    print("│  2. Tambah Pengeluaran                                    │")
    print("│  3. Lihat Semua Transaksi                                 │")
    print("│  4. Lihat Ringkasan Keuangan                              │")
    print("│  5. Lihat Pengeluaran per Kategori                        │")
    print("│  6. Filter Transaksi Berdasarkan Periode                  │")
    print("│  7. Laporan Bulanan                                       │")
    print("│  8. Hapus Transaksi                                       │")
    print("│  9. Keluar                                                │")
    print("│                                                           │")
    print("└───────────────────────────────────────────────────────────┘")


def input_tanggal():
    """Input tanggal dari user"""
    while True:
        tanggal = input("Masukkan tanggal (YYYY-MM-DD) [Enter untuk hari ini]: ").strip()
        if not tanggal:
            return datetime.now().strftime("%Y-%m-%d")
        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
            return tanggal
        except ValueError:
            print("❌ Format tanggal tidak valid! Gunakan YYYY-MM-DD")


def main():
    """Fungsi utama"""
    pengelol = PengelolKeuangan()
    
    while True:
        bersihkan_layar()
        tampilkan_header()
        tampilkan_menu()
        
        pilihan = input("Pilih menu (1-9): ").strip()
        
        if pilihan == "1":
            # Tambah Pemasukan
            bersihkan_layar()
            print("\n📥 TAMBAH PEMASUKAN")
            print("-" * 50)
            
            try:
                jumlah = float(input("Masukkan jumlah (Rp): "))
                if jumlah <= 0:
                    print("❌ Jumlah harus lebih dari 0!")
                    input("\nTekan Enter untuk melanjutkan...")
                    continue
                
                print("\nKategori Pemasukan:")
                for i, kat in enumerate(pengelol.kategori_pemasukan, 1):
                    print(f"  {i}. {kat}")
                
                cat_idx = int(input("Pilih kategori (1-{}): ".format(len(pengelol.kategori_pemasukan)))) - 1
                if 0 <= cat_idx < len(pengelol.kategori_pemasukan):
                    kategori = pengelol.kategori_pemasukan[cat_idx]
                else:
                    kategori = "Lainnya"
                
                deskripsi = input("Deskripsi (opsional): ").strip()
                tanggal = input_tanggal()
                
                transaksi = pengelol.tambah_transaksi("Pemasukan", jumlah, kategori, deskripsi, tanggal)
                print(f"\n✅ Pemasukan berhasil ditambahkan!")
                print(f"   Jumlah: Rp {transaksi['jumlah']:,.0f}")
                print(f"   Kategori: {transaksi['kategori']}")
                print(f"   Tanggal: {transaksi['tanggal']}")
                
            except ValueError:
                print("❌ Input tidak valid!")
            
            input("\nTekan Enter untuk melanjutkan...")
        
        elif pilihan == "2":
            # Tambah Pengeluaran
            bersihkan_layar()
            print("\n📤 TAMBAH PENGELUARAN")
            print("-" * 50)
            
            try:
                jumlah = float(input("Masukkan jumlah (Rp): "))
                if jumlah <= 0:
                    print("❌ Jumlah harus lebih dari 0!")
                    input("\nTekan Enter untuk melanjutkan...")
                    continue
                
                print("\nKategori Pengeluaran:")
                for i, kat in enumerate(pengelol.kategori_pengeluaran, 1):
                    print(f"  {i}. {kat}")
                
                cat_idx = int(input("Pilih kategori (1-{}): ".format(len(pengelol.kategori_pengeluaran)))) - 1
                if 0 <= cat_idx < len(pengelol.kategori_pengeluaran):
                    kategori = pengelol.kategori_pengeluaran[cat_idx]
                else:
                    kategori = "Lainnya"
                
                deskripsi = input("Deskripsi (opsional): ").strip()
                tanggal = input_tanggal()
                
                transaksi = pengelol.tambah_transaksi("Pengeluaran", jumlah, kategori, deskripsi, tanggal)
                print(f"\n✅ Pengeluaran berhasil ditambahkan!")
                print(f"   Jumlah: Rp {transaksi['jumlah']:,.0f}")
                print(f"   Kategori: {transaksi['kategori']}")
                print(f"   Tanggal: {transaksi['tanggal']}")
                
            except ValueError:
                print("❌ Input tidak valid!")
            
            input("\nTekan Enter untuk melanjutkan...")
        
        elif pilihan == "3":
            # Lihat Semua Transaksi
            bersihkan_layar()
            print("\n📋 DAFTAR SEMUA TRANSAKSI")
            print(pengelol.lihat_semua_transaksi())
            input("Tekan Enter untuk melanjutkan...")
        
        elif pilihan == "4":
            # Lihat Ringkasan
            bersihkan_layar()
            print(pengelol.lihat_ringkasan())
            input("Tekan Enter untuk melanjutkan...")
        
        elif pilihan == "5":
            # Lihat Pengeluaran per Kategori
            bersihkan_layar()
            print(pengelol.lihat_pengeluaran_per_kategori())
            input("Tekan Enter untuk melanjutkan...")
        
        elif pilihan == "6":
            # Filter Periode
            bersihkan_layar()
            print("\n🗓️  FILTER TRANSAKSI BERDASARKAN PERIODE")
            print("-" * 50)
            
            try:
                tanggal_mulai = input("Tanggal mulai (YYYY-MM-DD): ").strip()
                tanggal_akhir = input("Tanggal akhir (YYYY-MM-DD): ").strip()
                
                datetime.strptime(tanggal_mulai, "%Y-%m-%d")
                datetime.strptime(tanggal_akhir, "%Y-%m-%d")
                
                hasil = pengelol.filter_periode(tanggal_mulai, tanggal_akhir)
                
                if not hasil:
                    print("Tidak ada transaksi dalam periode tersebut.")
                else:
                    print(f"\n📊 Transaksi dari {tanggal_mulai} hingga {tanggal_akhir}:")
                    output = "\n" + "=" * 100 + "\n"
                    output += f"{'ID':<5} {'Tanggal':<12} {'Jenis':<12} {'Kategori':<15} {'Jumlah':<15} {'Deskripsi':<30}\n"
                    output += "-" * 100 + "\n"
                    
                    total_pemasukan = 0
                    total_pengeluaran = 0
                    
                    for t in hasil:
                        if t["jenis"] == "Pemasukan":
                            jumlah_str = f"+ Rp {t['jumlah']:,.0f}"
                            total_pemasukan += t['jumlah']
                        else:
                            jumlah_str = f"- Rp {t['jumlah']:,.0f}"
                            total_pengeluaran += t['jumlah']
                        
                        output += f"{t['id']:<5} {t['tanggal']:<12} {t['jenis']:<12} {t['kategori']:<15} {jumlah_str:<15} {t['deskripsi'][:29]:<30}\n"
                    
                    output += "=" * 100 + "\n"
                    print(output)
                    
                    print(f"\nTotal Pemasukan    : Rp {total_pemasukan:,.0f}")
                    print(f"Total Pengeluaran  : Rp {total_pengeluaran:,.0f}")
                    print(f"Saldo              : Rp {total_pemasukan - total_pengeluaran:,.0f}")
                
            except ValueError:
                print("❌ Format tanggal tidak valid!")
            
            input("\nTekan Enter untuk melanjutkan...")
        
        elif pilihan == "7":
            # Laporan Bulanan
            bersihkan_layar()
            print("\n📈 LAPORAN BULANAN")
            print("-" * 50)
            
            try:
                bulan = int(input("Masukkan bulan (1-12): "))
                tahun = int(input("Masukkan tahun (YYYY): "))
                
                if 1 <= bulan <= 12:
                    print(pengelol.laporan_bulanan(bulan, tahun))
                else:
                    print("❌ Bulan harus antara 1-12!")
                
            except ValueError:
                print("❌ Input tidak valid!")
            
            input("Tekan Enter untuk melanjutkan...")
        
        elif pilihan == "8":
            # Hapus Transaksi
            bersihkan_layar()
            print("\n🗑️  HAPUS TRANSAKSI")
            print("-" * 50)
            print(pengelol.lihat_semua_transaksi())
            
            try:
                id_hapus = int(input("Masukkan ID transaksi yang akan dihapus: "))
                
                # Cek apakah ID ada
                if any(t["id"] == id_hapus for t in pengelol.transaksi):
                    konfirmasi = input("Yakin ingin menghapus? (y/n): ").strip().lower()
                    if konfirmasi == 'y':
                        pengelol.hapus_transaksi(id_hapus)
                        print("✅ Transaksi berhasil dihapus!")
                    else:
                        print("❌ Penghapusan dibatalkan.")
                else:
                    print("❌ ID transaksi tidak ditemukan!")
                
            except ValueError:
                print("❌ Input tidak valid!")
            
            input("\nTekan Enter untuk melanjutkan...")
        
        elif pilihan == "9":
            # Keluar
            bersihkan_layar()
            print("\n" + "=" * 70)
            print("Terima kasih telah menggunakan Program Pengatur Keuangan!")
            print("Sampai jumpa lagi! 👋")
            print("=" * 70 + "\n")
            break
        
        else:
            print("❌ Pilihan tidak valid! Silakan coba lagi.")
            input("\nTekan Enter untuk melanjutkan...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Program dihentikan oleh pengguna.")
    except Exception as e:
        print(f"\n❌ Terjadi kesalahan: {e}")
