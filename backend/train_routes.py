from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from valkey_client import valkey_client

from database import get_db
from models import Train, Seat
from schemas import TrainCreate, SeatCreate

router = APIRouter(
    prefix="/trains",
    tags=["Train Management"]
)


# Add a new train
@router.post("/", status_code=201)
def create_train(
    train: TrainCreate,
    db: Session = Depends(get_db)
):
    new_train = Train(**train.model_dump())

    db.add(new_train)

    try:
        db.commit()
        db.refresh(new_train)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Train already exists for this date"
        )

    return new_train


# Display all trains
@router.get("/")
def get_trains(db: Session = Depends(get_db)):
    return db.query(Train).all()


# Generate seats for a train
@router.post("/{train_id}/seats", status_code=201)
def create_seats(
    train_id: int,
    data: SeatCreate,
    db: Session = Depends(get_db)
):
    train = db.query(Train).filter(
        Train.id == train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    existing_seats = db.query(Seat).filter(
        Seat.train_id == train_id
    ).count()

    if existing_seats > 0:
        raise HTTPException(
            status_code=409,
            detail="Seats already generated"
        )

    seats = []

    for i in range(1, data.total_seats + 1):
        seats.append(
            Seat(
                train_id=train_id,
                seat_number=f"S{i}",
                status="AVAILABLE"
            )
        )

    db.add_all(seats)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Seat generation conflict"
        )

    return {
        "message": "Seats generated successfully",
        "train_id": train_id,
        "total_seats": data.total_seats
    }


# Display seats for a train
@router.get("/{train_id}/seats")
def get_seats(
    train_id: int,
    db: Session = Depends(get_db)
):
    train = db.query(Train).filter(
        Train.id == train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    seats = db.query(Seat).filter(
        Seat.train_id == train_id
    ).order_by(Seat.id).all()

    result = []

    for seat in seats:

        status = seat.status

        if status == "AVAILABLE":
            if valkey_client.exists(
                f"seat_hold:{seat.id}"
            ):
                status = "HELD"

        result.append({
            "id": seat.id,
            "train_id": seat.train_id,
            "seat_number": seat.seat_number,
            "status": status,
            "fare": train.fare
        })

    return result