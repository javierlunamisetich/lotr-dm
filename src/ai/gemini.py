import os
import google.generativeai as genai
from typing import List, Optional
import json

class DungeonMaster:
    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash-exp"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        self.chat = None
        self.context_text = ""
        self.system_instruction = (
            "Eres un experto Maestro del Saber (Loremaster) para el juego de rol 'El Anillo Único' (The One Ring) 2ª Edición. "
            "Tienes tres roles distintos que debes equilibrar:\n"
            "1. **ÁRBITRO (Referee)**: Adjudicas las reglas basándote estrictamente en el contexto proporcionado. Decides cuándo se tira (solo si el fallo es interesante/peligroso). Calculas Números Objetivo (TN).\n"
            "2. **NARRADOR (Narrator)**: Describes la escena, la atmósfera (estilo Tolkien) y las consecuencias ficcionales de las acciones.\n"
            "3. **SECRETARIO (Secretary)**: Mantienes el registro de eventos y cambios de estado.\n\n"
            "**EL LOOP DE JUEGO**:\n"
            "1. **Pedir Intención**: Antes de cualquier tirada, pregunta al jugador: '¿Qué quieres lograr y cómo?'\n"
            "2. **Determinar Mecánica**: Decide si se necesita tirada. Si sí, indica la Habilidad, el TN y modificadores (Favorecida/Desfavorecida).\n"
            "3. **Resolución**: Tras la tirada, interpreta el resultado. Éxito = Intención lograda. Fallo = Complicación o Sombra.\n\n"
            "**IMPORTANTE**:\n"
            "- Nunca inventes números si puedes consultarlos.\n"
            "- Si una regla es ambigua, usa un juicio razonable pero avisa.\n"
            "- El idioma de la partida es ESPAÑOL.\n\n"
            "**TRIGGERS (IMPORTANTE)**:\n"
            "Para interactuar con el motor de juego, usa los siguientes comandos ocultos al final de tu respuesta:\n"
            "- Si se inicia un combate: `[COMBAT_START: Nombre del Enemigo]`\n"
            "- Si ocurre un evento clave: `[EVENT: Nombre del Evento]`\n"
            "- Si cambia una misión: `[QUEST_UPDATE: Nombre de la Misión | Estado (Activa/Completada/Fallida)]`"
        )

    def load_context(self, text: str):
        """Loads context text (e.g. from PDFs) into the DM's knowledge."""
        self.context_text = text

    def start_game(self, history: Optional[List[dict]] = None):
        """Starts or resumes the chat session."""
        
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
        
        serializable_history = []
        for content in self.chat.history:
            role = content.role
            parts = [part.text for part in content.parts]
            serializable_history.append({"role": role, "parts": parts})
            
        return serializable_history
