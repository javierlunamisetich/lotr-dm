import pypdf
from typing import List
import os

from dataclasses import dataclass

@dataclass
class DocumentChunk:
    text: str
    source: str
    page: int

def extract_chunks_from_pdf(pdf_path: str) -> List[DocumentChunk]:
    """
    Extracts text chunks from a PDF file.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at: {pdf_path}")
    
    chunks = []
    try:
        reader = pypdf.PdfReader(pdf_path)
        filename = os.path.basename(pdf_path)
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                # Simple chunking by page for now
                chunks.append(DocumentChunk(text, filename, i + 1))
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF {pdf_path}: {e}")
        
    return chunks

def load_pdfs(pdf_paths: List[str]) -> List[DocumentChunk]:
    """
    Loads multiple PDFs and returns a list of chunks.
    """
    all_chunks = []
    for path in pdf_paths:
        try:
            chunks = extract_chunks_from_pdf(path)
            all_chunks.extend(chunks)
        except Exception as e:
            print(f"Warning: Could not load {path}: {e}")
            
    return all_chunks
