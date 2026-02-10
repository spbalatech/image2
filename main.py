from fastapi import FastAPI, UploadFile, File, HTTPException
from utils.logger import logger
from logic.pdf_processor import PDFImageExtractor
from logic.image_comparator import ImageComparator
from schemas.comparison import ComparisonResponse
import uvicorn

app = FastAPI(
    title="PDF Image Comparison API",
    description="API to compare images on the first page of two PDF files, ignoring text content."
)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/compare", response_model=ComparisonResponse)
async def compare_pdfs(
    file1: UploadFile = File(...),
    file2: UploadFile = File(...)
):
    logger.info(f"Received comparison request for {file1.filename} and {file2.filename}")
    
    # 1. Validation for file format
    if not file1.filename.lower().endswith(".pdf") or not file2.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Read file contents
        content1 = await file1.read()
        content2 = await file2.read()
        
        # 2. Extract images
        extractor1 = PDFImageExtractor(content1)
        extractor2 = PDFImageExtractor(content2)
        
        images1 = extractor1.extract_from_first_page()
        images2 = extractor2.extract_from_first_page()
        
        # 3. Compare images
        comparator = ImageComparator()
        diffs = comparator.compare(images1, images2)
        
        logger.info(f"Comparison completed successfully: {len(diffs)} differences found.")
        
        return ComparisonResponse(
            filename1=file1.filename,
            filename2=file2.filename,
            differences=diffs,
            total_images_v1=len(images1),
            total_images_v2=len(images2)
        )
        
    except ValueError as ve:
        logger.error(f"Validation error: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Unexpected error during processing: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An error occurred while processing the PDFs")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
