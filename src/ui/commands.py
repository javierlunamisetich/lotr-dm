from typing import List, Optional
import sys
import json
from src.engine import dice, state, party, Character
from src.ai import DungeonMaster
import src.ui as ui

class CommandManager:
    def __init__(self, dm: DungeonMaster):
        self.dm = dm

    def handle(self, user_input: str) -> bool:
        """
        Handles a user command. Returns True if the loop should continue, 
        False if it should exit (or if a major state change happened that requires a break).
        """
        cmd = user_input.lower().strip()
        
        if cmd.startswith('/roll'):
            self._handle_roll(cmd)
            return True
            
        if cmd.startswith('/spend hope'):
            self._handle_spend_hope(cmd)
            return True
            
        if cmd.startswith('/char'):
            self._handle_char(cmd)
            return True
            
        if cmd == '/phase':
            self._handle_phase()
            return True
            
        if cmd == '/save':
            self._handle_save()
            return True
            
        if cmd in ['/quit', '/exit']:
            return self._handle_quit()

        # If not a command, it's chat
        return self._handle_chat(user_input)

    def _handle_roll(self, cmd: str):
        parts = cmd.split()
        success_dice = 0
        weary = False
        tn = None
        favoured = False
        ill_favoured = False
        skill_name = None
        
        # Check for Skill Roll: /roll Sigilo
        # If the second argument is NOT a number, assume it's a skill
        if len(parts) > 1 and not parts[1].isdigit() and parts[1] not in ['weary', 'cansado', 'tn', 'fav', 'des', 'ill']:
            skill_name = parts[1]
            
            # Find active character (default to first for MVP)
            if party.members:
                char = party.members[0] # TODO: Allow selecting active char
                rank = char.get_skill_rank(skill_name)
                success_dice = rank
                ui.print_system_message(f"Tirada de {skill_name} para {char.name} (Rango {rank})")
            else:
                ui.print_error("No hay personajes en la compañía para tirar habilidad.")
                return
        
        # Parse args: /roll 3 weary tn 14 fav
        i = 1
        while i < len(parts):
            part = parts[i]
            if part.isdigit():
                if i > 1 and parts[i-1] == 'tn':
                    tn = int(part)
                else:
                    # Only override success_dice if explicitly provided number (and not just skill)
                    if not skill_name:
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
        if skill_name: roll_summary += f" using skill {skill_name}"
        if result['is_auto_success']: roll_summary += " - AUTOMATIC SUCCESS (Gandalf)"
        if result['is_eye']: roll_summary += " - EYE OF SAURON"
        if result.get("success_level") != "NONE": roll_summary += f" - Result: {result['success_level']}"
        if favoured: roll_summary += " (Favoured)"
        if ill_favoured: roll_summary += " (Ill-favoured)"
        
        with ui.show_loading("El Maestro del Saber evalúa tu tirada..."):
            pass
        
        response_stream = self.dm.send_message(roll_summary, stream=True)
        ui.stream_dm_response(response_stream)
        self._autosave()

    def _handle_spend_hope(self, cmd: str):
        # Usage: /spend hope [Character Name]
        parts = cmd.split(maxsplit=2)
        if len(parts) < 3:
            ui.print_error("Uso: /spend hope [Nombre del Personaje]")
            return
        
        char_name = parts[2]
        char = party.get_member(char_name)
        
        if char:
            if char.hope > 0:
                char.hope -= 1
                ui.print_system_message(f"{char.name} ha gastado 1 punto de Esperanza. (Esperanza actual: {char.hope})")
                ui.print_system_message("Recuerda sumar +1 dado de éxito a tu tirada (o +2 si estás Inspirado).")
                # Notify AI
                self.dm.send_message(f"[SYSTEM] {char.name} spent 1 Hope point. Current Hope: {char.hope}.")
                self._autosave()
            else:
                ui.print_error(f"{char.name} no tiene puntos de Esperanza.")
        else:
            ui.print_error(f"Personaje '{char_name}' no encontrado.")

    def _handle_char(self, cmd: str):
        if cmd.lower().startswith('/char add'):
            name = cmd[10:].strip()
            if name:
                new_char = Character(name)
                party.add_member(new_char)
                ui.print_system_message(f"Personaje '{name}' añadido a la compañía.")
                self._autosave()
            else:
                ui.print_error("Uso: /char add [Nombre]")

    def _handle_phase(self):
        new_phase = state.toggle_phase()
        ui.print_system_message(f"Fase cambiada a: {new_phase}")
        # Notify AI of phase change
        self.dm.send_message(f"[SYSTEM] Game Phase changed to: {new_phase}")
        self._autosave()

    def _handle_save(self):
        save_path = ui.Prompt.ask("Nombre del archivo", default="savegame.json")
        self._save_to_file(save_path)
        ui.print_system_message(f"Guardado en {save_path}")

    def _handle_quit(self) -> bool:
        if ui.Prompt.ask("¿Guardar antes de salir?", choices=["s", "n"], default="s") == "s":
            save_path = ui.Prompt.ask("Nombre del archivo", default="savegame.json")
            self._save_to_file(save_path)
            ui.print_system_message(f"Guardado en {save_path}")
        sys.exit(0)
        return False

    def _handle_chat(self, user_input: str) -> bool:
        with ui.show_loading("El Maestro del Saber está escribiendo..."):
            pass 
        
        response_stream = self.dm.send_message(user_input, stream=True)
        ui.stream_dm_response(response_stream)
        self._autosave() # Save chat history too
        return True

    def _autosave(self):
        """Automatically saves the current state to autosave.json"""
        self._save_to_file("autosave.json")

    def _save_to_file(self, filename: str):
        full_save = {
            "history": self.dm.get_history(),
            "state": state.to_dict(),
            "party": party.to_dict()
        }
        with open(filename, 'w') as f:
            json.dump(full_save, f, indent=2)
