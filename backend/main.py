from fastapi import FastAPI
from sqlalchemy import text
from database import engine
from valkey_client import valkey_client
from database import Base
import models
from train_routes import router as train_router
from booking_routes import router as booking_router
from reservation_routes import router as reservation_router
from payment_routes import router as payment_router
from station_routes import router as station_router
from route_routes import router as route_router
from coach_routes import router as coach_router
from fare_routes import router as fare_router
from search_routes import router as search_router

#Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="TatkalX",
    description="High-Concurrency Railway Ticket Booking System",
    version="1.0.0"
)

app.include_router(train_router)
app.include_router(booking_router)
app.include_router(reservation_router)
app.include_router(payment_router)
app.include_router(station_router)
app.include_router(route_router)
app.include_router(coach_router)
app.include_router(fare_router)
app.include_router(search_router)
@app.get("/")
def home():
    return {
        "message": "Welcome to TatkalX"
    }


@app.get("/health")
def health_check():

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        postgres_status = "Connected"

    except Exception as e:
        postgres_status = str(e)

    try:
        valkey_client.ping()
        valkey_status = "Connected"

    except Exception as e:
        valkey_status = str(e)

    return {
        "PostgreSQL": postgres_status,
        "Valkey": valkey_status
    }