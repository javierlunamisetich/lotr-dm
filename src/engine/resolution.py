from typing import Dict, Any, Optional
from dataclasses import dataclass
from src.engine.actions import Action, ActionCheck, ActionCombat, ActionSocial, ActionTravel
from src.engine.character import Character
from src.engine import dice

@dataclass
class ResolutionResult:
    action_type: str
    success: bool
    success_level: str # FAILURE, SUCCESS, GREAT, EXTRAORDINARY
    details: str
    roll_data: Dict[str, Any]

class Resolver:
    def resolve(self, action: Action, character: Character) -> ResolutionResult:
        if isinstance(action, ActionCheck):
            return self._resolve_check(action, character)
        elif isinstance(action, ActionCombat):
            return self._resolve_combat(action, character)
        elif isinstance(action, ActionSocial):
            return self._resolve_social(action, character)
        elif isinstance(action, ActionTravel):
            return self._resolve_travel(action, character)
        else:
            return ResolutionResult("UNKNOWN", False, "NONE", "Unknown action type", {})

    def _resolve_check(self, action: ActionCheck, character: Character) -> ResolutionResult:
        # 1. Determine Dice Pool
        # Attribute (Feat Die) is always 1, but we need to check Favoured status based on Attribute?
        # Actually, Attribute determines the TN usually, or adds to damage.
        # Skill determines Success Dice.
        
        skill_rank = character.get_skill_rank(action.skill)
        
        # 2. Determine TN
        # Default 14, or modified by Attribute? 
        # In TOR 2e, TN is 20 - Attribute Score.
        # Let's try to calculate it if attribute is provided.
        tn = action.tn
        if action.attribute:
            attr_val = getattr(character, action.attribute.lower(), 0)
            if attr_val > 0:
                tn = 20 - attr_val
        
        # 3. Roll
        is_weary = character.weary or "weary" in action.modifiers
        is_favoured = "favoured" in action.modifiers
        
        # Inspiration adds 1d (or 2d? Rules say 1d usually, user said 2d. Sticking to user request: 2d)
        if character.inspired:
            skill_rank += 2
        
        roll_result = dice.roll_pool(
            success_dice=skill_rank,
            weary=is_weary,
            target_number=tn,
            favoured=is_favoured
        )
        
        success = "SUCCESS" in roll_result["success_level"]
        
        details = f"Rolled {action.skill} (Rank {skill_rank}) against TN {tn}."
        if success:
            details += f" Success! ({roll_result['success_level']})"
        else:
            details += " Failure."
            
        # Add TN to roll data for UI to check Hope eligibility
        roll_result["target_number"] = tn
            
        return ResolutionResult(
            action_type="CHECK",
            success=success,
            success_level=roll_result["success_level"],
            details=details,
            roll_data=roll_result
        )

    def _resolve_combat(self, action: ActionCombat, character: Character) -> ResolutionResult:
        # Simplified Combat Resolution
        # 1. Find Weapon Skill
        weapon = None
        for w in character.weapons:
            if w.name.lower() == action.weapon.lower():
                weapon = w
                break
        
        if not weapon:
            # Fallback to first weapon or brawling
            weapon_name = action.weapon if action.weapon else "Brawling"
            skill_rank = character.get_skill_rank(weapon_name) # Might be 0
        else:
            skill_rank = character.get_skill_rank(weapon.name) # Or category like Swords?
            # For simplicity, assume skill name matches weapon name or category
            # Let's assume the character has a skill map.
            pass
            
        # For now, use Strength for TN
        tn = 20 - character.strength
        
        roll_result = dice.roll_pool(
            success_dice=character.strength, # Placeholder: usually Skill Rank
            weary=character.weary,
            target_number=tn
        )
        
        success = "SUCCESS" in roll_result["success_level"]
        details = f"Attacked {action.target} with {action.weapon}."
        
        return ResolutionResult("COMBAT", success, roll_result["success_level"], details, roll_result)

    def _resolve_social(self, action: ActionSocial, character: Character) -> ResolutionResult:
        # Use Heart for TN
        tn = 20 - character.heart
        # Use 2 dice default for now
        roll_result = dice.roll_pool(2, weary=character.weary, target_number=tn)
        return ResolutionResult("SOCIAL", "SUCCESS" in roll_result["success_level"], roll_result["success_level"], f"Social interaction with {action.target}", roll_result)

    def _resolve_travel(self, action: ActionTravel, character: Character) -> ResolutionResult:
        # Use Wits for TN
        tn = 20 - character.wits
        roll_result = dice.roll_pool(2, weary=character.weary, target_number=tn)
        return ResolutionResult("TRAVEL", "SUCCESS" in roll_result["success_level"], roll_result["success_level"], f"Traveling to {action.destination}", roll_result)

    def resolve_protection(self, character: Character, injury_rating: int) -> ResolutionResult:
        """
        Rolls Armor (d6s) vs Injury Rating.
        """
        # Armor dice = Armor value
        armor_dice = character.armor
        # Add Headgear? (Not implemented yet)
        
        # TN = Injury Rating
        
        roll_result = dice.roll_pool(armor_dice, weary=character.weary, target_number=injury_rating)
        
        success = "SUCCESS" in roll_result["success_level"]
        details = f"Protection Roll ({armor_dice}d) vs Injury {injury_rating}."
        if success:
            details += " Saved! (No Wound)"
        else:
            details += " Failed! (Wounded)"
            character.wounded = True
            
        return ResolutionResult("PROTECTION", success, roll_result["success_level"], details, roll_result)

# Global instance
resolver = Resolver()
