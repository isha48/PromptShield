import re

# Regex patterns for PII detection
PII_PATTERNS = {
    "phone": r'\b(?:\+?(\d{1,3}))?[-. (]*(\d{3})[-. )]*(\d{3})[-. ]*(\d{4})(?: *x(\d+))?\b',
    "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b',
    "aadhaar_generic_id": r'\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b',
    "ssn": r'\b\d{3}-\d{2}-\d{4}\b'
}

def detect_and_mask_pii(text: str) -> tuple[str, bool]:
    """
    Scans the text for PII patterns, masks them, and returns
    the sanitized text and a boolean flag indicating if PII was found.
    """
    sanitized_text = text
    pii_found = False
    
    # Phone
    def mask_phone(match):
        nonlocal pii_found
        pii_found = True
        full_match = match.group(0)
        # Keep the last 4 digits visible if possible, else just mask all digits
        digits = re.sub(r'\D', '', full_match)
        if len(digits) >= 4:
            masked = 'X' * (len(digits) - 4) + digits[-4:]
            return masked
        return 'X' * len(digits)

    sanitized_text = re.sub(PII_PATTERNS["phone"], mask_phone, sanitized_text)
    
    # Email
    def mask_email(match):
        nonlocal pii_found
        pii_found = True
        full_match = match.group(0)
        parts = full_match.split('@')
        if len(parts) == 2:
            return f"X{'X'*(len(parts[0])-1)}@{parts[1]}"
        return "XXXX@XXXX.com"

    sanitized_text = re.sub(PII_PATTERNS["email"], mask_email, sanitized_text)
    
    # Aadhaar/Generic ID
    def mask_id(match):
        nonlocal pii_found
        pii_found = True
        full_match = match.group(0)
        digits = re.sub(r'\s|\-', '', full_match)
        if len(digits) >= 4:
            return 'X' * (len(digits) - 4) + digits[-4:]
        return 'X' * len(digits)

    sanitized_text = re.sub(PII_PATTERNS["aadhaar_generic_id"], mask_id, sanitized_text)

    # SSN
    def mask_ssn(match):
        nonlocal pii_found
        pii_found = True
        return "XXX-XX-" + match.group(0)[-4:]

    sanitized_text = re.sub(PII_PATTERNS["ssn"], mask_ssn, sanitized_text)

    return sanitized_text, pii_found
