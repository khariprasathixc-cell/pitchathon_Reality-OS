# RealityOS - Business Data Reconciliation MVP

An adaptive trust learning system for reconciling conflicting business information across data sources, specifically designed for ACME Motors Pvt Ltd.

## Key Differentiators

**1. Direct Document Ingestion vs. Legacy Tools**
Unlike traditional MDM solutions (Palantir, Informatica-style) that require pre-structured, clean data, RealityOS can pull claims directly from raw uploaded documents (PDFs, emails, etc.). This means no manual data entry or preprocessing is required - simply upload a document and the system extracts relevant business claims automatically.

**2. Adaptive Trust Learning vs. Static Rules**
Traditional reconciliation tools use fixed trust rules configured once by humans and never updated. RealityOS continuously learns which sources to trust based on human-confirmed outcomes. When you confirm a source as correct, the system adjusts its trust weight for that source automatically, making the system smarter over time without manual reconfiguration.

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Streamlit app:
```bash
streamlit run app.py
```

## System Dependencies (Optional OCR Fallback)

The demo uses text-based PDFs that work with direct text extraction. However, if you want to test the OCR fallback for scanned/image-based PDFs, you'll need to install:

- **Windows:** Install Tesseract-OCR from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
- **Linux:** `sudo apt-get install tesseract-ocr poppler-utils`
- **macOS:** `brew install tesseract poppler`

The OCR path is optional - the app will gracefully degrade if these dependencies aren't available.

## How to Use

1. **View Orders**: The dashboard shows 5 pre-seeded orders with various conflict scenarios
2. **Check Conflicts**: Expand each order to see detected conflicts, evidence, and system verdicts
3. **Confirm Sources**: Click "Confirm" buttons to validate correct sources and watch trust levels adapt
4. **Upload Documents**: Use the file uploader to add new claims from PDFs to existing orders
5. **Watch Trust Adapt**: Observe the Source Trust Levels chart update as you confirm outcomes

## Sample Documents

The `/sample_docs` folder contains two demo PDFs:
- `customer_email_ord1024.pdf` - Customer email confirming quantity: 1200
- `supplier_po_ord1042.pdf` - Supplier PO with delivery date: 2026-08-28

These are guaranteed to work with the regex-based extractor.

## Features

- **Conflict Detection**: Automatically identifies conflicting values across data sources
- **Fulfillment Risk Analysis**: Cross-field validation (quantity vs inventory vs supplier capacity)
- **Adaptive Trust**: Source authority adjusts based on confirmed outcomes
- **Document Extraction**: Lightweight PDF text extraction with OCR fallback
- **Real-time Updates**: Uploads and confirmations immediately affect the analysis
- **Operational Health**: Overall system health score across all orders

## Order Scenarios

- **ORD-1024**: Critical - Quantity conflict + inventory shortfall + supplier capacity exceeded
- **ORD-1031**: Normal - No conflicts, all sources agree
- **ORD-1042**: Medium - Delivery date conflict (ERP outdated vs fresher sources)
- **ORD-1050**: Medium - Price conflict across multiple sources
- **ORD-1061**: Normal - Minor/no real conflicts

## Technical Details

- **No API Keys**: Fully offline, no external network calls
- **Session-Based**: Uses Streamlit session state (no database required)
- **Deterministic**: No LLM calls - all logic is rule-based
- **Lightweight**: Designed for live demo performance

## File Structure

```
Reality/
├── app.py                 # Streamlit dashboard
├── data.py                # Seeded orders and claim structures
├── engine.py              # Conflict detection and risk scoring
├── extractor.py           # PDF text extraction and OCR fallback
├── trust_store.py        # Adaptive trust tracking
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── sample_docs/          # Sample PDFs for demo
    ├── customer_email_ord1024.pdf
    └── supplier_po_ord1042.pdf
```
