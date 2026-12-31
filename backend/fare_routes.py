from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Train, Station, TrainRoute, Coach
from schemas import FareRequest
from fare_calculator import calculate_fare


router = APIRouter(
    prefix="/fares",
    tags=["Fare Management"]
)


@router.post("/calculate")
def get_fare(
    data: FareRequest,
    db: Session = Depends(get_db)
):

    train = db.get(Train, data.train_id)

    if not train:
        raise HTTPException(
            404, "Train not found"
        )

    source = db.query(Station).filter(
        Station.station_code ==
        data.source_code.strip().upper()
    ).first()

    destination = db.query(Station).filter(
        Station.station_code ==
        data.destination_code.strip().upper()
    ).first()

    if not source or not destination:
        raise HTTPException(
            404, "Invalid station code"
        )

    source_stop = db.query(TrainRoute).filter(
        TrainRoute.train_id == train.id,
        TrainRoute.station_id == source.id
    ).first()

    destination_stop = db.query(TrainRoute).filter(
        TrainRoute.train_id == train.id,
        TrainRoute.station_id == destination.id
    ).first()

    if not source_stop or not destination_stop:
        raise HTTPException(
            400,
            "Train does not serve selected stations"
        )

    if (
        source_stop.stop_number
        >= destination_stop.stop_number
    ):
        raise HTTPException(
            400,
            "Invalid journey direction"
        )

    coach = db.query(Coach).filter(
        Coach.train_id == train.id,
        Coach.travel_class == data.travel_class
    ).first()

    if not coach:
        raise HTTPException(
            400,
            "Selected class is unavailable "
            "on this train"
        )

    distance = (
        destination_stop.distance_km
        - source_stop.distance_km
    )

    try:

        fare = calculate_fare(
            distance_km=distance,
            travel_class=data.travel_class,
            quota=data.quota,
            is_superfast=train.is_superfast
        )

    except ValueError as error:

        raise HTTPException(
            400, str(error)
        )

    return {
        "train_id": train.id,
        "train_number": train.train_number,
        "train_name": train.train_name,
        "source": source.station_name,
        "destination": destination.station_name,
        **fare
    }