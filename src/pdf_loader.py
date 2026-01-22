import pypdf
from typing import List
import os

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts text from a PDF file.
    
    Args:
        pdf_path: Absolute path to the PDF file.
        
    Returns:
        Extracted text as a single string.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at: {pdf_path}")
    
    text_content = []
    try:
        reader = pypdf.PdfReader(pdf_path)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_content.append(text)
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF {pdf_path}: {e}")
        
    return "\n".join(text_content)

def load_pdfs(pdf_paths: List[str]) -> str:
    """
    Loads multiple PDFs and combines their content.
    
    Args:
        pdf_paths: List of absolute paths to PDF files.
        
    Returns:
        Combined text content with headers indicating source files.
    """
    combined_text = ""
    for path in pdf_paths:
        filename = os.path.basename(path)
        try:
            content = extract_text_from_pdf(path)
            combined_text += f"\n\n--- START OF FILE: {filename} ---\n"
            combined_text += content
            combined_text += f"\n--- END OF FILE: {filename} ---\n"
        except Exception as e:
            print(f"Warning: Could not load {filename}: {e}")
            
    return combined_text
