from datetime import date,datetime
from database import DatabaseManager
from notification import BookingSubject,CustomerNotification,AdminNotification
class BookingService:
 def __init__(self,db=None,subject=None):
  self.db=db or DatabaseManager(); self.subject=subject or BookingSubject()
  if subject is None: self.subject.attach(CustomerNotification()); self.subject.attach(AdminNotification())
 def courts(self): return self.db.connection.execute('SELECT * FROM courts ORDER BY id').fetchall()
 def create(self,uid,cid,day,start,end):
  try: d=date.fromisoformat(day); s=datetime.strptime(start,'%H:%M'); e=datetime.strptime(end,'%H:%M')
  except ValueError as x: raise ValueError('Format tanggal YYYY-MM-DD dan jam HH:MM.') from x
  if d<date.today() or e<=s: raise ValueError('Tanggal lewat atau rentang jam tidak valid.')
  c=self.db.connection; court=c.execute('SELECT * FROM courts WHERE id=?',(cid,)).fetchone()
  if not court: raise ValueError('Lapangan tidak ditemukan.')
  if c.execute("SELECT 1 FROM bookings WHERE court_id=? AND date=? AND status!='Dibatalkan' AND start<? AND end>?",(cid,day,end,start)).fetchone(): raise ValueError('Jadwal sudah terisi.')
  hours=(e-s).seconds//3600
  if hours<1: raise ValueError('Durasi minimal satu jam.')
  q=c.execute("INSERT INTO bookings(user_id,court_id,date,start,end,total,status) VALUES(?,?,?,?,?,?, 'Menunggu Pembayaran')",(uid,cid,day,start,end,court['price']*hours)); c.commit(); return q.lastrowid
 def list(self,uid=None):
  sql='SELECT b.*,u.username,c.name court_name FROM bookings b JOIN users u ON u.id=b.user_id JOIN courts c ON c.id=b.court_id'; args=()
  if uid is not None: sql+=' WHERE b.user_id=?'; args=(uid,)
  return self.db.connection.execute(sql+' ORDER BY b.id DESC',args).fetchall()
 def owned(self,bid,uid):
  r=self.db.connection.execute('SELECT * FROM bookings WHERE id=? AND user_id=?',(bid,uid)).fetchone()
  if not r: raise ValueError('Booking tidak ditemukan atau bukan milik Anda.')
  return r
 def payment(self,bid,uid,method,processor):
  r=self.owned(bid,uid)
  if r['status']!='Menunggu Pembayaran': raise ValueError('Booking tidak menunggu pembayaran.')
  msg=processor.process(r['total']); self.db.connection.execute("UPDATE bookings SET payment_status='Menunggu Verifikasi',method=? WHERE id=?",(method,bid)); self.db.connection.commit(); return msg
 def verify(self,bid):
  r=self.db.connection.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()
  if not r or r['payment_status']!='Menunggu Verifikasi': raise ValueError('Booking tidak ada atau belum dibayar.')
  self.db.connection.execute("UPDATE bookings SET payment_status='Terverifikasi',status='Dikonfirmasi' WHERE id=?",(bid,)); self.db.connection.commit(); self.subject.notify(bid,'Dikonfirmasi')
 def change_status(self,bid,status):
  if status not in ('Selesai','Dibatalkan'): raise ValueError('Status tidak valid.')
  q=self.db.connection.execute('UPDATE bookings SET status=? WHERE id=?',(status,bid)); self.db.connection.commit()
  if not q.rowcount: raise ValueError('Booking tidak ditemukan.')
  self.subject.notify(bid,status)
 def cancel(self,bid,uid):
  r=self.owned(bid,uid)
  if r['status'] not in ('Menunggu Pembayaran','Dikonfirmasi'): raise ValueError('Booking tidak dapat dibatalkan.')
  self.change_status(bid,'Dibatalkan')
class CourtService:
 def __init__(self,db=None): self.db=db or DatabaseManager()
 def add(self,n,p): self.db.connection.execute('INSERT INTO courts(name,price) VALUES(?,?)',(n,p)); self.db.connection.commit()
 def update(self,i,n,p):
  q=self.db.connection.execute('UPDATE courts SET name=?,price=? WHERE id=?',(n,p,i)); self.db.connection.commit()
  if not q.rowcount: raise ValueError('Lapangan tidak ditemukan.')
 def delete(self,i):
  c=self.db.connection
  if c.execute('SELECT 1 FROM bookings WHERE court_id=?',(i,)).fetchone(): raise ValueError('Lapangan memiliki riwayat booking.')
  q=c.execute('DELETE FROM courts WHERE id=?',(i,)); c.commit()
  if not q.rowcount: raise ValueError('Lapangan tidak ditemukan.')
