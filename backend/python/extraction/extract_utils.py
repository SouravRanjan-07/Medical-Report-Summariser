import re
import logging

logger = logging.getLogger(__name__)

# Comprehensive regex patterns to capture various medical test formats
# Examples matched:
# Hemoglobin 10.2 g/dL (Low)
# WBC 11,200 /uL (High)
# Systolic Blood Pressure 142 mmHg (High)
# Creatinine 0.98 mg/dL (Normal)

# Pattern 1: Name: value unit (status)
pattern1 = re.compile(r'([A-Za-z\s\-\(\)]{2,50}):\s*([0-9.,+-]+)\s*([/%a-zA-Z\u00B5\-^\d]*)\s*(?:\((Low|High|Normal|low|high|normal|Hgh|Lw|H|Slightly\s+High)\))?', re.IGNORECASE)

# Pattern 2: Name value unit (status) - without colon
pattern2 = re.compile(r'([A-Za-z\s\-\(\)]{2,50})\s+([0-9.,+-]+)\s+([/%a-zA-Z\u00B5\-^\d]*)\s*(?:\((Low|High|Normal|low|high|normal|Hgh|Lw|H|Slightly\s+High)\))?', re.IGNORECASE)

# Pattern 3: Blood pressure specific patterns
bp_pattern = re.compile(r'(Systolic|Diastolic|Mean\s+Arterial|Pulse\s+Pressure|Heart\s+Rate|BP|Blood\s+Pressure)\s+([0-9.,+-]+)\s*(mmHg|bpm)\s*(?:\((Low|High|Normal|low|high|normal|Hgh|Lw|H)\))?', re.IGNORECASE)

def extract_tests_from_text(text):
    """Return a list of raw test strings and a confidence estimate.

    The function:
    - Splits text into lines
    - Runs multiple regex patterns to capture name, value, unit, optional status
    - Returns raw test lines and a simple confidence based on matches/lines
    """
    if not text:
        return [], 0.0

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    tests_raw = []
    matches = 0
    
    for ln in lines:
        # Try pattern 1 first (with colon)
        m = pattern1.search(ln)
        if m:
            name = m.group(1).strip()
            value = m.group(2).strip()
            unit = (m.group(3) or '').strip()
            status = (m.group(4) or '').strip()
            reconstructed = f"{name}: {value} {unit} {('(' + status + ')') if status else ''}".strip()
            tests_raw.append(reconstructed)
            matches += 1
            continue
            
        # Try pattern 2 (without colon)
        m = pattern2.search(ln)
        if m:
            name = m.group(1).strip()
            value = m.group(2).strip()
            unit = (m.group(3) or '').strip()
            status = (m.group(4) or '').strip()
            reconstructed = f"{name} {value} {unit} {('(' + status + ')') if status else ''}".strip()
            tests_raw.append(reconstructed)
            matches += 1
            continue
            
        # Try blood pressure pattern
        m = bp_pattern.search(ln)
        if m:
            name = m.group(1).strip()
            value = m.group(2).strip()
            unit = (m.group(3) or '').strip()
            status = (m.group(4) or '').strip()
            reconstructed = f"{name} {value} {unit} {('(' + status + ')') if status else ''}".strip()
            tests_raw.append(reconstructed)
            matches += 1

    # Confidence: fraction of non-empty lines that matched (capped)
    confidence = 0.0
    if lines:
        confidence = min(0.99, max(0.0, matches / len(lines)))
    return tests_raw, round(confidence, 2)
