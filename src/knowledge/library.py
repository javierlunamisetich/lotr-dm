from typing import List, Dict
from .loader import load_pdfs as load_chunks, DocumentChunk

class Library:
    def __init__(self):
        self.chunks: List[DocumentChunk] = []

    def load_sources(self, paths: List[str]):
        """Loads PDFs and indexes them."""
        self.chunks = load_chunks(paths)
        
    def retrieve(self, query: str, k: int = 3) -> List[DocumentChunk]:
        """
        Simple keyword-based retrieval.
        Returns top-k chunks that match the query terms.
        """
        if not self.chunks:
            return []
            
        query_terms = set(query.lower().split())
        scored_chunks = []
        
        for chunk in self.chunks:
            score = 0
            text_lower = chunk.text.lower()
            for term in query_terms:
                if term in text_lower:
                    score += 1
            
            if score > 0:
                scored_chunks.append((score, chunk))
                
        # Sort by score desc
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        
        return [chunk for score, chunk in scored_chunks[:k]]

    def get_context_string(self, query: str) -> str:
        """Returns a formatted string of retrieved chunks."""
        chunks = self.retrieve(query)
        if not chunks:
            return "No relevant rules found."
            
        context = "Reference Material:\n"
        for chunk in chunks:
            context += f"--- Source: {chunk.source} (Page {chunk.page}) ---\n"
            context += f"{chunk.text[:500]}...\n\n" # Truncate for token limit safety
        return context

# Global instance
library = Library()
