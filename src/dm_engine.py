import os
import google.generativeai as genai
from typing import List, Optional
import json

class DungeonMaster:
    def __init__(self, api_key: str, model_name: str = "gemini-1.5-flash"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        self.chat = None
        self.context_text = ""
        self.system_instruction = (
            "Eres un experto Maestro del Saber (Loremaster) para el juego de rol 'El Anillo Único' (The One Ring). "
            "Tu objetivo es dirigir una partida divertida, inmersiva y justa para el jugador. "
            "Utiliza el contexto proporcionado (Reglas y Hoja de Personaje) para adjudicar reglas y describir el mundo. "
            "El idioma de la partida es ESPAÑOL. "
            "Mantente siempre en personaje como el Narrador. "
            "Si una regla no está explícita, haz un juicio razonable para mantener el flujo del juego. "
            "Sé descriptivo pero conciso. Evoca la atmósfera de la Tierra Media de Tolkien."
        )

    def load_context(self, text: str):
        """Loads context text (e.g. from PDFs) into the DM's knowledge."""
        self.context_text = text

    def start_game(self, history: Optional[List[dict]] = None):
        """Starts or resumes the chat session."""
        
        # We inject the context into the system instruction or the first message
        # For Gemini, we can just prepend it to the history if it's not too huge, 
        # or rely on the long context window by sending it as the first user message 
        # that the model acknowledges.
        
        initial_history = []
        
        if self.context_text:
            initial_history.append({
                "role": "user",
                "parts": [f"Here is the reference material for our game:\n{self.context_text}\n\nPlease acknowledge that you have read this and are ready to start."]
            })
            initial_history.append({
                "role": "model",
                "parts": ["I have read the reference material and I am ready to serve as your Dungeon Master. What would you like to do?"]
            })
            
        if history:
            # Append existing history to the setup
            initial_history.extend(history)
            
        self.chat = self.model.start_chat(history=initial_history)

    def send_message(self, message: str, stream: bool = False):
        """Sends a message to the DM and gets the response."""
        if not self.chat:
            raise RuntimeError("Game not started. Call start_game() first.")
        
        response = self.chat.send_message(message, stream=stream)
        if stream:
            return response
        return response.text

    def get_history(self) -> List[dict]:
        """Returns the chat history for saving."""
        if not self.chat:
            return []
        
        # Convert internal history format to serializable dicts if needed
        # google.generativeai history is a list of Content objects
        serializable_history = []
        for content in self.chat.history:
            role = content.role
            parts = [part.text for part in content.parts]
            serializable_history.append({"role": role, "parts": parts})
            
        return serializable_history

    def save_game(self, filepath: str):
        """Saves the current game history to a file."""
        history = self.get_history()
        with open(filepath, 'w') as f:
            json.dump(history, f, indent=2)

    def load_game_from_file(self, filepath: str):
        """Loads game history from a file."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Save file not found: {filepath}")
            
        with open(filepath, 'r') as f:
            history = json.load(f)
        
        # Re-initialize chat with this history
        # Note: We might need to handle the context again if it wasn't part of the saved history
        # But our start_game logic puts context in history, so it should be fine.
        self.start_game(history=history)
