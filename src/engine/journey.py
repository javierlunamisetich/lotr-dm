from typing import Dict

class JourneyState:
    def __init__(self):
        self.origin = ""
        self.destination = ""
        self.hexes_traveled = 0
        self.peril_rating = 1
        self.events = []

    def start_journey(self, origin: str, destination: str, peril: int = 1):
        self.origin = origin
        self.destination = destination
        self.hexes_traveled = 0
        self.peril_rating = peril
        self.events = []

    def add_event(self, description: str):
        self.events.append(description)

    def to_dict(self):
        return self.__dict__

    @classmethod
    def from_dict(cls, data):
        j = cls()
        j.origin = data.get("origin", "")
        j.destination = data.get("destination", "")
        j.hexes_traveled = data.get("hexes_traveled", 0)
        j.peril_rating = data.get("peril_rating", 1)
        j.events = data.get("events", [])
        return j

journey = JourneyState()
