from typing import List, Dict, Tuple
from src.engine import dice
from src.engine.character import Character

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
        self.enemies.append({"name": name, "stats": stats, "hp": stats.get("endurance", 10), "status": "Alive"})

    def resolve_enemy_attack(self, enemy_idx: int, target: Character) -> str:
        """
        Enemy attacks Target.
        Rolls Feat Die + Attribute Level vs Target Parry.
        """
        enemy = self.enemies[enemy_idx]
        if enemy["status"] != "Alive":
            return f"{enemy['name']} is dead and cannot attack."
            
        stats = enemy["stats"]
        att_level = stats.get("attribute_level", 2)
        damage = 3 # Default
        injury = 12 # Default
        
        # Determine Weapon stats if available
        if "weapons" in stats and stats["weapons"]:
            w = stats["weapons"][0]
            damage = w.get("damage", 3)
            injury = w.get("injury", 12)
            
        # Target Parry
        tn = target.parry
        
        # Roll
        # Enemy rolls: Feat Die + (Attribute Level) Success Dice?
        # Rules: Enemies roll d12 + d6s equal to Attribute Level? Or just d12 + bonus?
        # 2e: Enemies have "Combat Proficiency" or "Attribute Level".
        # Let's assume Attribute Level = Success Dice.
        
        result = dice.roll_pool(att_level, target_number=tn)
        
        details = f"{enemy['name']} attacks {target.name} (TN {tn}): {result['total']} "
        
        if "SUCCESS" in result["success_level"]:
            details += "HIT! "
            # Deal Damage
            # Armor Roll?
            # In 2e, Armor is rolled against Injury rating if the attack produces a Piercing Blow (10+ on Feat Die or Tengwar?)
            # Simplified: Just deal Endurance damage for now.
            target.endurance = max(0, target.endurance - damage)
            details += f"Deals {damage} damage."
            
            # Check Piercing Blow (Simplified: if Feat Die >= 10)
            feat_val = 10 # Placeholder, need to parse result['feat_die']
            # We need the numeric value from result. 
            # dice.roll_pool returns formatted string for feat_die.
            # Let's assume if result['tengwars'] > 0 or result['is_auto_success'] -> Piercing?
            # Let's keep it simple: Just damage for MVP.
        else:
            details += "MISS."
            
        return details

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
