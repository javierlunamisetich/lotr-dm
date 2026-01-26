from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.layout import Layout
from rich.live import Live
from rich.spinner import Spinner
from rich.text import Text
from rich.table import Table
import time

from src.engine import state, party

console = Console()

# LOTR Theme Colors
COLOR_GOLD = "#FFD700"
COLOR_GREEN = "#006400"
COLOR_TEXT = "white"
COLOR_DIM = "grey50"

def print_welcome():
    ascii_art = """
    [bold #FFD700]
       .                                                      .
     .n                   .                 .                  n.
   . .dP                  dP                   dP                  9b. .
  4    qXb         .       dX                     Xb       .         dXp    t
 dX.    9Xb      .dXb    __                     __    dXb.      dXP     .Xb
9XXb._       _.dXXXXb dXXXXbo.               .odXXXXb dXXXXb._       _.dXXP
 9XXXXXXXXXXXXXXXXXXXVXXXXXXXXOo.           .oOXXXXXXXXVXXXXXXXXXXXXXXXXXXXP
  `9XXXXXXXXXXXXXXXXXXXXX'~   ~`OOO8b   d8OOO'~   ~`XXXXXXXXXXXXXXXXXXXXXP'
    `9XXXXXXXXXXXP' `9XX'   DIE    `98v8P'  CAST    `XXP' `9XXXXXXXXXXXP'
        ~~~~~~~       9X.          .db|db.          .XP       ~~~~~~~
                        )b.  .dbo.dP'`v'`9b.odb.  .dX(
                      ,dXXXXXXXXXXXb     dXXXXXXXXXXXb.
                     dXXXXXXXXXXXP'   .   `9XXXXXXXXXXXb
                    dXXXXXXXXXXXXb   d|b   dXXXXXXXXXXXXb
                    9XXb'   `XXXXXb.dX|Xb.dXXXXX'   `dXXP
                     `'      9XXXXXX(   )XXXXXXP      `'
                              XXXX X.`v'.X XXXX
                              XP^X'`b   d'`X^XX
                              X. 9  `   '  P )X
                              `b  `       '  d'
                               `             '
    [/bold #FFD700]
    """
    console.print(Panel.fit(
        f"{ascii_art}\n"
        "[bold #FFD700]El Anillo Único - AI Dungeon Master[/bold #FFD700]\n"
        "[italic #006400]\"Un Anillo para gobernarlos a todos...\"[/italic #006400]",
        border_style=COLOR_GOLD,
        padding=(0, 2)
    ))

def print_dm_response(response_text: str):
    md = Markdown(response_text)
    console.print(Panel(
        md, 
        title="[bold #006400]Maestro del Saber[/bold #006400]", 
        border_style=COLOR_GREEN,
        padding=(1, 2)
    ))

def stream_dm_response(response_generator):
    """Streams the DM's response character by character."""
    full_text = ""
    
    # Create a Live display for the streaming text
    with Live(Panel("", title="[bold #006400]Maestro del Saber[/bold #006400]", border_style=COLOR_GREEN, padding=(1, 2)), refresh_per_second=10) as live:
        for chunk in response_generator:
            text_chunk = chunk.text
            full_text += text_chunk
            
            # Update the panel with the current full text
            live.update(Panel(
                Markdown(full_text), 
                title="[bold #006400]Maestro del Saber[/bold #006400]", 
                border_style=COLOR_GREEN,
                padding=(1, 2)
            ))

def get_user_input() -> str:
    console.print(f"[dim]Comandos: /roll [N] | /save | /quit[/dim]")
    return Prompt.ask(f"[bold {COLOR_GOLD}]Jugador[/bold {COLOR_GOLD}]")

def print_state_panel():
    """Displays the current game state (Roles, Combat, etc)."""
    
    # Phase Header
    phase_color = "red" if state.phase == "Aventura" else "green"
    phase_icon = "⚔️" if state.phase == "Aventura" else "🏡"
    console.print(Panel(f"[bold {phase_color}]{phase_icon} FASE: {state.phase.upper()} {phase_icon}[/bold {phase_color}]", style=phase_color))
    
    # Party Table
    party_table = Table(title="[bold]Compañía[/bold]", box=None, show_header=True)
    party_table.add_column("Nombre", style="cyan")
    party_table.add_column("Estado", style="white")
    party_table.add_column("Aguante", style="green")
    party_table.add_column("Carga", style="yellow")
    party_table.add_column("Sombra", style="magenta")
    
    for char in party.members:
        status = []
        if char.weary: status.append("[dim]Cansado[/dim]")
        if char.wounded: status.append("[red]Herido[/red]")
        if char.inspired: status.append("[bold yellow]Inspirado[/bold yellow]")
        status_str = ", ".join(status) if status else "Normal"
        
        shadow_str = str(char.shadow)
        if char.shadow_scars:
            shadow_str += f" [red]({len(char.shadow_scars)} Marcas)[/red]"
            
        load_str = f"{char.load + char.fatigue} ({char.load}+{char.fatigue})"
            
        party_table.add_row(char.name, status_str, f"{char.endurance}/{char.max_endurance}", load_str, shadow_str)

    # Journey Table
    journey_table = Table(title="[bold]Roles de Viaje[/bold]", box=None, show_header=False)
    for role, char in state.journey_roles.items():
        if char:
            journey_table.add_row(f"[cyan]{role}[/cyan]", char)
            
    # Combat Table
    combat_table = Table(title="[bold]Posturas de Combate[/bold]", box=None, show_header=False)
    has_combat = False
    for stance, chars in state.combat_stances.items():
        if chars:
            has_combat = True
            combat_table.add_row(f"[red]{stance}[/red]", ", ".join(chars))

    # Quest Table
    quest_table = Table(title="[bold]Misiones[/bold]", box=None, show_header=False)
    has_quests = False
    for q in state.quests:
        has_quests = True
        status_color = "green" if q['status'] == "Completada" else "yellow"
        quest_table.add_row(f"[cyan]{q['name']}[/cyan]", f"[{status_color}]{q['status']}[/{status_color}]")
            
    # Combine into a layout
    from rich.console import Group
    
    panels = []
    if party.members: panels.append(party_table)
    if any(state.journey_roles.values()): panels.append(journey_table)
    if has_combat: panels.append(combat_table)
    if has_quests: panels.append(quest_table)
    
    if panels:
        console.print(Panel(Group(*panels), title="[bold]Estado de la Partida[/bold]", border_style="blue", padding=(0, 2)))

