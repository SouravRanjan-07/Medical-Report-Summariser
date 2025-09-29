import re
import logging

logger = logging.getLogger(__name__)

# Basic mapping of common test name variants to canonical names and reference ranges.
# NOTE: These ranges are illustrative; in a real system they'd come from a validated dataset.
MAPPINGS = {
    'hemoglobin': {
        'canonical': 'Hemoglobin',
        'unit': 'g/dL',
        'ref_range': {'low': 12.0, 'high': 15.0}
    },
    'hb': {
        'canonical': 'Hemoglobin',
        'unit': 'g/dL',
        'ref_range': {'low': 12.0, 'high': 15.0}
    },
    'wbc': {
        'canonical': 'WBC',
        'unit': '/uL',
        'ref_range': {'low': 4000, 'high': 11000}
    },
    'white blood cell': {
        'canonical': 'WBC',
        'unit': '/uL',
        'ref_range': {'low': 4000, 'high': 11000}
    },
    'platelets': {
        'canonical': 'Platelets',
        'unit': '/uL',
        'ref_range': {'low': 150000, 'high': 450000}
    },
    'rbc': {
        'canonical': 'RBC',
        'unit': 'million/cmm',
        'ref_range': {'low': 4.5, 'high': 5.5}
    },
    'hematocrit': {
        'canonical': 'Hematocrit',
        'unit': '%',
        'ref_range': {'low': 40, 'high': 49}
    },
    'mcv': {
        'canonical': 'MCV',
        'unit': 'fL',
        'ref_range': {'low': 83, 'high': 101}
    },
    'mch': {
        'canonical': 'MCH',
        'unit': 'pg',
        'ref_range': {'low': 27.1, 'high': 32.5}
    },
    'mchc': {
        'canonical': 'MCHC',
        'unit': 'g/dL',
        'ref_range': {'low': 32.5, 'high': 36.7}
    },
    'neutrophils': {
        'canonical': 'Neutrophils',
        'unit': '/cmm',
        'ref_range': {'low': 2000, 'high': 6700}
    },
    'lymphocytes': {
        'canonical': 'Lymphocytes',
        'unit': '%',
        'ref_range': {'low': 20, 'high': 40}
    },
    'mpv': {
        'canonical': 'MPV',
        'unit': 'fL',
        'ref_range': {'low': 7.5, 'high': 10.3}
    },
    'systolic': {
        'canonical': 'Systolic BP',
        'unit': 'mmHg',
        'ref_range': {'low': 90, 'high': 140}
    },
    'diastolic': {
        'canonical': 'Diastolic BP',
        'unit': 'mmHg',
        'ref_range': {'low': 60, 'high': 90}
    },
    'heart rate': {
        'canonical': 'Heart Rate',
        'unit': 'bpm',
        'ref_range': {'low': 60, 'high': 100}
    },
    'creatinine': {
        'canonical': 'Creatinine',
        'unit': 'mg/dL',
        'ref_range': {'low': 0.6, 'high': 1.2}
    },
    'bun': {
        'canonical': 'BUN',
        'unit': 'mg/dL',
        'ref_range': {'low': 7, 'high': 20}
    },
    'alt': {
        'canonical': 'ALT',
        'unit': 'U/L',
        'ref_range': {'low': 7, 'high': 56}
    },
    'ast': {
        'canonical': 'AST',
        'unit': 'U/L',
        'ref_range': {'low': 10, 'high': 40}
    },
    'crp': {
        'canonical': 'CRP',
        'unit': 'mg/L',
        'ref_range': {'low': 0, 'high': 3}
    }
}

number_re = re.compile(r'[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?')

def normalize_test_line(raw_line):
    """Try to pull name, value, unit, status and then canonicalize."""
    # crude split
    parts = raw_line.strip()
    # attempt to find number
    num_m = number_re.search(parts.replace(',', ''))
    if not num_m:
        return None  # cannot normalize without a numeric value
    value_str = num_m.group(0)
    try:
        value = float(value_str)
    except:
        return None

    # name is everything before the number
    name_part = parts[:num_m.start()].strip().strip(':').strip()
    # unit is after the number up to any parentheses
    after = parts[num_m.end():].strip()
    unit = ''
    status = ''
    # detect status in parentheses
    if '(' in after and ')' in after:
        s = after.split('(')[-1].split(')')[0]
        status = s.strip().lower()
        # anything before '(' is unit text
        unit = after.split('(')[0].strip()
    else:
        unit = after.split()[0] if after else ''
    # normalize common typos in name
    key = name_part.lower().replace('-', ' ').replace('_', ' ').strip()
    # try simple corrections
    key = key.replace('hemglobin', 'hemoglobin').replace('hgh', 'high').replace('l w', 'lw')
    # map to canonical
    mapped = None
    for k in MAPPINGS:
        if k in key:
            mapped = MAPPINGS[k]
            break
    if not mapped:
        # If we can't map, use the cleaned original name but flag low confidence
        canonical = name_part.title()
        ref_range = None
        unit_expected = unit or ''
        normalization_confidence = 0.4
    else:
        canonical = mapped['canonical']
        ref_range = mapped['ref_range']
        unit_expected = mapped['unit']
        normalization_confidence = 0.95

    # If unit is missing, prefer mapping
    unit_final = unit if unit else unit_expected

    # Determine status if not provided
    status_final = status.lower() if status else ''
    if not status_final and ref_range is not None:
        try:
            if value < ref_range['low']:
                status_final = 'low'
            elif value > ref_range['high']:
                status_final = 'high'
            else:
                status_final = 'normal'
        except Exception:
            status_final = 'unknown'

    normalized = {
        'name': canonical,
        'value': value,
        'unit': unit_final,
        'status': status_final,
        'ref_range': ref_range
    }
    return normalized, round(normalization_confidence, 2)
