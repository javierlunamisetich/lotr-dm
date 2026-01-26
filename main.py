import os
import sys
import json
from dotenv import load_dotenv

# New Architecture Imports
from src.ai import DungeonMaster
from src.knowledge import library
from src.engine import dice, state, party, Character
import src.ui as ui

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

    # Initialize DM (Layer C -> AI)
    dm = DungeonMaster(api_key=api_key)
    
    # Initialize Command Manager (Layer C -> Commands)
    from src.ui.commands import CommandManager
    cmd_manager = CommandManager(dm)

    # Main Menu
    choice = ui.select_action()

    if choice == "1": # Start New Game
        # Character Creation Phase (Layer C -> Layer A)
        try:
            from src.ui.character_creation import run_character_creation
            new_characters = run_character_creation()
            
            # Update Party (Layer A)
            party.members = new_characters
            # Reset fellowship pool based on number of players? 
            # For now, default is 0 or maybe equal to number of players.
            party.fellowship_pool = len(new_characters) 
            
        except KeyboardInterrupt:
            return # Back to main menu
        except Exception as e:
            ui.print_error(f"Error durante la creación de personajes: {e}")
            return

        with ui.show_loading("Cargando Reglas y Contexto (Capa de Conocimiento)..."):
            try:
                # Load Knowledge (Layer B)
                library.load_sources(PDF_PATHS)
                context_text = library.get_context()
                
                # Load Story Context
                story_path = os.path.join(BASE_DIR, "assets", "story.md")
                if os.path.exists(story_path):
                    with open(story_path, "r") as f:
                        story_text = f.read()
                    context_text += f"\n\n=== HISTORIA BASE ===\n{story_text}"
                    ui.print_system_message("Historia base cargada.")
                
                dm.load_context(context_text)
                ui.print_system_message(f"Se han cargado {len(context_text)} caracteres de reglas y contexto.")
            except Exception as e:
                ui.print_error(f"Failed to load PDFs: {e}")
        
        with ui.show_loading("Iniciando Motor de Juego (Capa A)..."):
            try:
                dm.start_game()
                history = dm.get_history()
                if history:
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
                with open(save_path, 'r') as f:
                    data = json.load(f)
                
                # Restore AI History
                if isinstance(data, list):
                    dm.start_game(history=data)
                else:
                    dm.start_game(history=data.get("history", []))
                    
                    # Restore Engine State (Layer A)
                    state.load_dict(data.get("state", {}))
                    loaded_party = party.from_dict(data.get("party", {}))
                    party.members = loaded_party.members
                    party.fellowship_pool = loaded_party.fellowship_pool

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

    # Initialize Director (Layer C -> AI)
    from src.ai.director import director

    # Game Loop
    while True:
        try:
            # Show State Panel (Layer C -> Layer A)
            ui.print_state_panel()
            
            user_input = ui.get_user_input()
            
            if not user_input.strip():
                continue

            # Delegate to CommandManager
            if not cmd_manager.handle(user_input):
                break
                
            # If command didn't handle it (returned True), it might be a chat message
            # But currently CommandManager handles everything or returns False to exit?
            # Wait, let's check CommandManager. 
            # If it returns True, it means "handled, continue loop". 
            # If it returns False, it means "exit loop".
            # We need a way to send chat messages to DM if it's not a command.
            
            if not user_input.startswith("/"):
                # It's a roleplay action
                with ui.show_loading("El Maestro del Saber está pensando..."):
                    response = dm.send_message(user_input)
                    
                    # Director parses the response
                    clean_text, triggers = director.parse_response(response)
                    
                    # Handle Triggers
                    director.handle_triggers(triggers, ui_callback=ui.print_system_message)
                    
                    # Print Clean Response
                    ui.print_dm_response(clean_text)

        except KeyboardInterrupt:
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            ui.print_error(f"Ocurrió un error: {e}")

if __name__ == "__main__":
    main()
