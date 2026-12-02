# Penjelasan Design Pattern

Dokumen ini menjelaskan tiga design pattern yang digunakan pada aplikasi **Sistem Booking Lapangan Badminton**. Semua contoh merujuk ke file dalam folder proyek.

## Ringkasan

| Pattern | Tujuan dalam aplikasi | Berkas utama |
|---|---|---|
| Strategy | Memilih cara pembayaran yang bisa ditukar | `payment.py`, `booking.py`, `menu.py` |
| Observer | Mengirim notifikasi saat status booking berubah | `notification.py`, `booking.py` |
| Singleton | Memakai satu pengelola koneksi database | `database.py` |

---

## 1. Strategy Pattern — Pembayaran

### Masalah yang diselesaikan

Aplikasi menyediakan pembayaran tunai, transfer, dan QRIS. Jika seluruh logika pembayaran ditulis sebagai kondisi `if/elif` besar di layanan booking, penambahan atau perubahan cara bayar akan membuat layanan itu semakin rumit.

### Ide pattern

Strategy memisahkan setiap algoritma atau cara pembayaran ke kelas tersendiri. Kelas-kelas tersebut memiliki antarmuka yang sama, yaitu `pay(amount)`. Kode pemanggil cukup menggunakan strategi yang dipilih dan tidak perlu tahu rincian implementasinya.

### Kelas yang terlibat

- `PaymentStrategy`: kontrak abstrak yang menetapkan operasi `pay`.
- `CashPayment`: strategi simulasi pembayaran tunai.
- `TransferPayment`: strategi simulasi pembayaran transfer.
- `QRISPayment`: strategi simulasi pembayaran QRIS.
- `PaymentProcessor`: konteks yang menjalankan strategi melalui `process`.

### Alur pada aplikasi

1. Pelanggan memilih metode pada menu pembayaran di `menu.py`.
2. Menu membentuk strategi yang dipilih dan membungkusnya dengan `PaymentProcessor`.
3. `BookingService.payment` memeriksa bahwa booking tersebut milik pelanggan dan masih menunggu pembayaran.
4. `PaymentProcessor` memanggil strategi yang dipilih.
5. Aplikasi menyimpan metode pembayaran dan status pembayaran `Menunggu Verifikasi`.
6. Admin memverifikasi pembayaran; status booking lalu berubah menjadi `Dikonfirmasi`.

### Contoh kode ringkas

```python
processor = PaymentProcessor(QRISPayment())
pesan = processor.process(75000)
```

Strategi QRIS dapat diganti dengan `CashPayment()` atau `TransferPayment()` tanpa mengubah cara `BookingService` memproses pembayaran.

### Manfaat

- Setiap cara bayar terpisah dan mudah dibaca.
- Menambahkan metode pembayaran baru tidak mengharuskan perubahan pada algoritma strategi yang sudah ada.
- Ketiga strategi bisa diuji secara terpisah.

> Catatan: pembayaran dalam aplikasi ini hanya simulasi, belum menghubungi bank atau penyedia QRIS.

---

## 2. Observer Pattern — Notifikasi Booking

### Masalah yang diselesaikan

Ketika booking berubah status, aplikasi perlu memberi tahu pelanggan dan admin. Jika layanan booking bergantung langsung pada semua jenis notifikasi, perubahan notifikasi dapat membuat layanan inti ikut berubah.

### Ide pattern

Observer membuat objek pengamat mendaftar pada sebuah subjek. Saat subjek mengalami peristiwa tertentu, subjek memberi tahu semua pengamat yang terdaftar. Subjek tidak perlu mengetahui detail pekerjaan setiap observer.

### Kelas yang terlibat

- `BookingSubject`: menyimpan daftar observer melalui `attach` dan mengirim pembaruan melalui `notify`.
- `BookingObserver`: kontrak abstrak observer dengan metode `update`.
- `CustomerNotification`: menampilkan notifikasi untuk pelanggan di terminal.
- `AdminNotification`: menampilkan notifikasi untuk admin di terminal.

