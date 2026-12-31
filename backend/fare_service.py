from fastapi import HTTPException

from models import Train, Station, TrainRoute, Coach
from fare_calculator import calculate_fare


def get_journey_fare(
    db,
    train_id,
    source_code,
    destination_code,
    travel_class,
    quota
):

    train = db.get(Train, train_id)

    if not train:
        raise HTTPException(
            404, "Train not found"
        )

    source = db.query(Station).filter(
        Station.station_code ==
        source_code.strip().upper()
    ).first()

    destination = db.query(Station).filter(
        Station.station_code ==
        destination_code.strip().upper()
    ).first()

    if not source or not destination:
        raise HTTPException(
            404, "Invalid station code"
        )

    source_stop = db.query(TrainRoute).filter(
        TrainRoute.train_id == train_id,
        TrainRoute.station_id == source.id
    ).first()

    destination_stop = db.query(TrainRoute).filter(
        TrainRoute.train_id == train_id,
        TrainRoute.station_id == destination.id
    ).first()

    if not source_stop or not destination_stop:
        raise HTTPException(
            400,
            "Train does not serve selected stations"
        )

    if source_stop.stop_number >= destination_stop.stop_number:
        raise HTTPException(
            400, "Invalid journey direction"
        )

    coach = db.query(Coach).filter(
        Coach.train_id == train_id,
        Coach.travel_class == travel_class
    ).first()

    if not coach:
        raise HTTPException(
            400,
            "Selected class is unavailable on this train"
        )

    distance = (
        destination_stop.distance_km
        - source_stop.distance_km
    )

    try:

        fare = calculate_fare(
            distance_km=distance,
            travel_class=travel_class,
            quota=quota,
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
        "journey_date": str(train.journey_date),
        "source_code": source.station_code,
        "destination_code": destination.station_code,
        "source": source.station_name,
        "destination": destination.station_name,
        "source_stop": source_stop.stop_number,
        "destination_stop": destination_stop.stop_number,
        **fare
    }