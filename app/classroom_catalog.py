TITLE = "КОМПЬЮТЕРНЫЕ КЛАССЫ 1173"

BUILDINGS = [
    {"name": "КОРПУС УК1", "rooms": ["101", "104", "211", "302", "311"]},
    {"name": "КОРПУС УК2", "rooms": []},
    {"name": "КОРПУС УК3", "rooms": ["111", "104", "302", "345"]},
    {"name": "КОРПУС УК4", "rooms": ["110"]},
    {"name": "КОРПУС УК5", "rooms": ["107", "104", "211", "302"]},
    {"name": "КОРПУС УК6", "rooms": ["102"]},
]

ROOM_NUMBERS = frozenset(room for building in BUILDINGS for room in building["rooms"])
