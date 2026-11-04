from pydantic import BaseModel
from datetime import datetime

# Skema yang dikirim oleh Client saat melakukan Tap In/Out
class TapRequest(BaseModel):
    id_tiket: str
    id_penumpang: str
    kode_halte: str
    waktu_tap: datetime
    saldo_terpotong: float
    status_gate: str

    class Config:
        from_attributes = True

# Skema respons JSON standar yang akan dikirim balik ke Client
class TapResponse(BaseModel):
    status: str
    message: str
    data: TapRequest

    class Config:
        from_attributes = True
