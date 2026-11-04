import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError

from app.config import settings
from app.models.transaction import Base

# 1. Konfigurasi Database Engine
# pool_pre_ping=True memastikan koneksi yang mati akan diperiksa otomatis sebelum digunakan
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)

# 2. Pembuat Sesi Database (Session Factory)
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine
)

# 3. Fungsi untuk Menginisialisasi Tabel Database
def init_db():
    """
    Fungsi untuk membuat tabel secara otomatis di PostgreSQL.
    Dilengkapi dengan logika retry/menunggu karena container PostgreSQL 
    membutuhkan waktu beberapa detik untuk siap menerima koneksi saat dijalankan via Docker Compose.
    """
    print("Mengecek dan menginisialisasi tabel database...")
    retries = 5
    while retries > 0:
        try:
            # Membuat semua tabel yang terdaftar pada kelas 'Base' (termasuk model TapTransaction)
            Base.metadata.create_all(bind=engine)
            print("Tabel database berhasil diinisialisasi/diverifikasi.")
            break
        except OperationalError as e:
            retries -= 1
            print(f"PostgreSQL belum siap. Menunggu... ({retries} percobaan tersisa). Error: {e}")
            time.sleep(3)
    else:
        print("Gagal terhubung ke database setelah beberapa percobaan.")

# 4. Dependency Injection untuk Kontroller/Router FastAPI
def get_db():
    """
    Menyediakan sesi database yang terisolasi untuk setiap request API.
    Sesi akan otomatis ditutup setelah proses request selesai untuk mencegah kebocoran koneksi.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
