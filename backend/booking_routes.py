from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from uuid import uuid4

from database import get_db
from models import Seat, Booking
from schemas import BookingCreate

router = APIRouter(
    prefix="/bookings",
    tags=["Booking Management"]
)


@router.post("/", status_code=201)
def book_ticket(
    data: BookingCreate,
    db: Session = Depends(get_db)
):

    # Lock the selected seat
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

    # Generate a unique booking reference
    pnr = uuid4().hex[:12].upper()

    booking = Booking(
        seat_id=seat.id,
        passenger_name=data.passenger_name,
        pnr=pnr
    )

    seat.status = "BOOKED"

    db.add(booking)

    try:
        db.commit()
        db.refresh(booking)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Booking conflict. Please retry."
        )

    return {
        "message": "Ticket booked successfully",
        "booking_id": booking.id,
        "passenger_name": booking.passenger_name,
        "seat_id": booking.seat_id,
        "pnr": booking.pnr,
        "status": "CONFIRMED"
    }


@router.get("/{pnr}")
def get_booking(
    pnr: str,
    db: Session = Depends(get_db)
):

    booking = db.query(Booking).filter(
        Booking.pnr == pnr
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return booking
# @router.post("/", status_code=201)