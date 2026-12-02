from database import DatabaseManager
from menu import run
if __name__=='__main__':
 DatabaseManager().initialize()
 try: run()
 except (KeyboardInterrupt,EOFError): print('\nProgram ditutup.')
