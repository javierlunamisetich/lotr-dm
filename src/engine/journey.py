from typing import Dict, Tuple
import random
from src.engine import dice
from src.engine.character import Character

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

    def make_marching_test(self, guide: Character) -> Tuple[bool, str]:
        """
        Rolls Travel vs TN (based on Peril?).
        Failure adds Fatigue.
        Returns (Success, Details).
        """
        # TN = 12 + Peril Rating (Simplified)
        tn = 12 + self.peril_rating
        
        # Roll Travel (or Athletics if Travel not available?)
        # Guide uses Travel.
        skill_rank = guide.get_skill_rank("Travel")
        
        result = dice.roll_pool(skill_rank, guide.weary, target_number=tn)
        success = "SUCCESS" in result["success_level"]
        
        details = f"Marching Test (TN {tn}): {result['total']} ({result['success_level']})"
        
        if not success:
            # Add Fatigue
            fatigue_gain = 1
            if result["is_eye"]: fatigue_gain += 1
            guide.fatigue += fatigue_gain
            details += f" -> +{fatigue_gain} Fatigue"
        
        return success, details

    def generate_event(self) -> str:
        """Returns a random journey event."""
        events = [
            "Short Cut: The Guide finds a better path. Reduce Fatigue by 1.",
            "Hazard: A sudden storm. All make Athletics check or gain 2 Fatigue.",
            "Meeting: You encounter travelers on the road.",
            "Obstacle: The path is blocked. Make a Craft check to clear it.",
            "Omen: You see signs of the Enemy. Increase Shadow by 1."
        ]
        return random.choice(events)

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
