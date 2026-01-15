import json
import os
import re
from pathlib import Path
from html import escape
from typing import Dict, Any, List

class Visualizer:
    """
    Generates interactive HTML visualizations for extracted document entities.
    """
    
    def __init__(self, output_dir: str = "output/visualizations"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_html(self, doc_name: str, ocr_text: str, entities: List[Dict[str, Any]]) -> str:
        """
        Create a standalone HTML file with interactive highlights.
        """
        # Clean text for display
        cleaned_text = escape(ocr_text)
        js_safe_text = cleaned_text.replace('`', '\\`').replace('\n', '\\n')
        
        entities_json = json.dumps(entities)
        
        # Build Legend
        unique_classes = sorted(list(set(e.get('class', 'unknown') for e in entities)))
        legend_html = ""
        for cls in unique_classes:
            legend_html += f'<span class="legend-item"><span class="legend-swatch highlight-{cls}"></span>{cls.title()}</span> '

        html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LangExtract: {doc_name}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Roboto+Mono&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Inter', sans-serif; background: #f8f9fa; padding: 20px; }}
        .header {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); margin-bottom: 20px; }}
        .legend {{ margin-top: 10px; }}
        .legend-item {{ display: inline-flex; align-items: center; margin-right: 15px; font-size: 14px; }}
        .legend-swatch {{ width: 16px; height: 16px; border-radius: 4px; margin-right: 6px; }}
        
        .document-container {{ background: white; padding: 40px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); font-family: 'Roboto Mono', monospace; line-height: 1.8; white-space: pre-wrap; }}
        
        /* Highlight colors */
        .highlight-party {{ background-color: #e3f2fd; border-bottom: 2px solid #2196f3; }}
        .highlight-date {{ background-color: #fff3e0; border-bottom: 2px solid #ff9800; }}
        .highlight-amount {{ background-color: #e8f5e9; border-bottom: 2px solid #4caf50; }}
        .highlight-unknown {{ background-color: #f5f5f5; border-bottom: 2px solid #9e9e9e; }}
        
        .highlight {{ cursor: pointer; transition: all 0.2s; }}
        .highlight:hover {{ filter: brightness(0.95); }}
        .highlight.active {{ outline: 2px solid #2196f3; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>{doc_name}</h1>
        <div class="legend">{legend_html}</div>
    </div>
    
    <div class="document-container" id="docText"></div>

    <script>
        const text = `{js_safe_text}`;
        const entities = {entities_json};
        
        function render() {{
            const container = document.getElementById('docText');
            let html = text.replace(/\\n/g, '<br>');
            
            // Simple highlighting logic (generic)
            // In a real app, strict offsets are better. Here we maintain the simple fuzzy match logic for demo.
            entities.forEach(e => {{
                const val = e.value;
                if (!val) return;
                const cls = e.class || 'unknown';
                
                // Escape special regex chars
                const escapedVal = val.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&');
                const regex = new RegExp(escapedVal, 'g');
                
                html = html.replace(regex, `<span class="highlight highlight-${{cls}}" title="${{e.type}}">${{val}}</span>`);
            }});
            
            container.innerHTML = html;
        }}
        
        render();
    </script>
</body>
</html>
        """
        
        output_path = self.output_dir / f"{doc_name}.html"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_template)
            
        print(f"Generated {output_path}")
        return str(output_path)

if __name__ == "__main__":
    # Generate Sample
    viz = Visualizer()
    sample_text = "This CONTRACT is made this 5th day of January, 2024 between ACME CORP (Seller) and JOHN DOE (Buyer)."
    sample_entities = [
        {"class": "party", "value": "ACME CORP", "type": "Organization"},
        {"class": "party", "value": "JOHN DOE", "type": "Person"},
        {"class": "date", "value": "January, 2024", "type": "Date"}
    ]
    viz.generate_html("sample_viz", sample_text, sample_entities)
