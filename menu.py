import os
from auth import AuthService
from booking import BookingService,CourtService
from payment import PaymentProcessor,CashPayment,TransferPayment,QRISPayment

def pause(): input('\nTekan Enter untuk kembali...')
def ask_int(msg):
 while True:
  try: return int(input(msg))
  except ValueError: print('Masukkan angka yang valid.')
def show_rows(rows,admin=False):
 print('ID | Pelanggan | Lapangan | Tanggal | Jam | Total | Status | Pembayaran')
 for r in rows: print(f"{r['id']} | {r['username']} | {r['court_name']} | {r['date']} | {r['start']}-{r['end']} | Rp{r['total']:,} | {r['status']} | {r['payment_status']}")
def run():
 auth=AuthService(); bs=BookingService(); cs=CourtService()
 while True:
  print('\n========================================\n SISTEM BOOKING LAPANGAN BADMINTON\n========================================\n1. Login\n2. Registrasi\n0. Keluar')
  x=input('Pilih menu: ')
  if x=='0': break
  if x=='2':
   try: auth.register(input('Username: '),input('Password: ')); print('Registrasi berhasil.')
   except ValueError as e: print(e)
   pause(); continue
  if x!='1': print('Pilihan tidak valid.'); continue
  u=auth.login(input('Username: '),input('Password: '))
  if not u: print('Login gagal.'); continue
  while True:
   admin=u.role=='admin'; print('\n' + ('MENU ADMIN' if admin else 'MENU PELANGGAN'))
   options=['Lihat Lapangan','Tambah Lapangan','Ubah Lapangan','Hapus Lapangan','Lihat Semua Booking','Verifikasi Pembayaran','Ubah Status Booking','Lihat Laporan'] if admin else ['Lihat Lapangan','Lihat Jadwal','Booking Lapangan','Lakukan Pembayaran','Riwayat Booking','Batalkan Booking']
   for i,item in enumerate(options,1): print(f'{i}. {item}')
   print('0. Logout'); choice=input('Pilih menu: ')
   if choice=='0': break
   try:
    if admin:
     if choice=='1':
      for c in bs.courts(): print(f"{c['id']} | {c['name']} | Rp{c['price']:,}/jam")
     elif choice=='2': cs.add(input('Nama: '),ask_int('Harga/jam: ')); print('Lapangan ditambahkan.')
     elif choice=='3': cs.update(ask_int('ID: '),input('Nama baru: '),ask_int('Harga baru: ')); print('Lapangan diperbarui.')
     elif choice=='4':
      i=ask_int('ID: ')
      if input('Yakin hapus? (y/n): ').lower()=='y': cs.delete(i); print('Lapangan dihapus.')
     elif choice=='5': show_rows(bs.list())
     elif choice=='6': bs.verify(ask_int('ID booking: ')); print('Pembayaran terverifikasi.')
     elif choice=='7': bs.change_status(ask_int('ID booking: '),input('Status Selesai/Dibatalkan: ')); print('Status diperbarui.')
     elif choice=='8':
      rows=bs.list(); show_rows(rows); print('Jumlah booking:',len(rows),'| Pendapatan terverifikasi: Rp'+format(sum(r['total'] for r in rows if r['payment_status']=='Terverifikasi'),','))
     else: print('Pilihan tidak valid.')
    else:
     if choice=='1':
      for c in bs.courts(): print(f"{c['id']} | {c['name']} | Rp{c['price']:,}/jam")
     elif choice=='2':
      day=input('Tanggal YYYY-MM-DD: ')
      for c in bs.courts():
       occupied=bs.db.connection.execute("SELECT start,end FROM bookings WHERE court_id=? AND date=? AND status!='Dibatalkan' ORDER BY start",(c['id'],day)).fetchall()
       print(c['name'],'| terisi:',', '.join(f"{a['start']}-{a['end']}" for a in occupied) or 'belum ada')
     elif choice=='3':
      bid=bs.create(u.id,ask_int('ID lapangan: '),input('Tanggal YYYY-MM-DD: '),input('Mulai HH:MM: '),input('Selesai HH:MM: ')); print('Booking berhasil. ID:',bid)
     elif choice=='4':
      bid=ask_int('ID booking: '); print('1 Tunai | 2 Transfer | 3 QRIS'); m=input('Pilih: '); methods={'1':('Tunai',CashPayment()),'2':('Transfer',TransferPayment()),'3':('QRIS',QRISPayment())}
      if m not in methods: raise ValueError('Metode pembayaran tidak valid.')
      method,strategy=methods[m]; print(bs.payment(bid,u.id,method,PaymentProcessor(strategy)))
     elif choice=='5': show_rows(bs.list(u.id))
     elif choice=='6':
      bid=ask_int('ID booking: ')
      if input('Yakin batalkan? (y/n): ').lower()=='y': bs.cancel(bid,u.id); print('Booking dibatalkan.')
     else: print('Pilihan tidak valid.')
   except (ValueError,TypeError) as e: print('Gagal:',e)
   pause()

