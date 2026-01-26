from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Action:
    type: str
    description: str

@dataclass
class ActionCheck(Action):
    skill: str
    attribute: str # strength, heart, wits
    tn: int = 14
    modifiers: List[str] = field(default_factory=list) # weary, favoured, etc
    stakes: str = "" # "If you fail..."

@dataclass
class ActionSocial(Action):
    target_npc: str
    approach: str # courtesy, song, riddle
    goal: str

@dataclass
class ActionCombat(Action):
    target: str
    weapon: str
    stance: str

@dataclass
class ActionTravel(Action):
    destination: str
    role: str
