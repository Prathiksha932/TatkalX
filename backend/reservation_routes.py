import json
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Seat, Train
from schemas import ReservationCreate
from valkey_client import valkey_client

router = APIRouter(
    prefix="/reservations",
    tags=["Seat Reservation"]
)

RESERVATION_TTL = 300


RESERVE_SCRIPT = """
if redis.call('EXISTS', KEYS[1]) == 1 then
    return 0
end

redis.call(
    'SET', KEYS[1], ARGV[1],
    'EX', ARGV[2]
)

return 1
"""


@router.post("/", status_code=201)
def reserve_seat(
    data: ReservationCreate,
    db: Session = Depends(get_db)
):
    seat = db.query(Seat).filter(
        Seat.id == data.seat_id
    ).with_for_update().first()

    if not seat:
        raise HTTPException(
            status_code=404,
            detail="Seat not found"
        )

    if seat.status != "AVAILABLE":
        raise HTTPException(
            status_code=409,
            detail="Seat already booked"
        )

    train = db.query(Train).filter(
        Train.id == seat.train_id
    ).first()

    reservation_id = uuid4().hex

    reservation = {
        "reservation_id": reservation_id,
        "seat_id": seat.id,
        "passenger_name": data.passenger_name,
        "amount": train.fare
    }

    key = f"seat_hold:{seat.id}"

    result = valkey_client.eval(
        RESERVE_SCRIPT,
        1,
        key,
        json.dumps(reservation),
        RESERVATION_TTL
    )

    if result == 0:
        raise HTTPException(
            status_code=409,
            detail="Seat temporarily reserved by another passenger"
        )

    return {
        "message": "Seat reserved successfully",
        **reservation,
        "status": "HELD",
        "expires_in": RESERVATION_TTL
    }


@router.get("/{seat_id}")
def check_reservation(seat_id: int):

    key = f"seat_hold:{seat_id}"

    ttl = valkey_client.ttl(key)

    if ttl < 0:
        return {
            "seat_id": seat_id,
            "reservation_active": False
        }

    return {
        "seat_id": seat_id,
        "reservation_active": True,
        "expires_in": ttl
    }