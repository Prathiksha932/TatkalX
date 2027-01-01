from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import FareRequest
from fare_service import get_journey_fare


router = APIRouter(
    prefix="/fares",
    tags=["Fare Calculation"]
)


@router.post("/calculate")
def calculate_ticket_fare(
    request: FareRequest,
    db: Session = Depends(get_db)
):
    return get_journey_fare(
        db=db,
        train_id=request.train_id,
        source_code=request.source_code,
        destination_code=request.destination_code,
        travel_class=request.travel_class,
        quota="TATKAL"
    )