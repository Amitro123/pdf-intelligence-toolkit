# Sample Data

This folder is where you place your PDF documents for processing.

## Getting Started

1. **Add your PDFs** to this folder
2. **Run the pipeline:**
   ```bash
   python src/process_documents.py --input sample_data/
   ```

### Supported Document Types
The pipeline works with any PDF containing structured text:
- Contracts
- Invoices
- Receipts
- Legal documents
- Property records
- Medical records

### Example Structure
```
sample_data/
├── contract_001.pdf
├── contract_002.pdf
└── invoice_2024_01.pdf
```

### Privacy Note
This folder is gitignored - your documents stay private.
