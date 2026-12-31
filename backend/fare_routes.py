from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import FareRequest
from fare_service import get_journey_fare


router = APIRouter(
    prefix="/fares",
    tags=["Fare Management"]
)


@router.post("/calculate")
def get_fare(
    data: FareRequest,
    db: Session = Depends(get_db)
):

    return get_journey_fare(
        db=db,
        train_id=data.train_id,
        source_code=data.source_code,
        destination_code=data.destination_code,
        travel_class=data.travel_class,
        quota=data.quota
    )