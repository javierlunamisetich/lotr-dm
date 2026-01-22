from typing import Dict, List, Optional
import json

class GameState:
    def __init__(self):
        self.journey_roles = {
            "Guide": "",
            "Scout": "",
            "Huntsman": "",
            "Lookout": ""
        }
        self.combat_stances = {
            "Forward": [],
            "Open": [],
            "Defensive": [],
            "Rearward": []
        }
        self.resources = {
            "Hope": 0,
            "Shadow": 0
        }
        self.notes = []

    def update_role(self, role: str, character: str):
        if role in self.journey_roles:
            self.journey_roles[role] = character

    def add_combatant(self, stance: str, name: str):
        if stance in self.combat_stances:
            self.combat_stances[stance].append(name)

    def clear_combat(self):
        for stance in self.combat_stances:
            self.combat_stances[stance] = []

    def to_dict(self) -> Dict:
        return {
            "journey": self.journey_roles,
            "combat": self.combat_stances,
            "resources": self.resources,
            "notes": self.notes
        }
    
    def load_dict(self, data: Dict):
        self.journey_roles = data.get("journey", self.journey_roles)
        self.combat_stances = data.get("combat", self.combat_stances)
        self.resources = data.get("resources", self.resources)
        self.notes = data.get("notes", self.notes)

# Global instance
state = GameState()
