import sqlite3, hashlib, os
class DatabaseManager:
    _instance=None
    def __new__(cls,path=None):
        if cls._instance is None:
            x=super().__new__(cls); x.path=path or os.path.join(os.path.dirname(__file__),'database','booking.db'); x.connection=sqlite3.connect(x.path); x.connection.row_factory=sqlite3.Row; x.connection.execute('PRAGMA foreign_keys=ON'); cls._instance=x
        return cls._instance
    @staticmethod
    def hash_password(s): return hashlib.sha256(s.encode()).hexdigest()
    def initialize(self):
        c=self.connection; c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,password TEXT,role TEXT NOT NULL); CREATE TABLE IF NOT EXISTS courts(id INTEGER PRIMARY KEY,name TEXT NOT NULL,price INTEGER NOT NULL CHECK(price>0)); CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL REFERENCES users(id),court_id INTEGER NOT NULL REFERENCES courts(id),date TEXT NOT NULL,start TEXT NOT NULL,end TEXT NOT NULL,total INTEGER NOT NULL,status TEXT NOT NULL,payment_status TEXT NOT NULL DEFAULT 'Belum Dibayar',method TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);'''); c.commit()
        if not c.execute('SELECT 1 FROM users WHERE username=?',('admin',)).fetchone(): c.execute('INSERT INTO users(username,password,role) VALUES(?,?,?)',('admin',self.hash_password('admin123'),'admin'))
        if not c.execute('SELECT 1 FROM courts').fetchone(): c.executemany('INSERT INTO courts(name,price) VALUES(?,?)',[('Lapangan A',50000),('Lapangan B',60000),('Lapangan C',75000)])
        c.commit()
