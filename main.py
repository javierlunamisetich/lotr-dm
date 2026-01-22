import os
import sys
from dotenv import load_dotenv
from src.dm_engine import DungeonMaster
from src.pdf_loader import load_pdfs
import src.ui as ui
import src.dice as dice

# Load environment variables
load_dotenv()

# Load environment variables
load_dotenv()

# Relative paths for portability
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATHS = [
    os.path.join(BASE_DIR, "Caja de Inicio, Reglas.pdf"),
    os.path.join(BASE_DIR, "EAU_Hoja_de_personaje_y_compaa_Rellenable-SinComunidad.pdf")
]

def main():
    ui.print_welcome()

    # Check API Key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        ui.print_error("GOOGLE_API_KEY not found in environment variables.")
        api_key = ui.Prompt.ask("Please enter your Google Gemini API Key", password=True)
        if not api_key:
            ui.print_error("API Key is required to proceed.")
            sys.exit(1)

    # Initialize DM
    dm = DungeonMaster(api_key=api_key)

    # Main Menu
    choice = ui.select_action()

    if choice == "1": # Start New Game
        with ui.show_loading("Cargando Reglas y Contexto..."):
            try:
                # Auto-load specific PDFs
                context_text = load_pdfs(PDF_PATHS)
                dm.load_context(context_text)
                ui.print_system_message(f"Se han cargado {len(context_text)} caracteres de reglas y contexto.")
            except Exception as e:
                ui.print_error(f"Failed to load PDFs: {e}")
        
        with ui.show_loading("Iniciando Aventura..."):
            try:
                dm.start_game()
                history = dm.get_history()
                if history:
                    # Get the last model message
                    for msg in reversed(history):
                        if msg['role'] == 'model':
                            ui.print_dm_response(msg['parts'][0])
                            break
            except Exception as e:
                ui.print_error(f"Failed to start game: {e}")
                sys.exit(1)

    elif choice == "2": # Load Game
        save_path = ui.Prompt.ask("Ruta del archivo de guardado", default="savegame.json")
        with ui.show_loading("Cargando Partida..."):
            try:
                dm.load_game_from_file(save_path)
                ui.print_system_message("Partida cargada correctamente.")
                history = dm.get_history()
                if history:
                    for msg in reversed(history):
                        if msg['role'] == 'model':
                            ui.print_dm_response(msg['parts'][0])
                            break
            except Exception as e:
                ui.print_error(f"Failed to load game: {e}")
                sys.exit(1)
    
    elif choice == "4": # Exit
        sys.exit(0)

    # Game Loop
    while True:
        try:
            user_input = ui.get_user_input()
            
            if not user_input.strip():
                continue

            # Command Handling
            if user_input.lower().startswith('/roll'):
                parts = user_input.lower().split()
                success_dice = 0
                weary = False
                
                # Parse args: /roll 3 weary
                for part in parts[1:]:
                    if part.isdigit():
                        success_dice = int(part)
                    elif 'cansado' in part or 'weary' in part:
                        weary = True
                
                result = dice.roll_pool(success_dice, weary)
                ui.print_dice_result(result)
                
                # Send roll result to DM so it knows what happened
                roll_summary = f"[SYSTEM] Player rolled: Total {result['total']} (Feat: {result['feat_die']}, Success: {result['success_dice']})"
                if result['is_auto_success']: roll_summary += " - AUTOMATIC SUCCESS (Gandalf)"
                if result['is_eye']: roll_summary += " - EYE OF SAURON"
                
                # Stream the DM's reaction
                with ui.show_loading("El Maestro del Saber evalúa tu tirada..."):
                    # We start the request, but we don't stream the *thinking* part, 
                    # we stream the *response* part.
                    # Actually, show_loading is a context manager, so it stops when we enter the streaming block.
                    pass
                
                response_stream = dm.send_message(roll_summary, stream=True)
                ui.stream_dm_response(response_stream)
                continue

            if user_input.lower() in ['/quit', '/exit']:
                if ui.Prompt.ask("¿Guardar antes de salir?", choices=["s", "n"], default="s") == "s":
                    save_path = ui.Prompt.ask("Nombre del archivo", default="savegame.json")
                    dm.save_game(save_path)
                    ui.print_system_message(f"Guardado en {save_path}")
                break
            
            if user_input.lower() == '/save':
                save_path = ui.Prompt.ask("Nombre del archivo", default="savegame.json")
                dm.save_game(save_path)
                ui.print_system_message(f"Guardado en {save_path}")
                continue

            # Regular chat
            with ui.show_loading("El Maestro del Saber está escribiendo..."):
                pass # Just show loading for a split second before streaming starts
            
            response_stream = dm.send_message(user_input, stream=True)
            ui.stream_dm_response(response_stream)
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            ui.print_error(f"Ocurrió un error: {e}")

if __name__ == "__main__":
    main()
