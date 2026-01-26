from typing import Dict
from src.engine.journal import Journal
from src.engine.world import WorldState
from src.engine.character import party, Party

class GameState:
    def __init__(self):
        self.journey_roles = {
            "Guía": "",
            "Explorador": "",
            "Cazador": "",
            "Vigía": ""
        }
        self.combat_stances = {
            "Vanguardia": [],
            "Abierta": [],
            "Defensiva": [],
            "Retaguardia": []
        }
        self.resources = {
            "Esperanza": 0,
            "Sombra": 0
        }
        self.phase = "Aventura"
        self.notes = []
        self.quests = []
        
        # Persistence (Block C)
        self.journal = Journal()
        self.world = WorldState()
        
        # Party reference
        self.party = party

    def toggle_phase(self):
        if self.phase == "Aventura":
            self.phase = "Comunidad"
        else:
            self.phase = "Aventura"
        return self.phase

    def update_role(self, role: str, character: str):
        if role in self.journey_roles:
            self.journey_roles[role] = character

    def add_combatant(self, stance: str, name: str):
        if stance in self.combat_stances:
            self.combat_stances[stance].append(name)

    def clear_combat(self):
        for stance in self.combat_stances:
            self.combat_stances[stance] = []

    def update_quest(self, name: str, status: str):
        """Updates or adds a quest."""
        for q in self.quests:
            if q['name'] == name:
                q['status'] = status
                return
        self.quests.append({"name": name, "status": status})

    def to_dict(self) -> Dict:
        return {
            "phase": self.phase,
            "journey": self.journey_roles,
            "combat": self.combat_stances,
            "resources": self.resources,
            "notes": self.notes,
            "quests": self.quests,
            "journal": self.journal.to_dict(),
            "world": self.world.to_dict(),
            "party": self.party.to_dict()
        }
    
    def load_dict(self, data: Dict):
        self.phase = data.get("phase", "Aventura")
        self.journey_roles = data.get("journey", self.journey_roles)
        self.combat_stances = data.get("combat", self.combat_stances)
        self.resources = data.get("resources", self.resources)
        self.notes = data.get("notes", self.notes)
        self.quests = data.get("quests", self.quests)
        
        if "journal" in data:
            self.journal = Journal.from_dict(data["journal"])
        if "world" in data:
            self.world = WorldState.from_dict(data["world"])
        if "party" in data:
            self.party = Party.from_dict(data["party"])

# Global instance
state = GameState()
