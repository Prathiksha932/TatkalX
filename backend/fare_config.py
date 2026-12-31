from decimal import Decimal


FARE_CONFIG = {

    "1A": {
        "rate_per_km": Decimal("2.50"),
        "minimum_fare": 300,
        "reservation_charge": 60,
        "superfast_charge": 75,
        "tatkal_rate": Decimal("0"),
        "tatkal_min": 0,
        "tatkal_max": 0,
        "gst_rate": Decimal("0.05")
    },

    "2A": {
        "rate_per_km": Decimal("1.80"),
        "minimum_fare": 200,
        "reservation_charge": 50,
        "superfast_charge": 45,
        "tatkal_rate": Decimal("0.30"),
        "tatkal_min": 400,
        "tatkal_max": 500,
        "gst_rate": Decimal("0.05")
    },

    "3A": {
        "rate_per_km": Decimal("1.20"),
        "minimum_fare": 150,
        "reservation_charge": 40,
        "superfast_charge": 45,
        "tatkal_rate": Decimal("0.30"),
        "tatkal_min": 300,
        "tatkal_max": 400,
        "gst_rate": Decimal("0.05")
    },

    "3E": {
        "rate_per_km": Decimal("1.00"),
        "minimum_fare": 120,
        "reservation_charge": 40,
        "superfast_charge": 45,
        "tatkal_rate": Decimal("0.30"),
        "tatkal_min": 300,
        "tatkal_max": 400,
        "gst_rate": Decimal("0.05")
    },

    "SL": {
        "rate_per_km": Decimal("0.50"),
        "minimum_fare": 50,
        "reservation_charge": 20,
        "superfast_charge": 30,
        "tatkal_rate": Decimal("0.30"),
        "tatkal_min": 100,
        "tatkal_max": 200,
        "gst_rate": Decimal("0")
    },

    "CC": {
        "rate_per_km": Decimal("1.10"),
        "minimum_fare": 100,
        "reservation_charge": 40,
        "superfast_charge": 45,
        "tatkal_rate": Decimal("0.30"),
        "tatkal_min": 125,
        "tatkal_max": 225,
        "gst_rate": Decimal("0.05")
    },

    "2S": {
        "rate_per_km": Decimal("0.35"),
        "minimum_fare": 30,
        "reservation_charge": 15,
        "superfast_charge": 15,
        "tatkal_rate": Decimal("0.10"),
        "tatkal_min": 10,
        "tatkal_max": 15,
        "gst_rate": Decimal("0")
    }
}