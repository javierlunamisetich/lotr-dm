from typing import Dict, List

class WorldState:
    def __init__(self):
        self.locations: Dict[str, dict] = {} # Name -> {visited: bool, notes: str}
        self.npcs: Dict[str, dict] = {} # Name -> {attitude: str, notes: str}
        self.rumors: List[str] = []

    def discover_location(self, name: str, notes: str = ""):
        if name not in self.locations:
            self.locations[name] = {"visited": True, "notes": notes}
        else:
            self.locations[name]["visited"] = True
            if notes:
                self.locations[name]["notes"] += f"; {notes}"

    def meet_npc(self, name: str, attitude: str = "Neutral", notes: str = ""):
        if name not in self.npcs:
            self.npcs[name] = {"attitude": attitude, "notes": notes}
        else:
            if attitude: self.npcs[name]["attitude"] = attitude
            if notes: self.npcs[name]["notes"] += f"; {notes}"

    def add_rumor(self, rumor: str):
        if rumor not in self.rumors:
            self.rumors.append(rumor)

    def to_dict(self) -> Dict:
        return {
            "locations": self.locations,
            "npcs": self.npcs,
            "rumors": self.rumors
        }

    @classmethod
    def from_dict(cls, data: Dict):
        world = cls()
        world.locations = data.get("locations", {})
        world.npcs = data.get("npcs", {})
        world.rumors = data.get("rumors", [])
        return world
