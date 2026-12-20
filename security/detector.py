# This module looks for suspicious patterns in user input.
import re

# Warning name : pattern to search for
SUSPICIOUS_PATTERNS = {
    "Script tag": r"<script\b",
    "JavaScript URL": r"javascript:",
    "HTML event handler": r"<[^>]*[\s/]on\w+\s*=",
    "Suspicious HTML element": r"<(iframe|object|embed|svg)\b",
}

RULE_IDS = {
    "Script tag": "R-01",
    "JavaScript URL": "R-02",
    "HTML event handler": "R-03",
    "Suspicious HTML element": "R-04",
}


def detect_xss(user_input):
    """Return a list of warnings about suspicious patterns."""
    findings = []

    for name, pattern in SUSPICIOUS_PATTERNS.items():
        if re.search(pattern, user_input, re.IGNORECASE):
            findings.append(name)

    return findings


def inspect_patterns(user_input):
    """Return detailed rule-by-rule match data for step-by-step visualization."""
    results = []

    for name, pattern in SUSPICIOUS_PATTERNS.items():
        match = re.search(pattern, user_input, re.IGNORECASE)
        results.append(
            {
                "id": RULE_IDS[name],
                "name": name,
                "pattern": pattern,
                "matched": bool(match),
                "match_text": match.group(0) if match else "",
                "span": match.span() if match else None,
            }
        )

    return results