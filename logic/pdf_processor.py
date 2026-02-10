import fitz  # PyMuPDF
from PIL import Image
import io
from typing import List, Dict, Any
from utils.logger import logger

class PDFImageExtractor:
    def __init__(self, pdf_stream: bytes):
        try:
            self.doc = fitz.open(stream=pdf_stream, filetype="pdf")
        except Exception as e:
            logger.error(f"Failed to open PDF: {e}")
            raise ValueError("Invalid PDF file")

    def extract_from_first_page(self) -> List[Dict[str, Any]]:
        if len(self.doc) == 0:
            logger.warning("PDF has no pages")
            return []

        page = self.doc[0]
        image_list = page.get_images(full=True)
        extracted_images = []

        logger.info(f"Page get_images found: {len(image_list)} items")

        for idx, img in enumerate(image_list):
            xref = img[0]
            base_image = self.doc.extract_image(xref)
            if not base_image:
                logger.warning(f"Failed to extract image at xref {xref}")
                continue

            # Find where this image is used on the page
            rects = page.get_image_rects(xref)
            if not rects:
                logger.info(f"Image xref {xref} has no rects on page 0")
                continue
            
            # Use the first rect found
            rect = rects[0]

            extracted_images.append({
                "index": idx,
                "xref": xref,
                "bbox": [rect.x0, rect.y0, rect.x1, rect.y1],
                "ext": base_image["ext"],
                "image_bytes": base_image["image"],
                "width": base_image["width"],
                "height": base_image["height"]
            })
            
        logger.info(f"Extracted {len(extracted_images)} images from page 1")
        return extracted_images

    def __del__(self):
        if hasattr(self, 'doc'):
            self.doc.close()
