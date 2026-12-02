from database import DatabaseManager
from models import User
class AuthService:
    def __init__(self,db=None): self.db=db or DatabaseManager()
    def login(self,u,p):
        r=self.db.connection.execute('SELECT * FROM users WHERE username=? AND password=?',(u,self.db.hash_password(p))).fetchone()
        return User(r['id'],r['username'],r['role']) if r else None
    def register(self,u,p):
        if not u.strip() or len(p)<4: raise ValueError('Username wajib diisi dan password minimal 4 karakter.')
        try:
            q=self.db.connection.execute('INSERT INTO users(username,password,role) VALUES(?,?,?)',(u.strip(),self.db.hash_password(p),'customer')); self.db.connection.commit(); return User(q.lastrowid,u.strip(),'customer')
        except Exception as e: raise ValueError('Username sudah digunakan.') from e
