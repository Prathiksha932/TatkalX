from sqlalchemy import (
    Column, Integer, String, Date,
    DateTime, ForeignKey, UniqueConstraint
)
from sqlalchemy.sql import func
from database import Base


class Train(Base):
    __tablename__ = "trains"

    id = Column(Integer, primary_key=True)
    train_number = Column(String(20), nullable=False)
    train_name = Column(String(100), nullable=False)
    source = Column(String(100), nullable=False)
    destination = Column(String(100), nullable=False)
    journey_date = Column(Date, nullable=False)
    fare = Column(Integer, nullable=False, default=500)

    __table_args__ = (
        UniqueConstraint("train_number", "journey_date"),
    )


class Seat(Base):
    __tablename__ = "seats"

    id = Column(Integer, primary_key=True)

    train_id = Column(
        Integer,
        ForeignKey("trains.id"),
        nullable=False
    )

    seat_number = Column(String(10), nullable=False)

    status = Column(
        String(20),
        default="AVAILABLE",
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint("train_id", "seat_number"),
    )


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)

    seat_id = Column(
        Integer,
        ForeignKey("seats.id"),
        unique=True,
        nullable=False
    )

    passenger_name = Column(String(100), nullable=False)

    pnr = Column(String(20), unique=True, nullable=False)

    booking_time = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        String(50), unique=True, nullable=False
    )

    reservation_id = Column(
        String(50), unique=True, nullable=False
    )

    seat_id = Column(
        Integer, ForeignKey("seats.id"), nullable=False
    )

    passenger_name = Column(String(100), nullable=False)

    amount = Column(Integer, nullable=False)

    payment_method = Column(String(20), nullable=True)

    transaction_id = Column(
        String(50), unique=True, nullable=True
    )

    payment_status = Column(
        String(20), default="PENDING", nullable=False
    )

    booking_id = Column(
        Integer, ForeignKey("bookings.id"),
        unique=True, nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )