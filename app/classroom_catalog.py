TITLE = "КОМПЬЮТЕРНЫЕ КЛАССЫ 1173"

BUILDINGS = [
    {"number": 1, "name": "КОРПУС УК1", "rooms": [101, 104, 211, 302, 311]},
    {"number": 2, "name": "КОРПУС УК2", "rooms": []},
    {"number": 3, "name": "КОРПУС УК3", "rooms": [111, 104, 302, 345]},
    {"number": 4, "name": "КОРПУС УК4", "rooms": [110]},
    {"number": 5, "name": "КОРПУС УК5", "rooms": [107, 104, 211, 302]},
    {"number": 6, "name": "КОРПУС УК6", "rooms": [102]},
]

ROOMS_BY_BUILDING = {
    building["number"]: frozenset(building["rooms"]) for building in BUILDINGS
}

CLASSROOMS = frozenset(
    (building["number"], room)
    for building in BUILDINGS
    for room in building["rooms"]
)
