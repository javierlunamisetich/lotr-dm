import random
from typing import List, Tuple, Dict

def roll_feat_die(weary: bool = False) -> Tuple[int, str]:
    """
    Rolls the Feat Die (d12).
    Returns a tuple of (numeric_value, display_symbol).
    
    1-10: Face value
    11: Eye of Sauron (0 value, usually failure)
    12: Gandalf Rune (Automatic Success)
    """
    roll = random.randint(1, 12)
    
    if roll == 11:
        return 0, "[red]👁️[/red]" # Eye of Sauron
    elif roll == 12:
        return 12, "[cyan]ᚠ[/cyan]" # Gandalf Rune
    else:
        return roll, str(roll)

def roll_success_die(weary: bool = False) -> Tuple[int, str]:
    """
    Rolls a Success Die (d6).
    Returns a tuple of (numeric_value, display_symbol).
    
    1-3: 0 if Weary, Face value otherwise
    4-5: Face value
    6: Tengwar (Success + potential special effect)
    """
    roll = random.randint(1, 6)
    
    display = str(roll)
    value = roll
    
    if roll == 6:
        display = "[bold green]6t[/bold green]" # Tengwar
    elif roll <= 3 and weary:
        display = f"[dim strike]{roll}[/dim strike]"
        value = 0
        
    return value, display

def roll_pool(success_dice: int, weary: bool = False, target_number: int = None, favoured: bool = False, ill_favoured: bool = False) -> Dict:
    """
    Rolls a pool of dice: 1 Feat Die + N Success Dice.
    If target_number is provided, calculates success level.
    """
    # Handle Favoured/Ill-favoured
    if favoured and not ill_favoured:
        val1, str1 = roll_feat_die(weary)
        val2, str2 = roll_feat_die(weary)
        # Max logic: 12 is best, 0 (Eye) is worst?
        # Actually in TOR, Favoured means roll 2 Feat dice and keep best.
        # Best is usually higher number, but runes have special meaning.
        # We'll assume numeric value comparison, where 12 (Gandalf) > 11 > ... > 1 > 0 (Eye).
        if val1 >= val2:
            feat_val, feat_str = val1, str1
        else:
            feat_val, feat_str = val2, str2
    elif ill_favoured and not favoured:
        val1, str1 = roll_feat_die(weary)
        val2, str2 = roll_feat_die(weary)
        # Keep worst
        if val1 <= val2:
            feat_val, feat_str = val1, str1
        else:
            feat_val, feat_str = val2, str2
    else:
        feat_val, feat_str = roll_feat_die(weary)
    
    success_results = []
    total_score = feat_val
    tengwars = 0
    
    # If Gandalf rune, it's usually an auto-success
    is_auto_success = (feat_val == 12)
    is_eye = (feat_val == 0)
    
    for _ in range(success_dice):
        val, sym = roll_success_die(weary)
        success_results.append(sym)
        total_score += val
        if "6t" in sym:
            tengwars += 1
            
    result = {
        "feat_die": feat_str,
        "success_dice": success_results,
        "total": total_score,
        "tengwars": tengwars,
        "is_auto_success": is_auto_success,
        "is_eye": is_eye,
        "success_level": "NONE",
        "favoured": favoured,
        "ill_favoured": ill_favoured
    }
    
    if target_number is not None:
        if is_auto_success:
            result["success_level"] = "SUCCESS" # At least success
            # Gandalf usually just succeeds, but Tengwars can improve quality
            if tengwars >= 2: result["success_level"] = "EXTRAORDINARY"
            elif tengwars >= 1: result["success_level"] = "GREAT"
        elif is_eye:
            result["success_level"] = "FAILURE" # Eye is 0, so likely fail, but check rules
        else:
            if total_score >= target_number:
                if tengwars >= 2: result["success_level"] = "EXTRAORDINARY"
                elif tengwars >= 1: result["success_level"] = "GREAT"
                else: result["success_level"] = "SUCCESS"
            else:
                result["success_level"] = "FAILURE"
                
    return result
