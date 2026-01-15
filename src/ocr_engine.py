import re
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from typing import Optional
import logging

class OCREngine:
    """
    Wrapper for Tesseract OCR with a 7-phase cleanup pipeline for 
    historical and low-quality documents.
    """
    
    def __init__(self, tesseract_cmd: Optional[str] = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            
    def extract_text(self, pdf_path: str) -> str:
        """
        Convert PDF to images and extract text using Tesseract.
        """
        try:
            images = convert_from_path(pdf_path)
            full_text = ""
            
            for i, image in enumerate(images):
                text = pytesseract.image_to_string(image)
                full_text += f"\n--- Page {i+1} ---\n{text}"
                
            return self.clean_text(full_text)
            
        except Exception as e:
            logging.error(f"OCR failed for {pdf_path}: {e}")
            return ""

    def clean_text(self, text: str) -> str:
        """
        7-Phase Surgical Cleanup Pipeline.
        Removes OCR artifacts, fixes spacing, and normalizes legal terms.
        """
        
        # Phase 1: Aggressive Noise Stripping
        text = re.sub(r'([a-z])\1{3,}', r'\1\1', text)  # "eeee" -> "ee"
        text = re.sub(r'([_\-\.]){4,}', ' ', text)  # "____" -> space
        
        # Phase 2: Date Correction
        # Fix "19 92" -> "1992"
        text = re.sub(r'\b(19|20)\s+(\d{2})\b', r'\1\2', text)
        
        # Phase 3: Ordinal Repair
        # "2th day" -> "2nd day" (Generic fix)
        text = re.sub(r'\b1th\b', '1st', text)
        text = re.sub(r'\b2th\b', '2nd', text)
        text = re.sub(r'\b3th\b', '3rd', text)

        # Phase 4: Legal Term Recovery
        # Normalize common headers
        text = re.sub(r'[^\w\s]*WARRANTY\s+DEED[^\w\s]*', 'WARRANTY DEED', text, flags=re.IGNORECASE)
        text = re.sub(r'[^\w\s]*DEED\s+OF\s+TRUST[^\w\s]*', 'DEED OF TRUST', text, flags=re.IGNORECASE)
        text = re.sub(r'[^\w\s]*QUIT\s+CLAIM[^\w\s]*', 'QUIT CLAIM', text, flags=re.IGNORECASE)

        # Phase 5: Whitespace Normalization
        text = re.sub(r' {2,}', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Phase 6: Seal Normalization
        text = re.sub(r'\(SEAL\)|\[SEAL\]|\(LOCUS SIGILLI\)', '[SEAL]', text, flags=re.IGNORECASE)

        # Phase 7: Final Formatting
        # Add proper spacing after punctuation
        text = re.sub(r'([.!?])([A-Z])', r'\1 \2', text)
        
        return text.strip()
