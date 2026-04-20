import re

# Heuristics for Malicious inputs
MALICIOUS_PATTERNS = [
    # SQL Injection basic patterns
    r"(?i)\b(SELECT|UPDATE|DELETE|INSERT|DROP|ALTER)\b.*\b(FROM|INTO|TABLE)\b",
    r"(?i)\bOR\b\s+\d+\s*=\s*\d+",
    r"(?i)\bUNION\b\s+\bSELECT\b",
    r"['\"].*\s*(OR|AND)\s*['\"].*['\"]",
    r"--\s*$",
    r"/\*.*?\*/",
    r";\s*(DROP|SELECT|UPDATE|DELETE|EXEC)\b",
    
    # XSS basic patterns
    r"(?i)<script[^>]*>.*?</script>",
    r"(?i)on\w+\s*=",
    r"(?i)javascript:",

    # Command injection basic patterns
    r"(?i)\b(exec|xp_cmdshell|system|passthru|shell_exec|eval)\b\s*\(",
]

def detect_malicious(text: str) -> bool:
    """
    Scans the text against known malicious regex patterns.
    Returns True if a malicious pattern is detected, False otherwise.
    """
    for pattern in MALICIOUS_PATTERNS:
        if re.search(pattern, text):
            return True
    return False
