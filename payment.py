from abc import ABC,abstractmethod
class PaymentStrategy(ABC):
 @abstractmethod
 def pay(self,amount): pass
class CashPayment(PaymentStrategy):
 def pay(self,amount): return f'Tunai Rp{amount:,} berhasil disimulasikan.'
class TransferPayment(PaymentStrategy):
 def pay(self,amount): return f'Transfer Rp{amount:,} berhasil disimulasikan.'
class QRISPayment(PaymentStrategy):
 def pay(self,amount): return f'QRIS Rp{amount:,} berhasil disimulasikan.'
class PaymentProcessor:
 def __init__(self,strategy): self.strategy=strategy
 def process(self,amount): return self.strategy.pay(amount)
