from pydantic import BaseModel, Field
from datetime import date
from typing import Literal
from datetime import time
from typing import Optional
from typing import Literal, Optional

class TrainCreate(BaseModel):
    train_number: str = Field(min_length=1, max_length=20)
    train_name: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    journey_date: date
    fare: int = Field(default=500, gt=0)
    is_superfast: bool = False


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

    source_code: str = Field(
        min_length=2,
        max_length=10
    )

    destination_code: str = Field(
        min_length=2,
        max_length=10
    )

    travel_class: Literal[
        "1A", "2A", "3A", "3E",
        "SL", "CC", "2S"
    ]

    quota: Literal[
        "GENERAL", "TATKAL"
    ] = "GENERAL"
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

class StationCreate(BaseModel):
    station_code: str = Field(
        min_length=2, max_length=10
    )
    station_name: str = Field(
        min_length=1, max_length=100
    )
    city: str
    state: str


class RouteStopCreate(BaseModel):
    station_id: int = Field(gt=0)
    stop_number: int = Field(ge=1)
    distance_km: int = Field(ge=0)
    arrival_time: Optional[time] = None
    departure_time: Optional[time] = None
    day_number: int = Field(default=1, ge=1)


class TrainRouteCreate(BaseModel):
    stops: list[RouteStopCreate] = Field(
        min_length=2
    )
class CoachCreate(BaseModel):

    coach_number: str = Field(
        min_length=2,
        max_length=6
    )

    travel_class: Literal[
        "1A", "2A", "3A", "3E",
        "SL", "CC", "2S"
    ]

    capacity: Optional[int] = Field(
        default=None,
        ge=1,
        le=150
    )
class FareRequest(BaseModel):

    train_id: int = Field(gt=0)

    source_code: str = Field(
        min_length=2,
        max_length=10
    )

    destination_code: str = Field(
        min_length=2,
        max_length=10
    )

    travel_class: Literal[
        "1A", "2A", "3A", "3E",
        "SL", "CC", "2S"
    ]

    quota: Literal[
        "GENERAL", "TATKAL"
    ] = "GENERAL"