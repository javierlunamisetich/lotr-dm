from typing import List, Dict

class CombatState:
    def __init__(self):
        self.round = 0
        self.volleys = 0
        self.enemies = []
        self.engagements = {} # Hero -> [Enemies]

    def start_combat(self):
        self.round = 1
        self.volleys = 0
        self.enemies = []
        self.engagements = {}

    def next_round(self):
        self.round += 1

    def add_enemy(self, name: str, stats: Dict):
        self.enemies.append({"name": name, "stats": stats, "hp": stats.get("endurance", 10)})

    def to_dict(self):
        return self.__dict__

    @classmethod
    def from_dict(cls, data):
        c = cls()
        c.round = data.get("round", 0)
        c.volleys = data.get("volleys", 0)
        c.enemies = data.get("enemies", [])
        c.engagements = data.get("engagements", {})
        return c

combat = CombatState()
