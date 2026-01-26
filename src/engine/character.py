from typing import List, Dict, Optional
import json

# TOR 2e Culture Data
CULTURES = {
    "Bardo": {
        "base_endurance": 20, 
        "base_hope": 8,
        "attribute_sets": [
            {"strength": 7, "heart": 2, "wits": 5, "label": "Guerrero (7/2/5)"},
            {"strength": 6, "heart": 3, "wits": 5, "label": "Equilibrado (6/3/5)"},
            {"strength": 5, "heart": 4, "wits": 5, "label": "Carismático (5/4/5)"},
        ],
        "skills": {"Cantar": 1, "Viajar": 2, "Percepción": 2}
    },
    "Enano de Durin": {
        "base_endurance": 22, 
        "base_hope": 8,
        "attribute_sets": [
            {"strength": 7, "heart": 5, "wits": 2, "label": "Herrero (7/5/2)"},
            {"strength": 6, "heart": 4, "wits": 4, "label": "Equilibrado (6/4/4)"},
            {"strength": 5, "heart": 6, "wits": 3, "label": "Venerable (5/6/3)"},
        ],
        "skills": {"Oficio": 3, "Explorar": 2, "Guerrear": 1}
    },
    "Elfo de Lindon": {
        "base_endurance": 18, 
        "base_hope": 10,
        "attribute_sets": [
            {"strength": 5, "heart": 3, "wits": 6, "label": "Erudito (5/3/6)"},
            {"strength": 4, "heart": 4, "wits": 6, "label": "Equilibrado (4/4/6)"},
            {"strength": 3, "heart": 5, "wits": 6, "label": "Bardo Élfico (3/5/6)"},
        ],
        "skills": {"Saber": 3, "Cantar": 2, "Percepción": 2}
    },
    "Hobbit de la Comarca": {
        "base_endurance": 18, 
        "base_hope": 10,
        "attribute_sets": [
            {"strength": 2, "heart": 6, "wits": 6, "label": "Gentilhobbit (2/6/6)"},
            {"strength": 3, "heart": 5, "wits": 6, "label": "Equilibrado (3/5/6)"},
            {"strength": 4, "heart": 4, "wits": 6, "label": "Tuk (4/4/6)"},
        ],
        "skills": {"Cortesía": 2, "Sigilo": 3, "Enigmas": 1}
    },
    "Hombre de Bree": {
        "base_endurance": 20, 
        "base_hope": 8,
        "attribute_sets": [
            {"strength": 5, "heart": 5, "wits": 4, "label": "Posadero (5/5/4)"},
            {"strength": 6, "heart": 4, "wits": 4, "label": "Granjero (6/4/4)"},
            {"strength": 4, "heart": 6, "wits": 4, "label": "Comerciante (4/6/4)"},
        ],
        "skills": {"Cortesía": 2, "Oficio": 2, "Percepción": 1}
    },
    "Montaraz del Norte": {
        "base_endurance": 20, 
        "base_hope": 8,
        "attribute_sets": [
            {"strength": 6, "heart": 3, "wits": 5, "label": "Cazador (6/3/5)"},
            {"strength": 5, "heart": 4, "wits": 5, "label": "Equilibrado (5/4/5)"},
            {"strength": 4, "heart": 5, "wits": 5, "label": "Curador (4/5/5)"},
        ],
        "skills": {"Explorar": 2, "Rastrear": 3, "Curar": 1}
    },
}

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
        
        # Attributes (Default 4, should be set via attribute sets)
        self._strength = 4
        self._heart = 4
        self._wits = 4
        
        # Derived stats are computed via properties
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
        
        # Current values (can be damaged)
        self._current_endurance: Optional[int] = None
        self._current_hope: Optional[int] = None
    
    # --- Attribute Properties ---
    @property
    def strength(self) -> int:
        return self._strength
    
    @strength.setter
    def strength(self, value: int):
        self._strength = value
        # Recalculate if needed
        
    @property
    def heart(self) -> int:
        return self._heart
    
    @heart.setter
    def heart(self, value: int):
        self._heart = value
        
    @property
    def wits(self) -> int:
        return self._wits
    
    @wits.setter
    def wits(self, value: int):
        self._wits = value

    # --- Derived Stats ---
    @property
    def max_endurance(self) -> int:
        """Endurance = Culture Base + Strength"""
        base = CULTURES.get(self.culture, {"base_endurance": 20})["base_endurance"]
        return base + self._strength
    
    @property
    def endurance(self) -> int:
        if self._current_endurance is None:
            return self.max_endurance
        return self._current_endurance
    
    @endurance.setter
    def endurance(self, value: int):
        self._current_endurance = value
    
    @property
    def max_hope(self) -> int:
        """Hope = Culture Base + Heart"""
        base = CULTURES.get(self.culture, {"base_hope": 8})["base_hope"]
        return base + self._heart
    
    @property
    def hope(self) -> int:
        if self._current_hope is None:
            return self.max_hope
        return self._current_hope
    
    @hope.setter
    def hope(self, value: int):
        self._current_hope = value
    
    @property
    def parry(self) -> int:
        """Parry = Wits + Shield Bonus"""
        return self._wits + self.shield
        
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
