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
        """
        Combat Resolution (TOR 2e):
        - Dice Pool = Weapon Skill Rank (NOT Strength)
        - TN = 20 - Strength (Strength affects accuracy/difficulty)
        """
        # Find weapon skill
        weapon_skill_name = action.weapon if action.weapon else "Brawling"
        skill_rank = character.get_skill_rank(weapon_skill_name)
        
        # If no specific skill, check common combat skills
        if skill_rank == 0:
            for skill in ["Swords", "Axes", "Bows", "Spears"]:
                skill_rank = character.get_skill_rank(skill)
                if skill_rank > 0:
                    break
        
        # TN based on Strength
        tn = 20 - character.strength
        
        roll_result = dice.roll_pool(
            success_dice=skill_rank,
            weary=character.weary,
            target_number=tn
        )
        
        success = "SUCCESS" in roll_result["success_level"]
        details = f"Attacked {action.target} with {action.weapon}. Skill Rank {skill_rank}, TN {tn}."
        if success:
            details += f" Hit! ({roll_result['success_level']})"
        else:
            details += " Miss."
        
        return ResolutionResult("COMBAT", success, roll_result["success_level"], details, roll_result)

    def _resolve_social(self, action: ActionSocial, character: Character) -> ResolutionResult:
        """
        Social Resolution (TOR 2e):
        - Dice Pool = Social Skill Rank (Courtesy, Riddle, Song, etc.)
        - TN = 20 - Heart
        """
        skill_rank = character.get_skill_rank(action.approach)
        if skill_rank == 0:
            # Fallback to common social skills
            for skill in ["Courtesy", "Persuade", "Riddle", "Song", "Insight"]:
                skill_rank = character.get_skill_rank(skill)
                if skill_rank > 0:
                    break
        
        tn = 20 - character.heart
        roll_result = dice.roll_pool(skill_rank, weary=character.weary, target_number=tn)
        
        success = "SUCCESS" in roll_result["success_level"]
        details = f"Social ({action.approach}) with {action.target_npc}. Skill Rank {skill_rank}, TN {tn}."
        
        return ResolutionResult("SOCIAL", success, roll_result["success_level"], details, roll_result)

    def _resolve_travel(self, action: ActionTravel, character: Character) -> ResolutionResult:
        """
        Travel Resolution (TOR 2e):
        - Dice Pool = Travel Skill Rank
        - TN = 20 - Wits
        """
        skill_rank = character.get_skill_rank(action.role)
        if skill_rank == 0:
            skill_rank = character.get_skill_rank("Travel")
        
        tn = 20 - character.wits
        roll_result = dice.roll_pool(skill_rank, weary=character.weary, target_number=tn)
        
        success = "SUCCESS" in roll_result["success_level"]
        details = f"Travel to {action.destination} as {action.role}. Skill Rank {skill_rank}, TN {tn}."
        
        return ResolutionResult("TRAVEL", success, roll_result["success_level"], details, roll_result)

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
