"""Image processing utilities for OCR and metadata extraction."""
import io
import base64
from typing import Dict, Any, List
from PIL import Image
import pytesseract

class ImageProcessor:
    """Service for processing uploaded images."""
    
    @staticmethod
    def extract_image_info(image_bytes: bytes) -> Dict[str, Any]:
        """
        Extract basic metadata from image bytes.
        Returns dictionary with width, height, format, and size.
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
            return {
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "mode": image.mode,
                "size_bytes": len(image_bytes)
            }
        except Exception as e:
            return {"error": f"Failed to process image: {str(e)}"}
    
    @staticmethod
    def extract_text_ocr(image_bytes: bytes) -> str:
        """
        Extract text from image using OCR.
        Returns extracted text as string.
        Note: Requires tesseract to be installed on system.
        """
        try:
            image = Image.open(io.BytesIO(image_bytes))
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            return f"OCR failed: {str(e)}. Please install tesseract: apt-get install tesseract-ocr"
    
    @staticmethod
    def process_multiple_images(image_files: List[bytes]) -> List[Dict[str, Any]]:
        """
        Process multiple images and return combined results.
        """
        results = []
        for i, image_bytes in enumerate(image_files):
            info = ImageProcessor.extract_image_info(image_bytes)
            text = ImageProcessor.extract_text_ocr(image_bytes)
            
            results.append({
                "image_index": i,
                "metadata": info,
                "extracted_text": text
            })
        
        return results
    
    @staticmethod
    def images_to_base64(image_files: List[bytes]) -> List[str]:
        """Convert image bytes to base64 strings for LLM processing."""
        base64_images = []
        for image_bytes in image_files:
            base64_str = base64.b64encode(image_bytes).decode('utf-8')
            base64_images.append(base64_str)
        return base64_images

# Global image processor instance
image_processor = ImageProcessor()