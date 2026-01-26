from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from src.engine.character import Character, Weapon

console = Console()
COLOR_GOLD = "#FFD700"
COLOR_GREEN = "#006400"

def create_character(index: int) -> Character:
    console.print(f"\n[bold {COLOR_GOLD}]--- Creando Personaje {index} ---[/bold {COLOR_GOLD}]")
    
    name = Prompt.ask("[bold cyan]Nombre del Personaje[/bold cyan]")
    role = Prompt.ask("[bold cyan]Rol[/bold cyan]", choices=["Campeón", "Cazatesoros", "Erudito", "Guardián", "Mensajero", "Vengador"], default="Campeón")
    calling = Prompt.ask("[bold cyan]Vocación[/bold cyan]", default="Aventurero")
    
    console.print(f"\n[italic]Atributos (0-7)[/italic]")
    strength = IntPrompt.ask("Fuerza (Strength)", default=5)
    heart = IntPrompt.ask("Corazón (Heart)", default=5)
    wits = IntPrompt.ask("Ingenio (Wits)", default=5)
    
    char = Character(name, role)
    char.calling = calling
    char.strength = strength
    char.heart = heart
    char.wits = wits
    
    # Calculate derived stats based on attributes (Simplified rules or manual override?)
    # For now, let's ask for them or set defaults. 
    # In TOR 2e: 
    # Endurance = Strength + Base (based on Culture)
    # Hope = Heart + Base
    # Parry = Wits
    # Let's keep it simple and ask for manual overrides or stick to defaults for now, 
    # but the prompt implies we should set them up.
    # Let's just set the attributes for now.
    
    console.print(f"\n[italic]Equipo Inicial[/italic]")
    weapon_name = Prompt.ask("Nombre del Arma Principal", default="Espada")
    damage = IntPrompt.ask("Daño", default=5)
    edge = IntPrompt.ask("Filo (Edge)", default=9)
    injury = IntPrompt.ask("Herida (Injury)", default=16)
    
    weapon = Weapon(weapon_name, damage, edge, injury)
    char.add_weapon(weapon)
    
    armor = IntPrompt.ask("Valor de Armadura (Dados)", default=2)
    shield = IntPrompt.ask("Valor de Escudo", default=0)
    helm = IntPrompt.ask("Valor de Yelmo", default=0)
    
    char.armor = armor
    char.shield = shield
    # char.helm = helm # Character class doesn't have helm yet, maybe add it later or ignore for now.
    
    # Load calculation (Simplified)
    char.load = armor + shield + helm + 2 # +2 for weapon approx
    
    return char

def run_character_creation() -> list[Character]:
    console.clear()
    
    # Load and display intro from story.md
    import os
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    story_path = os.path.join(BASE_DIR, "assets", "story.md")
    
    intro_text = ""
    if os.path.exists(story_path):
        with open(story_path, "r") as f:
            lines = f.readlines()
            capture = False
            for line in lines:
                if "## Situación Inicial" in line:
                    capture = True
                    continue
                if line.startswith("##") and capture:
                    break
                if capture:
                    intro_text += line
    
    if intro_text:
        console.print(Panel(
            f"[italic]{intro_text.strip()}[/italic]",
            title="[bold #006400]Prólogo[/bold #006400]",
            border_style=COLOR_GREEN,
            padding=(1, 2)
        ))
        Prompt.ask("Presiona Enter para reunir a la compañía")

    console.print(Panel(
        "[bold #FFD700]Fase de Creación de la Compañía[/bold #FFD700]\n"
        "Antes de comenzar la aventura, debemos saber quiénes son los héroes.",
        title="[bold #006400]El Anillo Único[/bold #006400]",
        border_style=COLOR_GOLD
    ))
    
    num_players = IntPrompt.ask("\n[bold]¿Cuántos jugadores formarán la compañía?[/bold]", default=1)
    
    characters = []
    for i in range(1, num_players + 1):
        char = create_character(i)
        characters.append(char)
        console.print(f"[bold green]¡{char.name} se ha unido a la compañía![/bold green]")
        
    console.print(f"\n[bold {COLOR_GOLD}]¡La Compañía está reunida! Comienza la aventura...[/bold {COLOR_GOLD}]\n")
    Prompt.ask("Presiona Enter para continuar")
    
    return characters
