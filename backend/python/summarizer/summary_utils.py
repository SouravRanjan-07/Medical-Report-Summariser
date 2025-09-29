import logging

logger = logging.getLogger(__name__)

# Template-based explanations for common tests and statuses.
TEMPLATES = {
    'Hemoglobin': {
        'low': 'Lower than normal hemoglobin can mean low red blood cells; this is often called anemia.',
        'high': 'Higher than normal hemoglobin can occur with dehydration or smoking; clinical context matters.',
        'normal': 'Hemoglobin is within the expected range.'
    },
    'WBC': {
        'low': 'A lower white blood cell count can reduce the body\'s ability to fight infection.',
        'high': 'A higher white blood cell count often occurs with infections or inflammation.',
        'normal': 'White blood cell count is within the expected range.'
    },
    'Platelets': {
        'low': 'Low platelet counts can increase bleeding risk.',
        'high': 'Higher platelet counts can be seen after infections or inflammation.',
        'normal': 'Platelet count is within the expected range.'
    },
    'RBC': {
        'low': 'Low red blood cell count may indicate anemia or blood loss.',
        'high': 'High red blood cell count can occur with dehydration or certain conditions.',
        'normal': 'Red blood cell count is within the expected range.'
    },
    'Hematocrit': {
        'low': 'Low hematocrit may indicate anemia or blood loss.',
        'high': 'High hematocrit can occur with dehydration or certain conditions.',
        'normal': 'Hematocrit is within the expected range.'
    },
    'Neutrophils': {
        'low': 'Low neutrophil count can reduce the body\'s ability to fight bacterial infections.',
        'high': 'High neutrophil count often indicates bacterial infection or inflammation.',
        'normal': 'Neutrophil count is within the expected range.'
    },
    'Lymphocytes': {
        'low': 'Low lymphocyte count can reduce immune system function.',
        'high': 'High lymphocyte count may indicate viral infections or certain conditions.',
        'normal': 'Lymphocyte count is within the expected range.'
    },
    'MPV': {
        'low': 'Low mean platelet volume may indicate smaller platelets.',
        'high': 'High mean platelet volume may indicate larger, more active platelets.',
        'normal': 'Mean platelet volume is within the expected range.'
    },
    'Systolic BP': {
        'low': 'Low systolic blood pressure may indicate hypotension.',
        'high': 'High systolic blood pressure may indicate hypertension.',
        'normal': 'Systolic blood pressure is within the expected range.'
    },
    'Diastolic BP': {
        'low': 'Low diastolic blood pressure may indicate hypotension.',
        'high': 'High diastolic blood pressure may indicate hypertension.',
        'normal': 'Diastolic blood pressure is within the expected range.'
    },
    'Heart Rate': {
        'low': 'Low heart rate may indicate bradycardia.',
        'high': 'High heart rate may indicate tachycardia.',
        'normal': 'Heart rate is within the expected range.'
    },
    'Creatinine': {
        'low': 'Low creatinine may indicate reduced muscle mass or malnutrition.',
        'high': 'High creatinine may indicate kidney dysfunction.',
        'normal': 'Creatinine is within the expected range.'
    },
    'BUN': {
        'low': 'Low BUN may indicate liver disease or malnutrition.',
        'high': 'High BUN may indicate kidney dysfunction or dehydration.',
        'normal': 'BUN is within the expected range.'
    },
    'ALT': {
        'low': 'Low ALT is generally not concerning.',
        'high': 'High ALT may indicate liver damage or inflammation.',
        'normal': 'ALT is within the expected range.'
    },
    'AST': {
        'low': 'Low AST is generally not concerning.',
        'high': 'High AST may indicate liver or muscle damage.',
        'normal': 'AST is within the expected range.'
    },
    'CRP': {
        'low': 'Low CRP indicates minimal inflammation.',
        'high': 'High CRP indicates significant inflammation or infection.',
        'normal': 'CRP is within the expected range.'
    }
}

def summarize_normalized_tests(normalized_tests):
    """Create a short summary sentence and explanations for each test present.

    Uses only the provided normalized_tests; does not invent additional tests.
    """

    if not normalized_tests:
        return {'summary': '', 'explanations': []}

    statuses = []
    explanations = []
    for t in normalized_tests:
        name = t.get('name')
        status = (t.get('status') or '').lower()
        if status and status != 'normal' and status != 'unknown':
            statuses.append(f"{status} {name}".strip())
        # template-based explanation if available
        tpl = TEMPLATES.get(name)
        if tpl:
            expl = tpl.get(status) or tpl.get('normal') or ''
            if expl:
                explanations.append(expl)
        else:
            # generic templates
            if status == 'low':
                explanations.append(f"{name} is lower than typical; clinical context required.")
            elif status == 'high':
                explanations.append(f"{name} is higher than typical; clinical context required.")
            else:
                explanations.append(f"{name} appears within a typical range.")

    # Build summary
    if statuses:
        summary = ' and '.join([s.replace('low ', 'low ').replace('high ', 'high ') for s in statuses]) + '.'
        # make nicer: "low Hemoglobin and high WBC." -> "Low hemoglobin and high WBC."
        summary = summary[0].upper() + summary[1:]
    else:
        summary = 'All reported tests are within expected ranges.'

    return {'summary': summary, 'explanations': explanations}
