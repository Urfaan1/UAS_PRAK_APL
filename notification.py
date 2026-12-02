from abc import ABC,abstractmethod
class BookingObserver(ABC):
 @abstractmethod
 def update(self,bid,status): pass
class CustomerNotification(BookingObserver):
 def update(self,bid,status): print(f'[NOTIFIKASI PELANGGAN] Booking #{bid}: {status}')
class AdminNotification(BookingObserver):
 def update(self,bid,status): print(f'[NOTIFIKASI ADMIN] Booking #{bid}: {status}')
class BookingSubject:
 def __init__(self): self.observers=[]
 def attach(self,o): self.observers.append(o)
 def notify(self,bid,status):
  for o in self.observers: o.update(bid,status)
