from datetime import date, timedelta
from typing import Optional, Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, aliased

from database import get_db
from models import Train, Station, TrainRoute, Coach, Seat
from coach_config import COACH_CONFIG
from fare_calculator import calculate_fare
from valkey_client import valkey_client


router = APIRouter(
    prefix="/search",
    tags=["Train Search"]
)


@router.get("/trains")
@router.get("/trains")
@router.get("/trains")
def search_trains(
    source_code: str,
    destination_code: str,
    journey_date: date,
    travel_class: Optional[
        Literal["2A", "3A", "3E", "SL", "CC", "2S"]
    ] = None,
    db: Session = Depends(get_db)
):
    quota = "TATKAL"

    source_code = source_code.strip().upper()
    destination_code = destination_code.strip().upper()

    if source_code == destination_code:
        raise HTTPException(
            400,
            "Source and destination must be different"
        )

    if (
        travel_class
        and quota == "TATKAL"
        and not COACH_CONFIG[travel_class]["tatkal_allowed"]
    ):
        raise HTTPException(
            400,
            "Tatkal is unavailable for selected class"
        )

    # Find source station
    source = db.query(Station).filter(
        Station.station_code == source_code
    ).first()

    # Find destination station
    destination = db.query(Station).filter(
        Station.station_code == destination_code
    ).first()

    if not source or not destination:
        raise HTTPException(
            404,
            "Invalid station code"
        )

    # Two aliases of the same route table
    SourceStop = aliased(TrainRoute)
    DestinationStop = aliased(TrainRoute)

    matching_trains = db.query(
        Train,
        SourceStop,
        DestinationStop
    ).join(
        SourceStop,
        SourceStop.train_id == Train.id
    ).join(
        DestinationStop,
        DestinationStop.train_id == Train.id
    ).filter(
        SourceStop.station_id == source.id,
        DestinationStop.station_id == destination.id,
        SourceStop.stop_number < DestinationStop.stop_number,
        Train.journey_date <= journey_date
    ).order_by(
        Train.journey_date,
        SourceStop.departure_time
    ).all()

    results = []

    for train, source_stop, destination_stop in matching_trains:

        # Calculate actual boarding date
        boarding_date = train.journey_date + timedelta(
            days=source_stop.day_number - 1
        )

        if boarding_date != journey_date:
            continue

        arrival_date = train.journey_date + timedelta(
            days=destination_stop.day_number - 1
        )

        # Calculate journey distance
        distance = (
            destination_stop.distance_km
            - source_stop.distance_km
        )

        if distance <= 0:
            continue

        # Find coaches belonging to this train
        coaches_query = db.query(Coach).filter(
            Coach.train_id == train.id
        )

        if travel_class:
            coaches_query = coaches_query.filter(
                Coach.travel_class == travel_class
            )

        coaches = coaches_query.all()

        class_results = {}

        for coach in coaches:

            coach_class = coach.travel_class

            if (
                quota == "TATKAL"
                and not COACH_CONFIG[
                    coach_class
                ]["tatkal_allowed"]
            ):
                continue

            if coach_class not in class_results:

                fare = calculate_fare(
                    distance_km=distance,
                    travel_class=coach_class,
                    quota=quota,
                    is_superfast=train.is_superfast
                )

                class_results[coach_class] = {
                    "travel_class": coach_class,
                    "class_name": COACH_CONFIG[
                        coach_class
                    ]["name"],
                    "total_seats": 0,
                    "available_seats": 0,
                    "held_seats": 0,
                    "booked_seats": 0,
                    "fare": fare["total_fare"],
                    "currency": "INR"
                }

            seats = db.query(Seat).filter(
                Seat.coach_id == coach.id,
                Seat.train_id == train.id
            ).all()

            details = class_results[coach_class]

            details["total_seats"] += len(seats)

            available_seats = [
                seat for seat in seats
                if seat.status == "AVAILABLE"
            ]

            details["booked_seats"] += sum(
                1 for seat in seats
                if seat.status == "BOOKED"
            )

            # Batch-check temporary seat reservations
            if available_seats:

                keys = [
                    f"seat_hold:{seat.id}"
                    for seat in available_seats
                ]

                holds = valkey_client.mget(keys)

                for hold in holds:

                    if hold is not None:
                        details["held_seats"] += 1
                    else:
                        details["available_seats"] += 1

        if not class_results:
            continue

        for details in class_results.values():

            details["status"] = (
                "AVAILABLE"
                if details["available_seats"] > 0
                else "NOT_AVAILABLE"
            )

        results.append({
            "train_id": train.id,
            "train_number": train.train_number,
            "train_name": train.train_name,
            "is_superfast": train.is_superfast,
            "source_code": source.station_code,
            "source_name": source.station_name,
            "destination_code": destination.station_code,
            "destination_name": destination.station_name,
            "departure_date": str(boarding_date),
            "arrival_date": str(arrival_date),
            "departure_time": source_stop.departure_time,
            "arrival_time": destination_stop.arrival_time,
            "distance_km": distance,
            "quota": quota,
            "classes": list(class_results.values())
        })

    return {
        "source": source_code,
        "destination": destination_code,
        "journey_date": str(journey_date),
        "quota": quota,
        "total_trains": len(results),
        "trains": results
    }