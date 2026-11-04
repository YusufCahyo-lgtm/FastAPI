from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.scripts.seed_data import seed_csv_to_postgres
from app.routers import gate

# 1. Bikin fungsi lifespan untuk menampung logika startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Semua kode di sini akan dieksekusi saat aplikasi BARU MENYALA (Startup)
    init_db()               # Pastikan tabel di PostgreSQL dibuat
    seed_csv_to_postgres()  # Lakukan seeding data dari CSV
    
    yield
    # (Opsional) Semua kode setelah yield akan dieksekusi saat aplikasi DIMATIKAN (Shutdown)
    print("Aplikasi Transjakarta API dimatikan...")

# 2. Masukkan fungsi lifespan ke dalam inisialisasi FastAPI
app = FastAPI(title="Transjakarta Tap Gate API System", lifespan=lifespan)

# 3. Registrasi rute API modular tetap sama
app.include_router(gate.router, prefix="/api/v1")
