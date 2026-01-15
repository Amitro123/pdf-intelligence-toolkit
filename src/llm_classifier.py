import json
import os
import warnings
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter
import google.generativeai as genai

# Suppress warnings
warnings.filterwarnings('ignore', category=FutureWarning)

class SmartClassifier:
    """
    Cost-optimized LLM classifier using frequency-based stratified sampling.
    """
    
    DEFAULT_CATEGORIES = [
        "CONTRACT", "AMENDMENT", "TERMINATION", "NDA", 
        "INVOICE", "RECEIPT", "STATEMENT", 
        "DEED", "MORTGAGE", "LEASE", "MISC"
    ]

    def __init__(self, api_key: Optional[str] = None, categories: Optional[List[str]] = None):
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
        self.categories = categories or self.DEFAULT_CATEGORIES
        
        if not self.api_key:
            print("⚠️ Warning: No API key provided for SmartClassifier.")

    def classify_batch(self, documents: List[Dict[str, Any]], 
                       doc_type_field: str = 'doc_type',
                       top_n: int = 100, 
                       tail_n: int = 50) -> Dict[str, str]:
        """
        Classifies a batch of documents using smart sampling.
        Returns a mapping of {original_type: standardized_category}.
        """
        # 1. Extract frequencies
        types = [d.get(doc_type_field, 'UNKNOWN') for d in documents]
        type_counts = Counter(types)
        sorted_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
        
        # 2. Sample
        sampled = self._sample_types(sorted_types, top_n, tail_n)
        
        # 3. Classify via LLM
        mapping = {}
        if self.api_key:
            mapping = self._call_llm(sampled)
        
        # 4. Fallback/Fill remaining
        return self._fill_missing(mapping, sorted_types)

    def _sample_types(self, sorted_types: List[Tuple[str, int]], top_n: int, tail_n: int) -> Dict[str, int]:
        """Stratified sampling strategy."""
        sampled = {}
        # Top N
        for dt, count in sorted_types[:top_n]:
            sampled[dt] = count
            
        # Tail sampling
        tail = sorted_types[top_n:]
        if tail:
            step = max(1, len(tail) // tail_n)
            for i in range(0, len(tail), step):
                if len(sampled) >= top_n + tail_n:
                    break
                dt, count = tail[i]
                sampled[dt] = count
                
        return sampled

    def _call_llm(self, samples: Dict[str, int]) -> Dict[str, str]:
        """Generates prompt and calls Gemini."""
        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        prompt = self._build_prompt(samples)
        
        try:
            response = model.generate_content(
                prompt,
                generation_config={'temperature': 0.1, 'response_mime_type': 'application/json'}
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"❌ Classification failed: {e}")
            return {}

    def _build_prompt(self, samples: Dict[str, int]) -> str:
        return f"""
        Classify these document types into the following categories:
        {', '.join(self.categories)}

        Input (JSON with frequencies):
        {json.dumps(samples, indent=2)}

        Return ONLY a JSON object: {{"doc_type": "CATEGORY"}}
        """

    def _fill_missing(self, mapping: Dict[str, str], all_types: List[Tuple[str, int]]) -> Dict[str, str]:
        """Heuristic fallback for any types not classified by LLM."""
        for dt, _ in all_types:
            if dt not in mapping:
                mapping[dt] = "MISC" # Default fallback
        return mapping
