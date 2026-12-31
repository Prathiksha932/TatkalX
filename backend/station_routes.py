from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Station
from schemas import StationCreate


router = APIRouter(
    prefix="/stations",
    tags=["Station Management"]
)


@router.post("/", status_code=201)
def create_station(
    data: StationCreate,
    db: Session = Depends(get_db)
):
    station = Station(
        station_code=data.station_code.strip().upper(),
        station_name=data.station_name.strip(),
        city=data.city.strip(),
        state=data.state.strip()
    )

    db.add(station)

    try:
        db.commit()
        db.refresh(station)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Station code already exists"
        )

    return station


@router.get("/")
def get_stations(
    search: str = "",
    db: Session = Depends(get_db)
):
    query = db.query(Station)

    if search.strip():
        keyword = f"%{search.strip()}%"

        query = query.filter(
            Station.station_code.ilike(keyword)
            | Station.station_name.ilike(keyword)
            | Station.city.ilike(keyword)
        )

    return query.order_by(
        Station.station_name
    ).all()