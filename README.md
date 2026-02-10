# PDF Image Comparison API

A FastAPI-based service to compare images between two PDF files on their first page.

## Prerequisites
- Python 3.8+
- PyMuPDF
- Pillow
- ImageHash
- FastAPI & Uvicorn

## Installation
```bash
pip install -r requirements.txt
```

## Usage
1. Start the API:
   ```bash
   python main.py
   ```
2. Compare two PDFs using `curl`:
   ```bash
   curl -X POST "http://127.0.0.1:8000/compare" \
        -H "accept: application/json" \
        -H "Content-Type: multipart/form-data" \
        -F "file1=@path/to/v1.pdf" \
        -F "file2=@path/to/v2.pdf"
   ```

## API Schema
The response includes:
- `image_id`: Unique identifier for the matched image pair.
- `diff_type`: One of `exactly_the_same`, `modified`, `moved`, `added`, `removed`.
- `original_position`: Bounding box `(x0, y0, x1, y1)` in file1.
- `new_position`: Bounding box `(x0, y0, x1, y1)` in file2.
- `similarity_score`: Confidence score based on perceptual hashing.
