from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Train, Station, TrainRoute
from schemas import TrainRouteCreate


router = APIRouter(
    prefix="/routes",
    tags=["Train Route Management"]
)


@router.post("/{train_id}", status_code=201)
def create_train_route(
    train_id: int,
    data: TrainRouteCreate,
    db: Session = Depends(get_db)
):
    train = db.query(Train).filter(
        Train.id == train_id
    ).with_for_update().first()

    if not train:
        raise HTTPException(404, "Train not found")

    existing = db.query(TrainRoute).filter(
        TrainRoute.train_id == train_id
    ).first()

    if existing:
        raise HTTPException(409, "Route already exists")

    stops = sorted(
        data.stops,
        key=lambda stop: stop.stop_number
    )

    if stops[0].distance_km != 0:
        raise HTTPException(
            400, "First station distance must be zero"
        )

    station_ids = set()
    previous_distance = -1
    previous_day = 1

    for index, stop in enumerate(stops, start=1):

        if stop.stop_number != index:
            raise HTTPException(
                400, "Stop numbers must be consecutive"
            )

        if stop.station_id in station_ids:
            raise HTTPException(
                400, "Duplicate station in route"
            )

        if stop.distance_km <= previous_distance:
            raise HTTPException(
                400, "Distance must increase at every stop"
            )

        if stop.day_number < previous_day:
            raise HTTPException(
                400, "Invalid journey day sequence"
            )

        station = db.get(Station, stop.station_id)

        if not station:
            raise HTTPException(
                404, f"Station {stop.station_id} not found"
            )

        station_ids.add(stop.station_id)
        previous_distance = stop.distance_km
        previous_day = stop.day_number

        route = TrainRoute(
            train_id=train_id,
            **stop.model_dump()
        )

        db.add(route)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Route creation conflict")

    return {
        "message": "Train route created successfully",
        "train_id": train_id,
        "total_stops": len(stops),
        "total_distance_km": stops[-1].distance_km
    }


@router.get("/{train_id}")
def get_train_route(
    train_id: int,
    db: Session = Depends(get_db)
):
    train = db.get(Train, train_id)

    if not train:
        raise HTTPException(404, "Train not found")

    stops = db.query(TrainRoute, Station).join(
        Station,
        TrainRoute.station_id == Station.id
    ).filter(
        TrainRoute.train_id == train_id
    ).order_by(
        TrainRoute.stop_number
    ).all()

    return {
        "train_number": train.train_number,
        "train_name": train.train_name,
        "route": [
            {
                "stop_number": route.stop_number,
                "station_code": station.station_code,
                "station_name": station.station_name,
                "distance_km": route.distance_km,
                "arrival_time": route.arrival_time,
                "departure_time": route.departure_time,
                "day_number": route.day_number
            }
            for route, station in stops
        ]
    }