### Alur pada aplikasi

1. `BookingService` membuat `BookingSubject` dan mendaftarkan notifikasi pelanggan serta admin.
2. Setelah admin memverifikasi pembayaran, `BookingService.verify` mengubah status menjadi `Dikonfirmasi`.
3. Layanan memanggil `subject.notify(booking_id, status)`.
4. Subject meneruskan pembaruan ke setiap observer. Kedua notifikasi tampil di terminal.
5. Perubahan status lain melalui `change_status`, misalnya `Selesai` atau `Dibatalkan`, juga memicu pemberitahuan.

### Contoh kode ringkas

```python
subject = BookingSubject()
subject.attach(CustomerNotification())
subject.attach(AdminNotification())
subject.notify(12, "Dikonfirmasi")
```

### Manfaat

- Layanan booking tidak perlu memanggil masing-masing jenis notifikasi secara langsung.
- Observer baru, misalnya pencatat log, dapat ditambahkan dengan mengimplementasikan `BookingObserver` dan mendaftarkannya.
- Perubahan status dan penyampaian notifikasi memiliki tanggung jawab yang jelas.

> Notifikasi saat ini ditampilkan langsung di terminal. Sistem belum mengirim SMS, email, atau push notification.

---

## 3. Singleton Pattern — Database

### Masalah yang diselesaikan

Semua fitur perlu memakai database SQLite yang sama. Jika setiap bagian aplikasi membuat pengelola database sendiri, koneksi dan konfigurasi dapat tersebar serta tidak konsisten.

### Ide pattern

Singleton membatasi pembuatan sebuah kelas agar pemanggilan berikutnya memperoleh instance yang sama. `DatabaseManager` membuat koneksi ketika pertama kali dipanggil, lalu menyimpan instance tersebut pada atribut kelas `_instance`.

### Implementasi

Dalam `database.py`, metode `__new__` memeriksa apakah `_instance` sudah tersedia:

```python
if cls._instance is None:
    # buat objek dan koneksi SQLite satu kali
return cls._instance
```

Konstruktor layanan seperti `AuthService`, `BookingService`, dan `CourtService` menggunakan `DatabaseManager()` bila koneksi tidak diberikan secara eksplisit. Dengan begitu, layanan-layanan memakai manager dan koneksi yang sama pada aplikasi berjalan.

### Data persisten

SQLite menyimpan data ke file `database/booking.db`. Data tetap ada setelah program ditutup dan dibuka kembali. Singleton mengatur satu instance pengelola dalam satu proses; SQLite dan file database yang membuat datanya persisten.

### Manfaat

- Ada satu titik pengelolaan koneksi SQLite untuk fitur aplikasi.
- Inisialisasi tabel dan akun demo dilakukan melalui manager yang sama.
- Memudahkan pengujian identitas instance dan berbagi koneksi antar layanan.

### Batasan implementasi

Implementasi Singleton ini dirancang untuk aplikasi CLI sederhana yang berjalan sebagai satu proses. Ia tidak dimaksudkan sebagai pengelola koneksi untuk aplikasi multi-proses atau server bersamaan.

---

## Cara menunjukkan pattern saat presentasi

1. **Strategy:** buka `payment.py`, tunjukkan tiga kelas metode bayar yang mengikuti `PaymentStrategy`. Jelaskan bahwa menu memilih strategi lalu `PaymentProcessor` menjalankannya.
2. **Observer:** buka `notification.py`, tunjukkan `attach` dan `notify`. Verifikasi pembayaran sebagai admin dan amati dua pesan notifikasi di terminal.
3. **Singleton:** buka `database.py`, tunjukkan `_instance` pada `__new__`. Jalankan pengujian `test_singleton_and_persistence` untuk menunjukkan pemanggilan berulang memberi objek yang sama.
4. Jalankan seluruh pengujian dari folder proyek:

```bash
python -m unittest discover -s tests -v
```
