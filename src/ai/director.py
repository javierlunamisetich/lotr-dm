import re
from typing import List, Tuple, Dict

import json
import os
from src.engine.combat import combat
from src.engine.state import state

# Relative path for portability
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class Director:
    def __init__(self):
        self.triggers = []
        self.bestiary = {}
        self.load_bestiary()

    def load_bestiary(self):
        path = os.path.join(BASE_DIR, "assets", "bestiary.json")
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    self.bestiary = json.load(f)
            except Exception as e:
                print(f"Error loading bestiary: {e}")

    def parse_response(self, text: str) -> Tuple[str, List[Dict]]:
        """
        Parses the AI response for hidden triggers.
        Returns:
            - Cleaned text (without triggers)
            - List of found triggers (dicts)
        """
        triggers = []
        
        # Regex for [COMBAT_START: Enemy Name]
        combat_pattern = r"\[COMBAT_START:\s*(.*?)\]"
        for match in re.finditer(combat_pattern, text):
            enemy_name = match.group(1).strip()
            triggers.append({"type": "COMBAT_START", "data": enemy_name})
            
        # Regex for [EVENT: Event Name]
        event_pattern = r"\[EVENT:\s*(.*?)\]"
        for match in re.finditer(event_pattern, text):
            event_name = match.group(1).strip()
            triggers.append({"type": "EVENT", "data": event_name})

        # Regex for [QUEST_UPDATE: Name | Status]
        quest_pattern = r"\[QUEST_UPDATE:\s*(.*?)\s*\|\s*(.*?)\]"
        for match in re.finditer(quest_pattern, text):
            quest_name = match.group(1).strip()
            status = match.group(2).strip()
            triggers.append({"type": "QUEST_UPDATE", "data": {"name": quest_name, "status": status}})

        # Remove triggers from text for display
        clean_text = re.sub(combat_pattern, "", text)
        clean_text = re.sub(event_pattern, "", clean_text)
        clean_text = re.sub(quest_pattern, "", clean_text)
        
        return clean_text.strip(), triggers

    def handle_triggers(self, triggers: List[Dict], ui_callback=None):
        """
        Processes the triggers.
        ui_callback: Optional function to print system messages.
        """
        for trigger in triggers:
            if trigger["type"] == "COMBAT_START":
                enemy_name = trigger["data"]
                
                # Look up in bestiary
                enemy_stats = self.bestiary.get(enemy_name)
                
                if not enemy_stats:
                    # Try partial match
                    for key in self.bestiary:
                        if key.lower() in enemy_name.lower() or enemy_name.lower() in key.lower():
                            enemy_stats = self.bestiary[key]
                            enemy_name = key # Use canonical name
                            break
                
                if enemy_stats:
                    combat.add_enemy(enemy_name, enemy_stats)
                    if ui_callback:
                        ui_callback(f"¡COMBATE! Se ha añadido {enemy_name} (Endurance: {enemy_stats.get('endurance')})")
                else:
                    # Fallback for unknown enemies
                    combat.add_enemy(enemy_name, {"endurance": 10}) # Default
                    if ui_callback:
                        ui_callback(f"¡ALERTA! Se inicia un combate contra: {enemy_name} (Stats desconocidos)")
                
                # Start combat state if not active
                if combat.round == 0:
                    combat.start_combat()
                
            elif trigger["type"] == "EVENT":
                event_name = trigger["data"]
                if ui_callback:
                    ui_callback(f"Evento disparado: {event_name}")

            elif trigger["type"] == "QUEST_UPDATE":
                q_data = trigger["data"]
                state.update_quest(q_data["name"], q_data["status"])
                if ui_callback:
                    ui_callback(f"Misión Actualizada: {q_data['name']} -> {q_data['status']}")

# Global instance
director = Director()
