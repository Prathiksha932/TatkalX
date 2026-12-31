from decimal import Decimal, ROUND_HALF_UP

from fare_config import FARE_CONFIG
from coach_config import COACH_CONFIG


def round_money(amount):

    return int(
        Decimal(amount).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP
        )
    )


def calculate_fare(
    distance_km,
    travel_class,
    quota="GENERAL",
    is_superfast=False
):

    if distance_km <= 0:
        raise ValueError(
            "Journey distance must be positive"
        )

    if travel_class not in FARE_CONFIG:
        raise ValueError(
            "Invalid travel class"
        )

    if quota not in ("GENERAL", "TATKAL"):
        raise ValueError(
            "Invalid booking quota"
        )

    if (
        quota == "TATKAL"
        and not COACH_CONFIG[
            travel_class
        ]["tatkal_allowed"]
    ):
        raise ValueError(
            "Tatkal booking is not available "
            "for this travel class"
        )

    config = FARE_CONFIG[travel_class]

    base_fare = max(
        config["minimum_fare"],
        round_money(
            Decimal(distance_km)
            * config["rate_per_km"]
        )
    )

    reservation_charge = config[
        "reservation_charge"
    ]

    superfast_charge = (
        config["superfast_charge"]
        if is_superfast else 0
    )

    tatkal_charge = 0

    if quota == "TATKAL":

        calculated_charge = round_money(
            Decimal(base_fare)
            * config["tatkal_rate"]
        )

        tatkal_charge = min(
            config["tatkal_max"],
            max(
                config["tatkal_min"],
                calculated_charge
            )
        )

    subtotal = (
        base_fare
        + reservation_charge
        + superfast_charge
        + tatkal_charge
    )

    gst = round_money(
        Decimal(subtotal)
        * config["gst_rate"]
    )

    total_fare = subtotal + gst

    return {
        "distance_km": distance_km,
        "travel_class": travel_class,
        "quota": quota,
        "base_fare": base_fare,
        "reservation_charge": reservation_charge,
        "superfast_charge": superfast_charge,
        "tatkal_charge": tatkal_charge,
        "gst": gst,
        "total_fare": total_fare,
        "currency": "INR"
    }