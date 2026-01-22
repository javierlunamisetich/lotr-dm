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
            # We use Markdown to render it nicely
            live.update(Panel(
                Markdown(full_text), 
                title="[bold #006400]Maestro del Saber[/bold #006400]", 
                border_style=COLOR_GREEN,
                padding=(1, 2)
            ))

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

    console.print(Panel(
        f"{visual_row}\n\n[bold]Total: {total_str}[/bold]",
        title="[bold #FFD700]Resultado de la Tirada[/bold #FFD700]",
        border_style=COLOR_GOLD,
        padding=(1, 2)
    ))

def get_user_input() -> str:
    console.print("[dim]Comandos: /roll [N] | /save | /quit[/dim]")
    return Prompt.ask(f"[bold {COLOR_GOLD}]Jugador[/bold {COLOR_GOLD}]")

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

