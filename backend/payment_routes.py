import json
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Payment, Seat, Booking
from schemas import PaymentOrderCreate, PaymentProcess
from valkey_client import valkey_client

router = APIRouter(
    prefix="/payments",
    tags=["Payment Management"]
)


RELEASE_SCRIPT = """
local value = redis.call('GET', KEYS[1])

if not value then
    return 0
end

local reservation = cjson.decode(value)

if reservation.reservation_id == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end

return 0
"""


def release_reservation(seat_id, reservation_id):
    valkey_client.eval(
        RELEASE_SCRIPT,
        1,
        f"seat_hold:{seat_id}",
        reservation_id
    )


# Create a payment order
@router.post("/create-order", status_code=201)
def create_payment_order(
    data: PaymentOrderCreate,
    db: Session = Depends(get_db)
):
    seat = db.query(Seat).filter(
        Seat.id == data.seat_id
    ).with_for_update().first()

    if not seat:
        raise HTTPException(404, "Seat not found")

    if seat.status != "AVAILABLE":
        raise HTTPException(409, "Seat already booked")

    key = f"seat_hold:{data.seat_id}"

    raw = valkey_client.get(key)

    if not raw:
        raise HTTPException(409, "Reservation expired")

    reservation = json.loads(raw)

    if reservation["reservation_id"] != data.reservation_id:
        raise HTTPException(403, "Invalid reservation")

    existing = db.query(Payment).filter(
        Payment.reservation_id == data.reservation_id
    ).first()

    if existing:
        return {
            "order_id": existing.order_id,
            "amount": existing.amount,
            "payment_status": existing.payment_status
        }

    payment = Payment(
        order_id="ORD_" + uuid4().hex,
        reservation_id=data.reservation_id,
        seat_id=data.seat_id,
        passenger_name=reservation["passenger_name"],
        amount=reservation["amount"],
        payment_status="PENDING"
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {
        "message": "Payment order created",
        "order_id": payment.order_id,
        "amount": payment.amount,
        "currency": "INR",
        "payment_status": payment.payment_status
    }


# Process simulated payment
@router.post("/process")
def process_payment(
    data: PaymentProcess,
    db: Session = Depends(get_db)
):
    payment = db.query(Payment).filter(
        Payment.order_id == data.order_id
    ).with_for_update().first()

    if not payment:
        raise HTTPException(404, "Payment order not found")

    if payment.reservation_id != data.reservation_id:
        raise HTTPException(403, "Invalid reservation")

    # Prevent duplicate payment processing
    if payment.payment_status == "SUCCESS":
        booking = db.get(Booking, payment.booking_id)

        return {
            "message": "Payment already processed",
            "transaction_id": payment.transaction_id,
            "payment_status": "SUCCESS",
            "pnr": booking.pnr
        }

    if payment.payment_status != "PENDING":
        raise HTTPException(
            409, "Payment order is no longer active"
        )

    seat = db.query(Seat).filter(
        Seat.id == payment.seat_id
    ).with_for_update().first()

    key = f"seat_hold:{payment.seat_id}"

    raw = valkey_client.get(key)

    if (
        not raw
        or json.loads(raw)["reservation_id"]
        != payment.reservation_id
        or not seat
        or seat.status != "AVAILABLE"
    ):
        payment.payment_status = "EXPIRED"
        db.commit()

        raise HTTPException(
            409, "Reservation expired or seat unavailable"
        )

    payment.payment_method = data.payment_method

    # Simulate failed payment
    if not data.simulate_success:

        payment.payment_status = "FAILED"

        db.commit()

        release_reservation(
            payment.seat_id,
            payment.reservation_id
        )

        return {
            "message": "Payment failed. Seat released.",
            "payment_status": "FAILED"
        }

    # Simulate successful payment
    payment.transaction_id = "TXN_" + uuid4().hex

    booking = Booking(
        seat_id=seat.id,
        passenger_name=payment.passenger_name,
        pnr=uuid4().hex[:12].upper()
    )

    seat.status = "BOOKED"

    db.add(booking)
    db.flush()

    payment.booking_id = booking.id
    payment.payment_status = "SUCCESS"

    db.commit()

    release_reservation(
        payment.seat_id,
        payment.reservation_id
    )

    return {
        "message": "Payment successful. Ticket confirmed.",
        "order_id": payment.order_id,
        "transaction_id": payment.transaction_id,
        "amount": payment.amount,
        "payment_status": "SUCCESS",
        "passenger_name": booking.passenger_name,
        "seat_id": booking.seat_id,
        "pnr": booking.pnr,
        "booking_status": "CONFIRMED"
    }