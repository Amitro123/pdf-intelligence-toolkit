from typing import Dict, Any, List, Optional
import os

class EntityExtractor:
    """
    Extracts structured entities from text using Google's LangExtract 
    or fallback heuristics.
    """
    
    def __init__(self, schema: Optional[Dict[str, List[str]]] = None):
        self.schema = schema or {
            "parties": ["grantor", "grantee", "lender", "borrower"],
            "dates": ["execution_date", "recording_date"],
            "amounts": ["consideration", "loan_amount"],
            "location": ["county", "state", "address"]
        }
        
        try:
            import langextract
            self.backend = "langextract"
        except ImportError:
            self.backend = "heuristic"
            # print("⚠️ LangExtract not found. Using heuristic fallback.")

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract entities from the provided text.
        """
        if self.backend == "langextract":
            return self._extract_with_langextract(text)
        else:
            return self._extract_heuristic(text)

    def _extract_with_langextract(self, text: str) -> Dict[str, Any]:
        """
        Integration with Google's LangExtract library.
        """
        from langextract import EntityGrounding
        
        # This is example usage code for the showcase
        result = EntityGrounding.extract(
            text=text,
            schema=self.schema,
            visualize=False
        )
        return result.to_dict()

    def _extract_heuristic(self, text: str) -> Dict[str, Any]:
        """
        Simple regex-based fallback for demonstration.
        """
        import re
        
        entities = {k: [] for k in self.schema.keys()}
        
        # Simple date extraction
        dates = re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', text)
        entities['dates'] = dates
        
        # Simple Amount extraction
        amounts = re.findall(r'\$\s?[\d,]+(?:\.\d{2})?', text)
        entities['amounts'] = amounts
        
        return entities
