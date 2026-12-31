from sqlalchemy import (
    Column, Integer, String, Date,
    DateTime, ForeignKey, UniqueConstraint, Time, CheckConstraint, Boolean, JSON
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
    is_superfast = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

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
    coach_id = Column(
        Integer,
        ForeignKey("coaches.id"),
        nullable=True
    )

    berth_type = Column(
        String(20),
        nullable=True
    )

    compartment_number = Column(
        String(10),
        nullable=True
    )

    compartment_type = Column(
        String(10),
        nullable=True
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
    journey_details = Column(JSON, nullable=True)

    booking_time = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    journey_details = Column(JSON, nullable=True)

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
class Station(Base):
    __tablename__ = "stations"

    id = Column(Integer, primary_key=True)

    station_code = Column(
        String(10), unique=True,
        nullable=False, index=True
    )

    station_name = Column(
        String(100), nullable=False
    )

    city = Column(String(100), nullable=False)

    state = Column(String(100), nullable=False)


class TrainRoute(Base):
    __tablename__ = "train_routes"

    id = Column(Integer, primary_key=True)

    train_id = Column(
        Integer,
        ForeignKey("trains.id"),
        nullable=False
    )

    station_id = Column(
        Integer,
        ForeignKey("stations.id"),
        nullable=False
    )

    stop_number = Column(Integer, nullable=False)

    distance_km = Column(Integer, nullable=False)

    arrival_time = Column(Time, nullable=True)

    departure_time = Column(Time, nullable=True)

    day_number = Column(
        Integer, nullable=False, default=1
    )

    __table_args__ = (
        UniqueConstraint("train_id", "stop_number"),
        UniqueConstraint("train_id", "station_id"),
        CheckConstraint("distance_km >= 0"),
        CheckConstraint("stop_number >= 1"),
        CheckConstraint("day_number >= 1"),
    )
class Coach(Base):
    __tablename__ = "coaches"

    id = Column(Integer, primary_key=True)

    train_id = Column(
        Integer,
        ForeignKey("trains.id"),
        nullable=False
    )

    coach_number = Column(
        String(10), nullable=False
    )

    travel_class = Column(
        String(5), nullable=False
    )

    capacity = Column(
        Integer, nullable=False
    )

    __table_args__ = (
        UniqueConstraint("train_id", "coach_number"),
        CheckConstraint("capacity > 0"),
        CheckConstraint(
            "travel_class IN "
            "('1A', '2A', '3A', '3E', 'SL', 'CC', '2S')"
        ),
    )