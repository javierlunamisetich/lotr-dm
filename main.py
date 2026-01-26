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

    # Initialize Scene & Parser
    from src.engine.scene import Scene
    from src.ai.intention import IntentionParser
    
    # Initial Scene (should come from Story, but hardcoded for now)
    current_scene = Scene("El Poney Pisador", "Encontrar información sobre Oin")
    current_scene.add_npc("Barliman Butterbur")
    current_scene.add_npc("El Extraño Encapuchado")
    
    parser = IntentionParser(dm)

    # Game Loop
    while True:
        try:
            # Show State Panel (Layer C -> Layer A)
            ui.print_state_panel()
            
            # Show Scene Info
            ui.console.print(Panel(
                f"[bold]Lugar:[/bold] {current_scene.location}\n"
                f"[bold]Objetivo:[/bold] {current_scene.goal}\n"
                f"[bold]NPCs:[/bold] {', '.join(current_scene.npcs)}",
                title="[bold blue]Escena Actual[/bold blue]",
                border_style="blue"
            ))
            
            user_input = ui.get_user_input()
            
            if not user_input.strip():
                continue

            # Delegate to CommandManager
            if not cmd_manager.handle(user_input):
                break
                
                # 1. Parse Intention
                with ui.show_loading("Interpretando intenciones..."):
                    intention_dict = parser.parse(user_input, current_scene.to_dict())
                
                ui.print_system_message(f"Intención Detectada: {intention_dict['type']} ({intention_dict.get('reasoning', '')})")
                
                # 2. Resolve Action (Layer A)
                from src.engine.resolution import resolver
                from src.engine.actions import ActionCheck, ActionCombat, ActionSocial, ActionTravel
                
                # Convert dict to Action object (Simplified factory)
                action_obj = None
                if intention_dict['type'] == 'CHECK':
                    action_obj = ActionCheck(
                        type="CHECK", 
                        description=intention_dict.get('reasoning', ''),
                        skill=intention_dict.get('skill', 'Unknown'),
                        attribute=intention_dict.get('attribute', 'heart')
                    )
                elif intention_dict['type'] == 'COMBAT':
                    action_obj = ActionCombat(
                        type="COMBAT",
                        description=intention_dict.get('reasoning', ''),
                        target=intention_dict.get('target', 'Enemy'),
                        weapon="Sword", # Placeholder
                        stance="Open"
                    )
                # ... other types
                
                resolution_result = None
                if action_obj:
                    # Use first character for now
                    active_char = party.members[0] if party.members else None
                    if active_char:
                        resolution_result = resolver.resolve(action_obj, active_char)
                        ui.print_dice_result(resolution_result.roll_data)
                        
                        # Hope Spending Logic (Interactive)
                        if not resolution_result.success and active_char.hope > 0:
                            # Check if spending Hope (usually +Attribute or +1d) would help?
                            # In 2e, spending Hope adds (Attribute) dice or bonus.
                            # For simplicity, let's say it adds +1 Success Die or +Attribute Value to result?
                            # Rule: Spend 1 Hope to gain (1d). If Inspired, (2d).
                            # Since we already rolled, we can't easily add dice retrospectively without rerolling or adding to total.
                            # Standard ruling: You spend Hope BEFORE or AFTER? 
                            # 2e: "You can spend 1 Hope point to achieve a Magical Success..." No.
                            # 2e: "When you make a roll, you can spend 1 Hope to add 1d (or 2d if Inspired)." Usually declared before?
                            # Actually, many tables allow "Pushing" the roll.
                            # Let's implement: "Spend 1 Hope to add +Attribute to the result" (1e style) or "Add 1d6" (2e style).
                            # Let's go with 2e: Spend Hope to add 1d (2d if Inspired).
                            # We roll the extra dice and add to total.
                            
                            if ui.Prompt.ask(f"[bold yellow]¿Gastar 1 Esperanza para añadir dados? ({active_char.hope} restante)[/bold yellow]", choices=["s", "n"], default="n") == "s":
                                active_char.hope -= 1
                                extra_dice = 2 if active_char.inspired else 1
                                ui.print_system_message(f"¡Gastas Esperanza! Añadiendo {extra_dice}d6...")
                                
                                # Roll extra dice
                                new_total = resolution_result.roll_data['total']
                                new_visuals = resolution_result.roll_data['success_dice']
                                
                                for _ in range(extra_dice):
                                    val, sym = dice.roll_success_die(active_char.weary)
                                    new_total += val
                                    new_visuals.append(sym)
                                    if "6t" in sym:
                                        resolution_result.roll_data['tengwars'] += 1
                                
                                # Update Result
                                resolution_result.roll_data['total'] = new_total
                                resolution_result.roll_data['success_dice'] = new_visuals
                                
                                # Re-check success
                                tn = resolution_result.roll_data.get('target_number', 14)
                                if new_total >= tn:
                                    resolution_result.success = True
                                    resolution_result.success_level = "SUCCESS" # Update level logic if needed
                                    resolution_result.details += " (Hope Spent: Success!)"
                                else:
                                    resolution_result.details += " (Hope Spent: Still Failed)"
                                    
                                ui.print_dice_result(resolution_result.roll_data)

            elif user_input.startswith("/rest"):
                # Handle Rest
                active_char = party.members[0] if party.members else None
                if active_char:
                    if "long" in user_input:
                        active_char.long_rest()
                        ui.print_system_message(f"{active_char.name} ha tomado un Descanso Largo. (Aguante y Esperanza recuperados)")
                    else:
                        active_char.short_rest()
                        ui.print_system_message(f"{active_char.name} ha tomado un Descanso Corto. (Aguante recuperado)")
                continue

            elif user_input.startswith("/journal"):
                ui.console.print(Panel("[bold]Diario de Sesión[/bold]", style="blue"))
                for entry in state.journal.entries:
                    ui.console.print(f"[dim]{entry.timestamp}[/dim] [{entry.type}] {entry.content[:100]}...")
                continue

            elif user_input.startswith("/journey"):
                # /journey [dest] [hexes]
                parts = user_input.split(" ")
                if len(parts) < 3:
                    ui.print_error("Uso: /journey [destino] [hexes]")
                    continue
                dest = parts[1]
                hexes = int(parts[2])
                
                from src.engine.journey import journey
                journey.start_journey("Current", dest, peril=2) # Default peril
                
                ui.print_system_message(f"Iniciando viaje a {dest} ({hexes} hexágonos)...")
                
                # Auto-resolve hexes for MVP
                active_char = party.members[0] if party.members else None
                if active_char:
                    for i in range(hexes):
                        success, details = journey.make_marching_test(active_char)
                        ui.print_system_message(f"Hex {i+1}: {details}")
                        if not success:
                            ui.print_system_message(f"[red]{active_char.name} gana Fatiga.[/red]")
                            
                        # Random Event chance
                        if random.random() < 0.3:
                            event = journey.generate_event()
                            ui.print_system_message(f"[yellow]EVENTO: {event}[/yellow]")
                            state.journal.add_entry("JOURNEY", event)
                continue

            elif user_input.startswith("/combat"):
                # /combat round
                from src.engine.combat import combat
                if combat.round == 0:
                    ui.print_error("No hay combate activo. Usa triggers para iniciar uno.")
                    continue
                
                ui.print_system_message(f"--- RONDA {combat.round} ---")
                
                # 1. Player Actions (Handled via normal loop, but we simulate enemy response here)
                # For MVP, this command triggers Enemy Attacks
                active_char = party.members[0] if party.members else None
                if active_char and combat.enemies:
                    for i, enemy in enumerate(combat.enemies):
                        if enemy["status"] == "Alive":
                            attack_res = combat.resolve_enemy_attack(i, active_char)
                            ui.print_system_message(f"[red]{attack_res}[/red]")
                            state.journal.add_entry("COMBAT", attack_res)
                    
                    combat.next_round()
                continue

            elif user_input.startswith("/fellowship"):
                ui.console.print(Panel(
                    "1. Recuperar Esperanza (Recover Hope)\n"
                    "2. Curar Sombra (Heal Shadow)\n"
                    "3. Escribir Canción (Write Song)",
                    title="Fase de Comunidad",
                    border_style="green"
                ))
                # Interactive menu could go here, for now just a placeholder
                continue

            if not user_input.startswith("/"):
                # 3. Narrate
                with ui.show_loading("El Maestro del Saber narra..."):
                    # Retrieve relevant rules (Block F)
                    from src.knowledge.library import library
                    rag_context = library.get_context_string(user_input)
                    
                    # Enrich context with intention and resolution
                    context_msg = f"Player Input: {user_input}\nParsed Intention: {intention_dict}\n"
                    if resolution_result:
                        context_msg += f"Resolution: {resolution_result.details} (Success: {resolution_result.success})\n"
                        # Log Roll to Journal
                        state.journal.add_entry("ROLL", f"{resolution_result.details}")
                        
                    context_msg += f"Current Scene: {current_scene.to_dict()}\n"
                    context_msg += f"\n{rag_context}" # Inject RAG context
                    
                    response = dm.send_message(context_msg)
                    
                    # Log Narrative to Journal
                    state.journal.add_entry("NARRATIVE", response)
                    
                    # Director parses the response for triggers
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
