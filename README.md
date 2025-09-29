🩺 AI-Powered Medical Report Simplifier
📌 Overview

This project extracts, normalizes, and simplifies medical reports to produce patient-friendly summaries.

Handles scanned images (OCR), PDFs, and plain text medical reports.

Extracts test names, values, and units → normalizes them → generates simple explanations.

Provides results in structured JSON with a summary.

No hallucination guardrail → only tests found in the input are returned.

📂 Folder Structure
medical-report-simplifier/
│
├── backend/
│ ├── node/ # Node.js Express proxy
│ │ ├── routes/
│ │ │ └── reportRoutes.js
│ │ ├── controllers/
│ │ │ └── reportController.js
│ │ ├── middlewares/
│ │ │ └── uploadMiddleware.js
│ │ ├── app.js
│ │ └── package.json
│ │
│ └── python/ # Python FastAPI service
│ ├── ocr/ocr_utils.py
│ ├── extraction/extract_utils.py
│ ├── normalization/normalize_utils.py
│ ├── summarizer/summary_utils.py
│ ├── service.py
│ └── requirements.txt
│
├── frontend/
│ ├── index.html # Simple UI for upload & result
│ ├── style.css
│ └── app.js
│
├── data/sample_reports/ # Example reports (text & images)
│
└── README.md

⚙️ Setup Instructions

1. Install dependencies
   Python service
   cd backend/python
   py -3 -m venv venv
   venv\Scripts\Activate.ps1
   python -m ensurepip --upgrade
   python -m pip install --upgrade pip setuptools wheel
   python -m pip install -r requirements.txt

Node service
cd backend/node
npm install

2. Run services
   Start Python FastAPI service
   cd backend/python
   venv\Scripts\activate
   uvicorn backend.python.service:app --host 0.0.0.0 --port 8001

Start Node.js Express server
cd backend/node
npm start

Node runs on http://localhost:8000

Python runs on http://localhost:8001

3. Run Frontend

Open the file directly in browser:

frontend/index.html

(or use Live Server in VS Code)

📝 Usage

Upload a text, PDF, or image report.

Backend processes the file:

OCR if it’s an image/PDF.

Regex extraction for tests, values, and units.

Normalization against reference ranges.

Summary generation (template-based).

Response returned as JSON + summary.

📊 Example Inputs & Outputs
Input: Kidney Function Test (text)
Creatinine: 1.8 mg/dL (High)
Urea: 55 mg/dL (High)
Sodium: 150 mmol/L (High)
Potassium: 3.0 mmol/L (Low)
Calcium: 9.2 mg/dL (Normal)

Output (JSON)
{
"tests": [
{ "name": "Creatinine", "value": 1.8, "unit": "mg/dL", "status": "high", "ref_range": {"low":0.7,"high":1.3}},
{ "name": "Urea", "value": 55, "unit": "mg/dL", "status": "high", "ref_range": {"low":10,"high":50}},
{ "name": "Sodium", "value": 150, "unit": "mmol/L", "status": "high", "ref_range": {"low":135,"high":145}},
{ "name": "Potassium", "value": 3.0, "unit": "mmol/L", "status": "low", "ref_range": {"low":3.5,"high":5.0}},
{ "name": "Calcium", "value": 9.2, "unit": "mg/dL", "status": "normal", "ref_range": {"low":8.5,"high":10.5}}
],
"summary": "High creatinine, high urea, high sodium, and low potassium. Calcium is normal.",
"status": "ok"
}

Input: Thyroid Profile (text)
TSH: 6.5 uIU/mL (High)
T3: 80 ng/dL (Low)
T4: 4.2 ug/dL (Low)

Output
{
"tests": [
{ "name": "TSH", "value": 6.5, "unit": "uIU/mL", "status": "high", "ref_range": {"low":0.4,"high":4.0}},
{ "name": "T3", "value": 80, "unit": "ng/dL", "status": "low", "ref_range": {"low":100,"high":200}},
{ "name": "T4", "value": 4.2, "unit": "ug/dL", "status": "low", "ref_range": {"low":5.0,"high":12.0}}
],
"summary": "High TSH with low T3 and T4 suggests an underactive thyroid profile.",
"status": "ok"
}

⚠️ Guardrail

If input text/image does not contain structured lab tests → output:

{
"status": "unprocessed",
"reason": "hallucinated tests not present in input"
}

✅ What Works

Text file input → correct JSON + summary.

OCR on some clear images.

Normalization with ranges & statuses.

Guardrail to avoid hallucinations.

🚧 Known Issues

OCR may fail on blurry or complex reports.

Needs system-level Tesseract installed (tesseract-ocr).

Limited test mappings → extend normalize_utils.py for more tests.
