SLEEPER_PATTERN = [
    "LOWER", "MIDDLE", "UPPER",
    "LOWER", "MIDDLE", "UPPER",
    "SIDE_LOWER", "SIDE_UPPER"
]

COACH_CONFIG = {
    "1A": {
        "name": "First AC",
        "prefix": "H",
        "capacity": 24,
        "tatkal_allowed": False,
        "pattern": ["LOWER", "UPPER"]
    },

    "2A": {
        "name": "AC Two Tier",
        "prefix": "A",
        "capacity": 46,
        "tatkal_allowed": True,
        "pattern": [
            "LOWER", "UPPER",
            "LOWER", "UPPER",
            "SIDE_LOWER", "SIDE_UPPER"
        ]
    },

    "3A": {
        "name": "AC Three Tier",
        "prefix": "B",
        "capacity": 64,
        "tatkal_allowed": True,
        "pattern": SLEEPER_PATTERN
    },

    "3E": {
        "name": "AC Three Tier Economy",
        "prefix": "M",
        "capacity": 83,
        "tatkal_allowed": True,
        "pattern": SLEEPER_PATTERN
    },

    "SL": {
        "name": "Sleeper",
        "prefix": "S",
        "capacity": 72,
        "tatkal_allowed": True,
        "pattern": SLEEPER_PATTERN
    },

    "CC": {
        "name": "AC Chair Car",
        "prefix": "C",
        "capacity": 78,
        "tatkal_allowed": True,
        "pattern": [
            "WINDOW", "MIDDLE", "AISLE",
            "AISLE", "WINDOW"
        ]
    },

    "2S": {
        "name": "Second Sitting",
        "prefix": "D",
        "capacity": 108,
        "tatkal_allowed": True,
        "pattern": [
            "WINDOW", "MIDDLE", "AISLE",
            "AISLE", "MIDDLE", "WINDOW"
        ]
    }
}


def get_berth_type(travel_class, seat_number):

    pattern = COACH_CONFIG[travel_class]["pattern"]

    return pattern[
        (seat_number - 1) % len(pattern)
    ]


def get_first_ac_compartment(seat_number):

    compartments = [
        ("A", "CABIN", 4),
        ("B", "CABIN", 4),
        ("C", "CABIN", 4),
        ("D", "CABIN", 4),
        ("E", "CABIN", 4),
        ("F", "COUPE", 2),
        ("G", "COUPE", 2)
    ]

    current = 0

    for name, compartment_type, capacity in compartments:

        current += capacity

        if seat_number <= current:
            return name, compartment_type

    return None, None