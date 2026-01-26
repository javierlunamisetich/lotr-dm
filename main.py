import os
import sys
import json
from dotenv import load_dotenv

# New Architecture Imports
from src.ai import DungeonMaster
from src.knowledge import library
from src.engine import dice, state, party, Character
import src.ui as ui
from src.audio import audio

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
    
    # Start Audio (Layer C -> Audio)
    audio.start()

    # Main Menu
    choice = ui.select_action()

    if choice == "1": # Start New Game
        with ui.show_loading("Cargando Reglas y Contexto (Capa de Conocimiento)..."):
            try:
                # Load Knowledge (Layer B)
                library.load_sources(PDF_PATHS)
                context_text = library.get_context()
                dm.load_context(context_text)
                ui.print_system_message(f"Se han cargado {len(context_text)} caracteres de reglas.")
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

    # Game Loop
    while True:
        try:
            # Show State Panel (Layer C -> Layer A)
            ui.print_state_panel()
            
            user_input = ui.get_user_input()
            
            if not user_input.strip():
                continue

            # Command Handling
            if user_input.lower().startswith('/char add'):
                name = user_input[10:].strip()
                if name:
                    new_char = Character(name)
                    party.add_member(new_char)
                    ui.print_system_message(f"Personaje '{name}' añadido a la compañía.")
                else:
                    ui.print_error("Uso: /char add [Nombre]")
                continue

            if user_input.lower().startswith('/roll'):
                parts = user_input.lower().split()
                success_dice = 0
                weary = False
                tn = None
                favoured = False
                ill_favoured = False
                
                # Parse args: /roll 3 weary tn 14 fav
                i = 1
                while i < len(parts):
                    part = parts[i]
                    if part.isdigit():
                        if i > 1 and parts[i-1] == 'tn':
                            tn = int(part)
                        else:
                            success_dice = int(part)
                    elif 'cansado' in part or 'weary' in part:
                        weary = True
                    elif 'fav' in part:
                        favoured = True
                    elif 'des' in part or 'ill' in part:
                        ill_favoured = True
                    i += 1
                
                # Execute Rule (Layer A)
                result = dice.roll_pool(success_dice, weary, target_number=tn, favoured=favoured, ill_favoured=ill_favoured)
                ui.print_dice_result(result)
                
                # Send result to AI (Layer C -> AI)
                roll_summary = f"[SYSTEM] Player rolled: Total {result['total']} (Feat: {result['feat_die']}, Success: {result['success_dice']})"
                if result['is_auto_success']: roll_summary += " - AUTOMATIC SUCCESS (Gandalf)"
                if result['is_eye']: roll_summary += " - EYE OF SAURON"
                if result.get("success_level") != "NONE": roll_summary += f" - Result: {result['success_level']}"
                if favoured: roll_summary += " (Favoured)"
                if ill_favoured: roll_summary += " (Ill-favoured)"
                
                with ui.show_loading("El Maestro del Saber evalúa tu tirada..."):
                    pass
                
                response_stream = dm.send_message(roll_summary, stream=True)
                ui.stream_dm_response(response_stream)
                continue

            if user_input.lower() in ['/quit', '/exit']:
                if ui.Prompt.ask("¿Guardar antes de salir?", choices=["s", "n"], default="s") == "s":
                    save_path = ui.Prompt.ask("Nombre del archivo", default="savegame.json")
                    
                    full_save = {
                        "history": dm.get_history(),
                        "state": state.to_dict(),
                        "party": party.to_dict()
                    }
                    
                    with open(save_path, 'w') as f:
                        json.dump(full_save, f, indent=2)
                        
                    ui.print_system_message(f"Guardado en {save_path}")
                break
            
            if user_input.lower() == '/save':
                save_path = ui.Prompt.ask("Nombre del archivo", default="savegame.json")
                
                full_save = {
                    "history": dm.get_history(),
                    "state": state.to_dict(),
                    "party": party.to_dict()
                }
                
                with open(save_path, 'w') as f:
                    json.dump(full_save, f, indent=2)
                ui.print_system_message(f"Guardado en {save_path}")
                continue

            if user_input.lower() == '/voice':
                is_on = audio.toggle()
                status = "ACTIVADA" if is_on else "DESACTIVADA"
                ui.print_system_message(f"Voz {status}")
                continue

            if user_input.lower().startswith('/spend hope'):
                # Usage: /spend hope [Character Name]
                parts = user_input.split(maxsplit=2)
                if len(parts) < 3:
                    ui.print_error("Uso: /spend hope [Nombre del Personaje]")
                    continue
                
                char_name = parts[2]
                from src.character import party
                char = party.get_member(char_name)
                
                if char:
                    if char.hope > 0:
                        char.hope -= 1
                        ui.print_system_message(f"{char.name} ha gastado 1 punto de Esperanza. (Esperanza actual: {char.hope})")
                        ui.print_system_message("Recuerda sumar +1 dado de éxito a tu tirada (o +2 si estás Inspirado).")
                        # Notify AI
                        dm.send_message(f"[SYSTEM] {char.name} spent 1 Hope point. Current Hope: {char.hope}.")
                    else:
                        ui.print_error(f"{char.name} no tiene puntos de Esperanza.")
                else:
                    ui.print_error(f"Personaje '{char_name}' no encontrado.")
                continue

            if user_input.lower() == '/phase':
                new_phase = state.toggle_phase()
                ui.print_system_message(f"Fase cambiada a: {new_phase}")
                # Notify AI of phase change
                dm.send_message(f"[SYSTEM] Game Phase changed to: {new_phase}")
                continue

            # Regular chat
            with ui.show_loading("El Maestro del Saber está escribiendo..."):
                pass 
            
            response_stream = dm.send_message(user_input, stream=True)
            ui.stream_dm_response(response_stream)
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            ui.print_error(f"Ocurrió un error: {e}")

if __name__ == "__main__":
    main()
