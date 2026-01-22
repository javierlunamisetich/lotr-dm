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

def roll_pool(success_dice: int, weary: bool = False) -> Dict:
    """
    Rolls a pool of dice: 1 Feat Die + N Success Dice.
    """
    feat_val, feat_str = roll_feat_die(weary)
    
    success_results = []
    total_score = feat_val
    tengwars = 0
    
    # If Gandalf rune, it's usually an auto-success, but we still sum for degrees of success
    # In TOR 2e, Gandalf is auto success.
    
    for _ in range(success_dice):
        val, sym = roll_success_die(weary)
        success_results.append(sym)
        total_score += val
        if "6t" in sym:
            tengwars += 1
            
    return {
        "feat_die": feat_str,
        "success_dice": success_results,
        "total": total_score,
        "tengwars": tengwars,
        "is_auto_success": feat_val == 12,
        "is_eye": feat_val == 0 # Eye rolled
    }
