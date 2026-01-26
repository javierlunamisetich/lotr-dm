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
    def __init__(self, name: str, culture: str = "", calling: str = ""):
        self.name = name
        self.culture = culture
        self.calling = calling
        
        # Attributes
        self.strength = 4
        self.heart = 4
        self.wits = 4
        
        # Derived
        self.parry = 12  # Base parry
        
        # Status
        self.endurance = 20
        self.max_endurance = 20
        self.hope = 10
        self.max_hope = 10
        self.shadow = 0
        self.shadow_scars = []
        self.wounded = False
        
        # Load & Fatigue
        self.load = 0
        self.fatigue = 0
        
        # Conditions
        self.inspired = False
        
        # Gear
        self.weapons: List[Weapon] = []
        self.armor = 0
        self.shield = 0
        
        # Skills (Name -> Rank)
        self.skills: Dict[str, int] = {}
        
    @property
    def weary(self) -> bool:
        """Character is Weary if current Endurance <= Total Load (Load + Fatigue)."""
        total_load = self.load + self.fatigue
        return self.endurance <= total_load

    def short_rest(self):
        """Recover Heart rating in Endurance."""
        recovery = self.heart
        self.endurance = min(self.max_endurance, self.endurance + recovery)
        
    def long_rest(self):
        """Recover full Endurance, reset Fatigue, recover Hope."""
        self.endurance = self.max_endurance
        self.fatigue = 0
        self.hope = min(self.max_hope, self.hope + 2)

    def add_weapon(self, weapon: Weapon):
        self.weapons.append(weapon)

    def get_skill_rank(self, skill_name: str) -> int:
        """Returns the rank of a skill (0-6). Case insensitive."""
        skill_name = skill_name.lower()
        for s, rank in self.skills.items():
            if s.lower() == skill_name:
                return rank
        return 0

    def to_dict(self):
        return {
            "name": self.name,
            "culture": self.culture,
            "calling": self.calling,
            "attributes": {"strength": self.strength, "heart": self.heart, "wits": self.wits},
            "status": {
                "endurance": self.endurance, "max_endurance": self.max_endurance,
                "hope": self.hope, "max_hope": self.max_hope,
                "shadow": self.shadow,
                "shadow_scars": self.shadow_scars,
                "load": self.load,
                "fatigue": self.fatigue,
                "wounded": self.wounded,
                "inspired": self.inspired
            },
            "weapons": [w.to_dict() for w in self.weapons],
            "skills": self.skills
        }

    @classmethod
    def from_dict(cls, data):
        char = cls(data["name"], data.get("culture", ""), data.get("calling", ""))
        
        attrs = data.get("attributes", {})
        char.strength = attrs.get("strength", 4)
        char.heart = attrs.get("heart", 4)
        char.wits = attrs.get("wits", 4)
        
        status = data.get("status", {})
        char.endurance = status.get("endurance", 20)
        char.max_endurance = status.get("max_endurance", 20)
        char.hope = status.get("hope", 10)
        char.max_hope = status.get("max_hope", 10)
        char.shadow = status.get("shadow", 0)
        char.shadow_scars = status.get("shadow_scars", [])
        char.load = status.get("load", 0)
        char.fatigue = status.get("fatigue", 0)
        char.wounded = status.get("wounded", False)
        char.inspired = status.get("inspired", False)
        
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
