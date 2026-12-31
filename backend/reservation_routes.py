import json

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Seat, Coach
from schemas import ReservationCreate
from valkey_client import valkey_client
from fare_service import get_journey_fare


router = APIRouter(
    prefix="/reservations",
    tags=["Seat Reservations"]
)


RESERVATION_TTL = 300


RESERVE_SCRIPT = """
if redis.call("EXISTS", KEYS[1]) == 1 then
    return 0
end

redis.call(
    "SET",
    KEYS[1],
    ARGV[1],
    "EX",
    ARGV[2]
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
            404, "Seat not found"
        )

    if seat.status != "AVAILABLE":
        raise HTTPException(
            409, "Seat is unavailable"
        )

    if not seat.coach_id:
        raise HTTPException(
            400,
            "Seat is not assigned to a coach"
        )

    coach = db.get(Coach, seat.coach_id)

    if not coach:
        raise HTTPException(
            404, "Coach not found"
        )

    if coach.travel_class != data.travel_class:
        raise HTTPException(
            400,
            "Seat does not belong to selected class"
        )

    fare = get_journey_fare(
        db=db,
        train_id=seat.train_id,
        source_code=data.source_code,
        destination_code=data.destination_code,
        travel_class=data.travel_class,
        quota=data.quota
    )

    reservation_id = uuid4().hex

    reservation = {
        "reservation_id": reservation_id,
        "seat_id": seat.id,
        "seat_number": seat.seat_number,
        "coach_number": coach.coach_number,
        "berth_type": seat.berth_type,
        "passenger_name": data.passenger_name,
        "amount": fare["total_fare"],
        "journey_details": fare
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
            409,
            "Seat is already temporarily reserved"
        )

    return {
        "message": "Seat reserved successfully",
        **reservation,
        "status": "HELD",
        "expires_in": RESERVATION_TTL
    }


@router.get("/{seat_id}")
def reservation_status(seat_id: int):

    key = f"seat_hold:{seat_id}"

    ttl = valkey_client.ttl(key)

    return {
        "seat_id": seat_id,
        "reservation_active": ttl >= 0,
        "expires_in": max(ttl, 0)
    }