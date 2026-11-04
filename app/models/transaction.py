from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class TapTransaction(Base):
    __tablename__ = "tap_transactions"

    # Jika CSV belum memiliki primary key numerik, SQLAlchemy membutuhkan satu kolom penanda
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Kolom yang disesuaikan dengan data tiket dummy Transjakarta Anda
    id_tiket = Column(String(50), index=True, nullable=False)
    id_penumpang = Column(String(50), index=True, nullable=False)
    kode_halte = Column(String(20), index=True, nullable=False)
    waktu_tap = Column(DateTime, nullable=False)
    saldo_terpotong = Column(Float, default=0.0)
    status_gate = Column(String(20), nullable=False)  # Contoh: 'IN' atau 'OUT'