def print_dice_result(result: dict):
    """Displays the result of a dice roll using visual tiles."""
    
    dice_visuals = []
    
    # Feat Die Visual
    feat_val = result['feat_die']
    if "👁️" in str(feat_val):
        dice_visuals.append(f"[bold white on red]  {feat_val}  [/bold white on red]")
    elif "ᚠ" in str(feat_val):
        dice_visuals.append(f"[bold black on cyan]  {feat_val}  [/bold black on cyan]")
    else:
        dice_visuals.append(f"[bold black on white]  {feat_val}  [/bold black on white]")
        
    # Success Dice Visuals
    for die in result['success_dice']:
        if "6t" in die:
            dice_visuals.append(f"[bold white on green]  6t  [/bold white on green]")
        elif "strike" in die:
            # Weary die (dimmed)
            clean_val = die.replace("[dim strike]", "").replace("[/dim strike]", "")
            dice_visuals.append(f"[dim white on grey23]  {clean_val}  [/dim white on grey23]")
        else:
            dice_visuals.append(f"[bold black on white]  {die}  [/bold black on white]")
            
    # Join visuals
    visual_row = "  ".join(dice_visuals)
    
    # Summary
    total_str = str(result['total'])
    if result['is_auto_success']:
        total_str += " [bold cyan](AUTOMATIC SUCCESS)[/bold cyan]"
    elif result['is_eye']:
        total_str += " [bold red](EYE OF SAURON)[/bold red]"
        
    if result['tengwars'] > 0:
        total_str += f" + {result['tengwars']} Tengwars"

    # Modifiers
    mod_str = ""
    if result.get('favoured'): mod_str = "\n[bold green](Favorecida)[/bold green]"
    if result.get('ill_favoured'): mod_str = "\n[bold red](Desfavorecida)[/bold red]"

    # Success Level
    level_str = ""
    if result.get("success_level") != "NONE":
        level = result["success_level"]
        color = "green" if "SUCCESS" in level else "red"
        level_str = f"\n[bold {color}]{level}[/bold {color}]"

    console.print(Panel(
        f"{visual_row}\n\n[bold]Total: {total_str}[/bold]{mod_str}{level_str}",
        title="[bold #FFD700]Resultado de la Tirada[/bold #FFD700]",
        border_style=COLOR_GOLD,
        padding=(1, 2)
    ))

def show_loading(message: str = "Consultando los archivos..."):
    return console.status(f"[bold {COLOR_GOLD}]{message}[/bold {COLOR_GOLD}]", spinner="dots")

def print_system_message(message: str):
    console.print(f"[dim i]>>> {message}[/dim i]")

def print_error(message: str):
    console.print(f"[bold red]Error:[/bold red] {message}")

def print_help():
    help_text = """
    [bold #FFD700]El Anillo Único - Ayuda[/bold #FFD700]

    [bold]Comandos:[/bold]
    - [cyan]/roll [N] [cansado][/cyan]: Tira dados. 
        Ej: `/roll 3` (1 Feat + 3 Success)
        Ej: `/roll 2 cansado` (1 Feat + 2 Success, estado Cansado)
    - [cyan]/save[/cyan]: Guardar partida.
    - [cyan]/quit[/cyan]: Salir.

    [bold]Reglas:[/bold]
    El sistema usa un dado de proeza (d12) y dados de éxito (d6).
    El AI DM tiene acceso al reglamento completo en español.
    """
    console.print(Panel(help_text, border_style=COLOR_GREEN))
    Prompt.ask("Presiona Enter para volver")

def select_action():
    while True:
        console.print(f"\n[bold {COLOR_GOLD}]Menú Principal[/bold {COLOR_GOLD}]")
        console.print("1. [green]Nueva Aventura[/green]")
        console.print("2. [yellow]Cargar Partida[/yellow]")
        console.print("3. [blue]Ayuda / Reglas[/blue]")
        console.print("4. [red]Salir[/red]")
        
        choice = Prompt.ask("Elige una opción", choices=["1", "2", "3", "4"], default="1")
        
        if choice == "3":
            print_help()
        else:
            return choice
