from pydantic import BaseModel, Field
from datetime import date
from typing import Literal

class TrainCreate(BaseModel):
    train_number: str = Field(min_length=1, max_length=20)
    train_name: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    journey_date: date
    fare: int = Field(default=500, gt=0)


class SeatCreate(BaseModel):
    total_seats: int = Field(ge=1, le=1000)
class BookingCreate(BaseModel):
    seat_id: int = Field(gt=0)
    passenger_name: str = Field(
        min_length=1,
        max_length=100
    )
class ReservationCreate(BaseModel):
    seat_id: int = Field(gt=0)
    passenger_name: str = Field(
        min_length=1,
        max_length=100
    )
class PaymentOrderCreate(BaseModel):
    seat_id: int = Field(gt=0)
    reservation_id: str


class PaymentProcess(BaseModel):
    order_id: str
    reservation_id: str

    payment_method: Literal[
        "UPI",
        "DEBIT_CARD",
        "CREDIT_CARD",
        "NET_BANKING"
    ]

    simulate_success: bool = True