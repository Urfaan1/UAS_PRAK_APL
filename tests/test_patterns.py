import os,tempfile,unittest
from database import DatabaseManager
from auth import AuthService
from booking import BookingService
from payment import PaymentProcessor,CashPayment,TransferPayment,QRISPayment
from notification import BookingSubject,CustomerNotification,AdminNotification
class PatternTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); DatabaseManager._instance=None; self.db=DatabaseManager(os.path.join(self.tmp.name,'test.db')); self.db.initialize(); self.auth=AuthService(self.db); self.user=self.auth.register('tester','pass123'); self.other=self.auth.register('other','pass123'); self.subject=BookingSubject(); self.customer=CustomerNotification(); self.admin=AdminNotification(); self.subject.attach(self.customer); self.subject.attach(self.admin); self.service=BookingService(self.db,self.subject)
 def tearDown(self): self.db.connection.close(); DatabaseManager._instance=None; self.tmp.cleanup()
 def test_singleton_and_persistence(self):
  self.assertIs(DatabaseManager(),DatabaseManager()); self.assertEqual(self.db.connection.execute('select count(*) from courts').fetchone()[0],3)
 def test_all_payment_strategies(self):
  for strategy in (CashPayment(),TransferPayment(),QRISPayment()): self.assertIn('berhasil',PaymentProcessor(strategy).process(50000))
 def test_booking_overlap_payment_observers_and_privacy(self):
  bid=self.service.create(self.user.id,1,'2099-01-01','09:00','10:00')
  with self.assertRaises(ValueError): self.service.create(self.other.id,1,'2099-01-01','09:30','10:30')
  with self.assertRaises(ValueError): self.service.owned(bid,self.other.id)
  self.service.payment(bid,self.user.id,'Tunai',PaymentProcessor(CashPayment())); self.service.verify(bid)
  self.assertEqual(self.service.owned(bid,self.user.id)['status'],'Dikonfirmasi')
  self.assertEqual(len(self.service.list(self.other.id)),0)
  self.assertEqual(self.service.list()[0]['payment_status'],'Terverifikasi')
 def test_cancel_releases_slot(self):
  bid=self.service.create(self.user.id,1,'2099-01-02','09:00','10:00'); self.service.cancel(bid,self.user.id); self.assertNotEqual(self.service.create(self.other.id,1,'2099-01-02','09:00','10:00'),bid)
if __name__=='__main__': unittest.main()
