from fastapi import FastAPI, UploadFile, File
from PIL import Image
import pytesseract
import io
import re

app = FastAPI(
    title="Smart Grocery Ingestion API",
    description="Receipt OCR and barcode demo service"
)

# Demo barcode catalogue
BARCODES = {
    "8901058001234": {
        "name": "Milk",
        "category": "Dairy"
    },
    "8901234567890": {
        "name": "Rice",
        "category": "Grains"
    },
    "8901491100100": {
        "name": "Biscuits",
        "category": "Snacks"
    }
}

@app.get("/")
def home():
    return {
        "message": "Smart Grocery Ingestion API is running"
    }

@app.post("/scan-receipt")
async def scan_receipt(file: UploadFile = File(...)):
    image_data = await file.read()

    try:
        image = Image.open(io.BytesIO(image_data))
        extracted_text = pytesseract.image_to_string(image)

        lines = [
            line.strip()
            for line in extracted_text.splitlines()
            if line.strip()
        ]

        return {
            "status": "success",
            "extracted_text": extracted_text,
            "detected_lines": lines
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }

@app.get("/barcode/{barcode}")
def barcode_lookup(barcode: str):
    product = BARCODES.get(barcode)

    if product:
        return {
            "found": True,
            "barcode": barcode,
            "product": product
        }

    return {
        "found": False,
        "barcode": barcode,
        "message": "Product not found in demo catalogue"
    }

@app.post("/parse-receipt-text")
def parse_receipt_text(data: dict):
    text = data.get("text", "")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    detected_items = []

    for line in lines:
        match = re.search(r"(.+?)\s+(\d+(?:\.\d{1,2})?)$", line)

        if match:
            detected_items.append({
                "description": match.group(1).strip(),
                "amount": float(match.group(2))
            })

    return {
        "count": len(detected_items),
        "items": detected_items
    }
  
