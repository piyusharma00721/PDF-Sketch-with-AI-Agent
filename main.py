# Project: Transformer Spec-to-Sketch Generator
# Structure: PDF Parser → Spec Extractor → SVG Generator → FastAPI Service

# --- Directory Structure ---
# transformer_sketch_ai/
# ├─ main.py  <-- FastAPI entrypoint
# ├─ pdf_parser.py
# ├─ spec_extractor.py
# ├─ svg_generator.py
# ├─ templates/
# │   └─ transformer_base.svg
# ├─ static/
# │   └─ outputs/
# └─ requirements.txt


# --- main.py ---
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import uuid
from pdf_parser import extract_text_from_pdf
from spec_extractor import extract_specs_from_text
from gemini_svg_generator import generate_transformer_svg
import os
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")  # Set this in your shell or .env

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    contents = await file.read()
    file_path = f"temp_{uuid.uuid4()}.pdf"
    with open(file_path, 'wb') as f:
        f.write(contents)

    text = extract_text_from_pdf(file_path)
    spec = extract_specs_from_text(text)
    output_path = generate_transformer_svg(spec, GEMINI_API_KEY)

    os.remove(file_path)
    return FileResponse(output_path, media_type="image/svg+xml")








