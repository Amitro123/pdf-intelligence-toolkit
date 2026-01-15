import argparse
import os
import glob
from pathlib import Path
from ocr_engine import OCREngine
from entity_extractor import EntityExtractor
from llm_classifier import SmartClassifier
from visualize import Visualizer

def main():
    parser = argparse.ArgumentParser(description="LangExtract OCR Pipeline")
    parser.add_argument("--input", "-i", type=str, required=True, help="Input directory containing PDFs")
    parser.add_argument("--output", "-o", type=str, default="output", help="Output directory")
    parser.add_argument("--visualize", "-v", action="store_true", help="Generate HTML visualizations")
    
    args = parser.parse_args()
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    # Initialize Components
    ocr = OCREngine()
    extractor = EntityExtractor()
    classifier = SmartClassifier()
    visualizer = Visualizer(output_dir=str(output_dir / "viz"))
    
    # Find PDFs
    pdf_files = list(input_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDFs found in {input_dir}")
        return

    results = []
    
    print(f"🚀 Processing {len(pdf_files)} documents...")
    
    for pdf_path in pdf_files:
        print(f"\n📄 Processing {pdf_path.name}...")
        
        # 1. OCR & Cleanup
        text = ocr.extract_text(str(pdf_path))
        if not text:
            print("   ⚠️ OCR returned empty text")
            continue
            
        print(f"   ✓ Extracted {len(text)} chars")
        
        # 2. Entity Extraction
        entities = extractor.extract_entities(text)
        print(f"   ✓ Extracted {sum(len(v) for v in entities.values())} entities")
        
        # 3. Visualization
        if args.visualize:
            # Flatten entities for visualizer
            viz_entities = []
            for category, items in entities.items():
                for item in items:
                    viz_entities.append({
                        "class": category[:-1] if category.endswith('s') else category, # simple plural->singular
                        "value": item,
                        "type": category.title()
                    })
            
            viz_path = visualizer.generate_html(pdf_path.name, text, viz_entities)
            print(f"   ✓ Visualization saved to {viz_path}")
            
        results.append({
            "filename": pdf_path.name,
            "text_length": len(text),
            "entities": entities
        })
        
    # 4. Batch Classification
    print("\n🧠 Running Batch Classification...")
    doc_dicts = [{"doc_type": "UNKNOWN", "filename": r["filename"]} for r in results] # Mocking doc_type for classifier
    
    # In a real scenario, we might extract a 'doc_type' from text first, or send text snippet.
    # For now, we simulate the classifier flow.
    # classifier.classify_batch(...)
    
    print("\n✅ Pipeline Complete!")

if __name__ == "__main__":
    main()
