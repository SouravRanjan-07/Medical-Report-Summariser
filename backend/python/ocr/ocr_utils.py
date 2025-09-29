import logging

logger = logging.getLogger(__name__)

def ocr_image_bytes(image_bytes):
    """Run Tesseract OCR on image bytes and return extracted text."""
    try:
        import pytesseract
        from PIL import Image
        import io
        
        img = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(img)
        return text
    except ImportError:
        logger.error('Tesseract OCR not available. Please install Tesseract OCR for image processing.')
        return ''
    except Exception as e:
        logger.exception('OCR failed')
        return ''
