import re
import pdfplumber
import io
from datetime import datetime
from typing import List, Dict, Optional
from data import Claim

def extract_text_from_pdf(pdf_bytes) -> Optional[str]:
    """Extract text from PDF using pdfplumber first, then OCR fallback if needed."""
    try:
        pdf_file = io.BytesIO(pdf_bytes)
        with pdfplumber.open(pdf_file) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            
            if text.strip():
                return text
    except Exception as e:
        print(f"pdfplumber extraction failed: {e}")
    
    # OCR fallback
    try:
        from pdf2image import convert_from_bytes
        from PIL import Image
        import pytesseract
        
        images = convert_from_bytes(pdf_bytes)
        text = ""
        for image in images:
            ocr_text = pytesseract.image_to_string(image)
            text += ocr_text + "\n"
        
        if text.strip():
            return text
    except ImportError:
        print("OCR fallback not available (missing pdf2image, pytesseract, or system dependencies)")
    except Exception as e:
        print(f"OCR extraction failed: {e}")
    
    return None

def extract_claims_from_text(text: str) -> List[Claim]:
    """Extract claims from raw text using regex patterns."""
    claims = []
    now = datetime.now()
    
    # Pattern for order ID (e.g., "order 1024", "ORD-1024")
    order_pattern = r'(?:order|ORD)[\s-]?(\d{4})'
    order_matches = re.findall(order_pattern, text, re.IGNORECASE)
    if order_matches:
        claims.append(Claim(
            field="order_id",
            source="Uploaded Document",
            value=f"ORD-{order_matches[0]}",
            timestamp=now,
            base_authority=0.7,
            verified=True
        ))
    
    # Pattern for quantity (e.g., "quantity: 1200", "qty 1200")
    quantity_pattern = r'(?:quantity|qty)[\s:]+(\d{1,5})'
    quantity_matches = re.findall(quantity_pattern, text, re.IGNORECASE)
    if quantity_matches:
        claims.append(Claim(
            field="quantity",
            source="Uploaded Document",
            value=int(quantity_matches[0]),
            timestamp=now,
            base_authority=0.7,
            verified=True
        ))
    
    # Pattern for delivery date (e.g., "deliver by 2026-08-27", "delivery date: 2026/08/27")
    date_pattern = r'(?:deliver|delivery|due)[\s\w]+by[\s:]+(\d{4}[-/]\d{2}[-/]\d{2})'
    date_matches = re.findall(date_pattern, text, re.IGNORECASE)
    if date_matches:
        # Normalize date format
        date_str = date_matches[0].replace('/', '-')
        claims.append(Claim(
            field="delivery_date",
            source="Uploaded Document",
            value=date_str,
            timestamp=now,
            base_authority=0.7,
            verified=True
        ))
    
    # Pattern for price (e.g., "price: 470", "cost $470")
    price_pattern = r'(?:price|cost|amount)[\s:$]+(\d{2,4})(?:\.\d{2})?'
    price_matches = re.findall(price_pattern, text, re.IGNORECASE)
    if price_matches:
        claims.append(Claim(
            field="price",
            source="Uploaded Document",
            value=int(price_matches[0]),
            timestamp=now,
            base_authority=0.7,
            verified=True
        ))
    
    return claims

def extract_claims_from_pdf(pdf_bytes) -> tuple[List[Claim], str]:
    """Main extraction function: returns claims and status message."""
    text = extract_text_from_pdf(pdf_bytes)
    
    if not text:
        return [], "Failed to extract text from PDF. The file may be a scanned image without OCR dependencies installed."
    
    claims = extract_claims_from_text(text)
    
    if not claims:
        return [], "No recognizable claims found in PDF text. The document may not contain matching patterns."
    
    return claims, f"Successfully extracted {len(claims)} claim(s) from document"
