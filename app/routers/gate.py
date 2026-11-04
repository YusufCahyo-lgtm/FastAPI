from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import redis
import json

from app.database import get_db  # Menggunakan dependency database terpusat
from app.models.transaction import TapTransaction
from app.schemas.transaction import TapRequest, TapResponse
from app.config import settings

router = APIRouter(
    prefix="/gate",
    tags=["Gate Automation"]
)

# Dependency untuk terhubung ke Redis Container tetap dipertahankan di sini
def get_redis():
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

# Endpoint untuk menerima request JSON Tap Gate masuk/keluar Halte
@router.post("/tap", response_model=TapResponse, status_code=status.HTTP_201_CREATED)
async def process_gate_tap(
    request: TapRequest, 
    db: Session = Depends(get_db), 
    rd: redis.Redis = Depends(get_redis)
):
    try:
        # 1. Simpan data transaksi jangka panjang ke PostgreSQL
        new_transaction = TapTransaction(
            id_tiket=request.id_tiket,
            id_penumpang=request.id_penumpang,
            kode_halte=request.kode_halte,
            waktu_tap=request.waktu_tap,
            saldo_terpotong=request.saldo_terpotong,
            status_gate=request.status_gate
        )
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)
        
        # 2. Simpan/Cache status tap terakhir ke Redis untuk performa kecepatan tinggi
        # Menggunakan key kombinasi id_penumpang untuk pelacakan real-time halte
        redis_key = f"passenger:active:{request.id_penumpang}"
        passenger_status = {
            "last_halte": request.kode_halte,
            "last_status": request.status_gate,
            "last_tap": request.waktu_tap.isoformat()
        }
        # Data di-cache di Redis selama 2 jam (7200 detik) untuk monitoring operasional harian
        rd.setex(redis_key, 7200, json.dumps(passenger_status))
        
        # 3. Kembalikan balasan JSON terstruktur ke Client/Frontend
        return TapResponse(
            status="success",
            message=f"Tap {request.status_gate} berhasil diproses di Halte {request.kode_halte}",
            data=request
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gagal memproses data gate: {str(e)}"
        )

