# FastAPI service that accepts a file, runs OCR/extraction/normalization/summarization,
# and returns structured JSON.
import uvicorn
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
import logging
import os
from ocr.ocr_utils import ocr_image_bytes
from extraction.extract_utils import extract_tests_from_text
from normalization.normalize_utils import normalize_test_line
from summarizer.summary_utils import summarize_normalized_tests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('medical_service')

app = FastAPI(title='Medical Report Simplifier')

@app.post('/process')
async def process_file(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        # Determine type by filename/content-type
        filename = file.filename or ''
        text = ''
        # If it's a text file or has plain text extension, use raw text
        if filename.lower().endswith(('.txt', '.md')) or file.content_type.startswith('text'):
            text = contents.decode(errors='ignore')
        else:
            # Try OCR (images and PDFs). For PDFs this minimal implementation will attempt to treat
            # them as images; for robust PDF handling add pdf2image/poppler in deployment.
            text = ocr_image_bytes(contents)

        # Extraction
        tests_raw, confidence = extract_tests_from_text(text)

        # Guardrail: if no tests found, return unprocessed
        if not tests_raw:
            return JSONResponse(status_code=200, content={
                'status': 'unprocessed',
                'reason': 'hallucinated tests not present in input',
                'tests_raw': [],
                'confidence': confidence
            })

        # Normalization
        normalized_tests = []
        norm_confidences = []
        for tr in tests_raw:
            out = normalize_test_line(tr)
            if out:
                norm, conf = out
                normalized_tests.append(norm)
                norm_confidences.append(conf)
            # if normalization fails for a line, we skip it to avoid hallucination

        if not normalized_tests:
            return JSONResponse(status_code=200, content={
                'status': 'unprocessed',
                'reason': 'could not normalize any extracted tests',
                'tests_raw': tests_raw,
                'confidence': confidence
            })

        # Summarization
        summary_obj = summarize_normalized_tests(normalized_tests)

        final = {
            'status': 'ok',
            'tests_raw': tests_raw,
            'confidence': confidence,
            'tests': normalized_tests,
            'normalization_confidence': round(sum(norm_confidences)/len(norm_confidences), 2) if norm_confidences else 0.0,
            'summary': summary_obj.get('summary'),
            'explanations': summary_obj.get('explanations')
        }
        return JSONResponse(status_code=200, content=final)
    except Exception as e:
        logger.exception('Processing failed')
        return JSONResponse(status_code=500, content={'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    # For local testing: uvicorn run
    uvicorn.run('service:app', host='0.0.0.0', port=8001, reload=False)
