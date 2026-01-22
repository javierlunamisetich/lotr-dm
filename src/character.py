from typing import List, Dict, Optional
import json

class Weapon:
    def __init__(self, name: str, damage: int, edge: int, injury: int, called_shot: str = ""):
        self.name = name
        self.damage = damage
        self.edge = edge
        self.injury = injury
        self.called_shot = called_shot

    def to_dict(self):
        return self.__dict__

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

class Character:
    def __init__(self, name: str, role: str = ""):
        self.name = name
        self.role = role # e.g. "Champion", "Treasure Hunter"
        
        # Attributes
        self.strength = 0
        self.heart = 0
        self.wits = 0
        
        # Status
        self.endurance = 20
        self.max_endurance = 20
        self.hope = 10
        self.max_hope = 10
        self.weary = False
        self.wounded = False
        
        # Gear
        self.weapons: List[Weapon] = []
        self.armor = 0
        self.shield = 0
        
        # Skills (Name -> Rank)
        self.skills: Dict[str, int] = {}

    def add_weapon(self, weapon: Weapon):
        self.weapons.append(weapon)

    def to_dict(self):
        return {
            "name": self.name,
            "role": self.role,
            "attributes": {"strength": self.strength, "heart": self.heart, "wits": self.wits},
            "status": {
                "endurance": self.endurance, "max_endurance": self.max_endurance,
                "hope": self.hope, "max_hope": self.max_hope,
                "weary": self.weary, "wounded": self.wounded
            },
            "weapons": [w.to_dict() for w in self.weapons],
            "skills": self.skills
        }

    @classmethod
    def from_dict(cls, data):
        char = cls(data["name"], data.get("role", ""))
        attrs = data.get("attributes", {})
        char.strength = attrs.get("strength", 0)
        char.heart = attrs.get("heart", 0)
        char.wits = attrs.get("wits", 0)
        
        status = data.get("status", {})
        char.endurance = status.get("endurance", 20)
        char.max_endurance = status.get("max_endurance", 20)
        char.hope = status.get("hope", 10)
        char.max_hope = status.get("max_hope", 10)
        char.weary = status.get("weary", False)
        char.wounded = status.get("wounded", False)
        
        char.weapons = [Weapon.from_dict(w) for w in data.get("weapons", [])]
        char.skills = data.get("skills", {})
        return char

class Party:
    def __init__(self):
        self.members: List[Character] = []
        self.fellowship_pool = 0

    def add_member(self, char: Character):
        self.members.append(char)

    def get_member(self, name: str) -> Optional[Character]:
        for char in self.members:
            if char.name.lower() == name.lower():
                return char
        return None

    def to_dict(self):
        return {
            "members": [c.to_dict() for c in self.members],
            "fellowship_pool": self.fellowship_pool
        }

    @classmethod
    def from_dict(cls, data):
        party = cls()
        party.members = [Character.from_dict(c) for c in data.get("members", [])]
        party.fellowship_pool = data.get("fellowship_pool", 0)
        return party

# Global instance
party = Party()
