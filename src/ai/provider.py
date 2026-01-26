from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import google.generativeai as genai
import os

class LLMProvider(ABC):
    @abstractmethod
    def start_chat(self, history: List[Dict]):
        pass

    @abstractmethod
    def send_message(self, message: str, stream: bool = False) -> str:
        pass

class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash-exp", system_instruction: str = ""):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name, system_instruction=system_instruction)
        self.chat = None

    def start_chat(self, history: List[Dict]):
        # Convert history format if necessary (Gemini expects role/parts)
        # Assuming history is already in Gemini format for now
        self.chat = self.model.start_chat(history=history)

    def send_message(self, message: str, stream: bool = False):
        if not self.chat:
            raise RuntimeError("Chat not started")
        
        response = self.chat.send_message(message, stream=stream)
        if stream:
            return response
        return response.text

class OllamaProvider(LLMProvider):
    def __init__(self, model_name: str = "llama3", system_instruction: str = ""):
        self.model_name = model_name
        self.system_instruction = system_instruction
        self.history = []

    def start_chat(self, history: List[Dict]):
        self.history = history
        if self.system_instruction:
            # Ollama usually takes system prompt in the API call or as first message
            pass

    def send_message(self, message: str, stream: bool = False) -> str:
        # Placeholder for Ollama API call
        return "Ollama support not yet implemented."
