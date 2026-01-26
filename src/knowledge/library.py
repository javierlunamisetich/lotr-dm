from typing import List, Dict
from .loader import load_pdfs

class Library:
    def __init__(self):
        self.documents: Dict[str, str] = {}
        self.full_text = ""

    def load_sources(self, paths: List[str]):
        """Loads PDFs and indexes them (simple text concatenation for now)."""
        self.full_text = load_pdfs(paths)
        # In a real RAG system, we would chunk and embed here.
        # For now, we just store the full text as the "context".
        
    def get_context(self) -> str:
        return self.full_text

    def search(self, query: str) -> str:
        """
        Placeholder for RAG search. 
        For now, returns the full text because Gemini has a large context window.
        """
        return self.full_text

# Global instance
library = Library()
