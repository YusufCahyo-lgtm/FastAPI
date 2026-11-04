import pandas as pd
from sqlalchemy import create_engine
from app.config import settings

def seed_csv_to_postgres():
    csv_file_path = "data/data_tap_transjakarta.csv"
    
    # Membuat engine koneksi database dari file config modular
    engine = create_engine(settings.DATABASE_URL)
    
    print("Memulai pembacaan file data CSV Transjakarta...")
    try:
        # Membaca CSV
        df = pd.read_csv(csv_file_path)
        
        # Memasukkan data ke tabel bernama 'tap_transactions'
        df.to_sql('tap_transactions', con=engine, if_exists='append', index=False)
        print("Data CSV Berhasil dimigrasikan ke PostgreSQL!")
    except Exception as e:
        print(f"Gagal melakukan seeding data: {e}")
