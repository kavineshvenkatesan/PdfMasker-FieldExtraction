# AI PDF Masking and Extraction

## Setup (Windows)
1. Install Python 3.14 and Tesseract (C:\Program Files\Tesseract-OCR).
2. py -3.14 -m venv .venv
3. .\.venv\Scripts\python.exe -m pip install -r requirements.txt
4. Create a .env file containing GEMINI_API_KEY=your_key

## Run
-- .\.venv\Scripts\python.exe -m streamlit run app.py

## Limitations
- OCR can miss handwriting or poor-quality scans, so check the output.
- Text inside small images on readable pages is not masked.
- Document text is sent to Google Gemini.
