from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Train, Coach, Seat
from schemas import CoachCreate

from coach_config import (
    COACH_CONFIG,
    get_berth_type,
    get_first_ac_compartment
)


router = APIRouter(
    prefix="/coaches",
    tags=["Coach Management"]
)


@router.get("/classes")
def get_travel_classes():
    return [
        {
            "travel_class": travel_class,
            "name": config["name"],
            "default_capacity": config["capacity"],
            "tatkal_allowed": config["tatkal_allowed"]
        }
        for travel_class, config in COACH_CONFIG.items()
        if config["tatkal_allowed"]
    ]

@router.post("/{train_id}", status_code=201)
def create_coach(
    train_id: int,
    data: CoachCreate,
    db: Session = Depends(get_db)
):

    train = db.query(Train).filter(
        Train.id == train_id
    ).with_for_update().first()

    if not train:
        raise HTTPException(404, "Train not found")

    config = COACH_CONFIG[data.travel_class]

    coach_number = data.coach_number.strip().upper()

    prefix = config["prefix"]
    suffix = coach_number[len(prefix):]

    if (
        not coach_number.startswith(prefix)
        or not suffix.isascii()
        or not suffix.isdigit()
        or int(suffix) < 1
    ):
        raise HTTPException(
            400,
            f"Invalid coach number. Expected {prefix}1"
        )

    existing = db.query(Coach).filter(
        Coach.train_id == train_id,
        Coach.coach_number == coach_number
    ).first()

    if existing:
        raise HTTPException(
            409, "Coach already exists"
        )

    capacity = data.capacity or config["capacity"]

    if data.travel_class == "1A" and capacity != 24:
        raise HTTPException(
            400,
            "Current First AC layout requires 24 berths"
        )

    coach = Coach(
        train_id=train_id,
        coach_number=coach_number,
        travel_class=data.travel_class,
        capacity=capacity
    )

    try:
        db.add(coach)
        db.flush()

        seats = []

        for number in range(1, capacity + 1):

            compartment_number = None
            compartment_type = None

            if data.travel_class == "1A":

                (
                    compartment_number,
                    compartment_type
                ) = get_first_ac_compartment(number)

            seat = Seat(
                train_id=train_id,
                coach_id=coach.id,
                seat_number=f"{coach_number}-{number}",
                berth_type=get_berth_type(
                    data.travel_class,
                    number
                ),
                compartment_number=compartment_number,
                compartment_type=compartment_type,
                status="AVAILABLE"
            )

            seats.append(seat)

        db.add_all(seats)
        db.commit()
        db.refresh(coach)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            409,
            "Coach or seat creation conflict"
        )

    return {
        "message": "Coach created successfully",
        "coach_id": coach.id,
        "coach_number": coach.coach_number,
        "travel_class": coach.travel_class,
        "total_seats": coach.capacity,
        "tatkal_allowed": config["tatkal_allowed"]
    }


@router.get("/{train_id}")
def get_coaches(
    train_id: int,
    db: Session = Depends(get_db)
):

    if not db.get(Train, train_id):
        raise HTTPException(404, "Train not found")

    return db.query(Coach).filter(
        Coach.train_id == train_id
    ).order_by(Coach.id).all()