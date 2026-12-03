Receipt & Barcode Ingestion Service

This service is part of the AI-Enabled Smart Grocery List & Inventory Management System.

Features

- Receipt image text extraction using Tesseract OCR.
- Receipt text parsing to identify item descriptions and amounts.
- Demo barcode lookup using a sample product catalogue.
- FastAPI endpoints for integration with the main application.

Run locally

Install dependencies:

pip install -r requirements.txt

Start the API:

uvicorn main:app --reload --port 8001

Open the API documentation:

"http://127.0.0.1:8001/docs"

Important

OCR requires the Tesseract OCR engine to be installed separately. The barcode catalogue contains sample entries and is not a live product database.
