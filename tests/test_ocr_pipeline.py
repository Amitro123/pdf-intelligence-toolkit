import unittest
from unittest.mock import MagicMock, patch
import json
import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from ocr_engine import OCREngine
from llm_classifier import SmartClassifier
from entity_extractor import EntityExtractor
from graph_analyzer import GraphAnalyzer
from visualize import Visualizer

class TestOCRPipeline(unittest.TestCase):

    def setUp(self):
        self.ocr = OCREngine()
        self.classifier = SmartClassifier(api_key="fake_key")
        self.extractor = EntityExtractor()
        self.analyzer = GraphAnalyzer()

    def test_ocr_clean_text(self):
        """Test the 7-phase cleanup logic."""
        dirty_text = """
        This is a   WARRANTY    DEED.
        Dated this 2th day of May, 19 92.
        Signed: ____
        eeeee
        """
        cleaned = self.ocr.clean_text(dirty_text)
        
        self.assertIn("WARRANTY DEED", cleaned)
        self.assertIn("2nd day", cleaned)  # Ordinal fix
        self.assertIn("1992", cleaned)     # Date fix
        self.assertNotIn("____", cleaned)  # Noise removal
        self.assertNotIn("eeeee", cleaned) # Repeated char removal

    def test_smart_classifier_sampling(self):
        """Test the frequency-based sampling strategy."""
        # Mock data: 150 items
        # 100 'COMMON', 50 'RARE'
        doc_types = [("COMMON", 100), ("RARE", 50)]
        
        # Test sampling (top_n=1 for simplicity in test)
        sampled = self.classifier._sample_types(doc_types, top_n=1, tail_n=1)
        
        self.assertIn("COMMON", sampled)
        self.assertTrue(len(sampled) <= 2)

    @patch('llm_classifier.genai.GenerativeModel')
    def test_classifier_api_call(self, mock_model_cls):
        """Test that the classifier correctly structures the API call."""
        mock_model = mock_model_cls.return_value
        mock_response = MagicMock()
        mock_response.text = '{"DEED": "SALE_DEED"}'
        mock_model.generate_content.return_value = mock_response

        mapping = self.classifier._call_llm({"DEED": 10})
        self.assertEqual(mapping, {"DEED": "SALE_DEED"})

    def test_entity_extractor_heuristic(self):
        """Test regex fallback for entity extraction."""
        text = "Sold for $100,000.00 on 01/01/2024 to John Doe."
        # Force heuristic backend
        self.extractor.backend = "heuristic"
        
        entities = self.extractor.extract_entities(text)
        
        self.assertIn("01/01/2024", entities['dates'])
        self.assertIn("$100,000.00", entities['amounts'])

    def test_graph_building(self):
        """Test graph node and edge creation."""
        records = [
            {
                "id": "doc1", 
                "parties": {"grantor": ["Alice"], "grantee": ["Bob"]},
                "date": "2024-01-01"
            },
            {
                "id": "doc2",
                "parties": {"grantor": ["Bob"], "grantee": ["Charlie"]},
                "date": "2024-02-01"
            }
        ]
        
        self.analyzer.build_graph(records, id_field="id")
        stats = self.analyzer.get_stats()
        
        # Nodes: doc1, doc2, Alice, Bob, Charlie = 5 nodes
        self.assertEqual(stats['nodes'], 5)
        # Edges: Alice->doc1, doc1->Bob, Bob->doc2, doc2->Charlie = 4 edges
        self.assertEqual(stats['edges'], 4)

    def test_visualization_generation(self):
        """Test HTML generation."""
        viz = Visualizer(output_dir="tests/output")
        entities = [{"class": "test", "value": "check", "type": "Test"}]
        path = viz.generate_html("test_doc", "Text check", entities)
        
        self.assertTrue(os.path.exists(path))
        # Cleanup
        try:
            os.remove(path)
            os.rmdir("tests/output")
        except:
            pass

if __name__ == '__main__':
    unittest.main()
