from typing import List, Dict, Any, Callable, Optional
from dataclasses import dataclass
import json
from src.engine.state import state, GameState
from src.engine.character import Character
from src.engine.resolution import resolver, ResolutionResult
from src.engine.actions import Action, ActionCheck, ActionCombat
from src.ai.gemini import DungeonMaster
from src.ai.director import director
from src.ai.intention import IntentionParser
from src.engine.scene import Scene
from src.knowledge.library import library

@dataclass
class GameEvent:
    type: str
    data: Dict[str, Any]
    message: str

class GameEngine:
    def __init__(self):
        self.state = state
        self.dm: Optional[DungeonMaster] = None
        self.parser: Optional[IntentionParser] = None
        self.listeners: List[Callable[[GameEvent], None]] = []
        self.current_scene: Optional[Scene] = None
        self.pending_action: Optional[Action] = None # New: Store pending action

    def initialize(self, api_key: str):
        """Initializes AI components."""
        self.dm = DungeonMaster(api_key)
        self.dm.start_game() # Initialize chat session
        self.parser = IntentionParser(self.dm)
        # Load library context if needed
        # library.load_sources([...])
        
        # Default Scene
        self.current_scene = Scene("El Poney Pisador", "Reunir a la compañía")
        self.current_scene.add_npc("Barliman Butterbur")

    def subscribe(self, listener: Callable[[GameEvent], None]):
        self.listeners.append(listener)

    def emit(self, event_type: str, data: Dict[str, Any], message: str = ""):
        event = GameEvent(event_type, data, message)
        for listener in self.listeners:
            listener(event)

    def process_input(self, user_input: str) -> str:
        """
        Main loop logic: Input -> Intention.
        If intention requires a roll, sets pending_action and returns a prompt.
        If narrative, resolves immediately.
        """
        if not self.dm:
            return "Error: Engine not initialized."

        # 1. Parse Intention
        intention_dict = self.parser.parse(user_input, self.current_scene.to_dict())
        self.emit("INTENTION_DETECTED", intention_dict, f"Intention: {intention_dict['type']}")

        # 2. Check for Action
        action_obj = self._create_action_from_dict(intention_dict)
        
        if action_obj:
            # PAUSE FOR USER CONFIRMATION
            self.pending_action = action_obj
            return f"**Propuesta de Acción:** {action_obj.type} ({getattr(action_obj, 'skill', 'General')}). ¿Confirmar?"

        # 3. Narrative (No Action)
        return self._generate_narrative(user_input, intention_dict)

    def resolve_pending_action(self, confirmed_action: Action) -> str:
        """
        Called when user confirms/modifies the pending action in the UI.
        Resolves the roll and generates narrative.
        """
        self.pending_action = None # Clear pending
        
        resolution_result = None
        active_char = self.state.party.members[0] if self.state.party.members else None
        
        if active_char:
            resolution_result = resolver.resolve(confirmed_action, active_char)
            self.emit("ROLL_RESOLVED", resolution_result.roll_data, resolution_result.details)
            self.state.journal.add_entry("ROLL", resolution_result.details)

        # Generate Narrative based on result
        # We need the original input? Or just narrate the result?
        # For simplicity, we narrate the result context.
        user_input = f"I attempt to {confirmed_action.description} using {getattr(confirmed_action, 'skill', 'ability')}."
        return self._generate_narrative(user_input, {"type": confirmed_action.type}, resolution_result)

    def _generate_narrative(self, user_input: str, intention_dict: Dict, resolution_result: Optional[ResolutionResult] = None) -> str:
        rag_context = library.get_context_string(user_input)
        
        context_msg = f"Player Input: {user_input}\nParsed Intention: {intention_dict}\n"
        if resolution_result:
            context_msg += f"Resolution: {resolution_result.details} (Success: {resolution_result.success})\n"
        
        if self.current_scene:
            context_msg += f"Current Scene: {self.current_scene.to_dict()}\n"
        
        context_msg += f"\n{rag_context}"

        response = self.dm.send_message(context_msg)
        self.state.journal.add_entry("NARRATIVE", response)
        
        # Handle Triggers
        clean_text, triggers = director.parse_response(response)
        director.handle_triggers(triggers, ui_callback=lambda msg: self.emit("SYSTEM_MESSAGE", {}, msg))
        
        return clean_text

    def _create_action_from_dict(self, data: Dict) -> Optional[Action]:
        if data['type'] == 'CHECK':
            return ActionCheck(
                type="CHECK",
                description=data.get('reasoning', ''),
                skill=data.get('skill', 'Unknown'),
                attribute=data.get('attribute', 'heart')
            )
        elif data['type'] == 'COMBAT':
            return ActionCombat(
                type="COMBAT",
                description=data.get('reasoning', ''),
                target=data.get('target', 'Enemy'),
                weapon="Sword",
                stance="Open"
            )
        return None

# Global Engine Instance
engine = GameEngine()
