# 100% Offline Co-Intelligence Analyst: de-obfuscation, semantic risk scoring, and human-taught memory.
import html
import re
from urllib.parse import unquote
from security.detector import detect_xss

# Live memory of threats confirmed by the human operator during the session
LEARNED_SIGNATURES = []

JS_EXEC_RE = re.compile(
    r"\b(alert|prompt|confirm|eval|fetch|document\.cookie|window\.location|innerhtml|fromcharcode)\b",
    re.IGNORECASE,
)
RAW_HTML_TAG_RE = re.compile(r"<\s*/?\s*[a-zA-Z][a-zA-Z0-9]*\b[^>]*>")


def deobfuscate_payload(text):
    """Iteratively decode HTML entities and URL encoding to expose disguised payloads."""
    current = text or ""
    for _ in range(3):
        decoded = html.unescape(unquote(current))
        if decoded == current:
            break
        current = decoded
    return current


def _normalize_for_memory(text):
    """Normalize de-obfuscated text so learned rules catch casing/spacing/entity tricks."""
    decoded = deobfuscate_payload(text).lower()
    return re.sub(r"\s+", " ", decoded).strip()


def match_learned_signature(text):
    """Check if the human operator already taught the proxy to auto-block this pattern."""
    norm = _normalize_for_memory(text)
    if not norm:
        return None
    for entry in LEARNED_SIGNATURES:
        if entry["pattern"] in norm:
            return entry["label"]
    return None


def learn_signature(text):
    """Save a confirmed threat into live proxy memory for future auto-blocking."""
    norm = _normalize_for_memory(text)
    if not norm:
        return len(LEARNED_SIGNATURES)

    # Extract a concise, safe fingerprint without over-matching plain text
    if "javascript:" in norm:
        pattern = "javascript:"
        label = "Learned javascript: URI threat"
    else:
        pattern = norm
        short = pattern if len(pattern) <= 28 else pattern[:25] + "..."
        label = f"Learned signature ({short})"

    if not any(item["pattern"] == pattern for item in LEARNED_SIGNATURES):
        LEARNED_SIGNATURES.append({"pattern": pattern, "label": label})
    return len(LEARNED_SIGNATURES)


def clear_learned_signatures():
    """Clear all human-taught signatures."""
    LEARNED_SIGNATURES.clear()
    return 0


def get_learned_count():
    return len(LEARNED_SIGNATURES)


def analyze_payload_offline(text):
    """Score payload intent offline and decide whether Human-in-the-Loop review is needed."""
    raw = text or ""
    learned_match = match_learned_signature(raw)
    if learned_match:
        return {
            "risk_score": 99,
            "verdict": "LEARNED THREAT",
            "recommended_action": "BLOCK",
            "reason": f"Matched human-taught rule ({learned_match}) - auto-blocking without pause.",
            "decoded_preview": "",
            "needs_human_review": False,
            "learned_hit": True,
        }

    raw_findings = detect_xss(raw)
    decoded = deobfuscate_payload(raw)
    was_obfuscated = decoded != raw
    decoded_findings = detect_xss(decoded) if was_obfuscated else raw_findings

    # Hidden findings caught ONLY after decoding HTML/URL obfuscation
    hidden_findings = [f for f in decoded_findings if f not in raw_findings]
    has_js_exec = bool(JS_EXEC_RE.search(decoded))
    has_html_tag = bool(RAW_HTML_TAG_RE.search(decoded))
    has_special_chars = any(ch in raw for ch in "<>&\"'")

    score = 0
    reasons = []

    if hidden_findings:
        score += 78
        reasons.append(f"Obfuscation decoded hidden {', '.join(hidden_findings)} that bypassed static regex.")
    elif raw_findings:
        score += 72
        reasons.append(f"Matched {', '.join(raw_findings)} inside HTTP body.")

    if has_js_exec:
        score += 22
        if not reasons:
            reasons.append("Contains JavaScript execution keywords.")
        else:
            reasons.append("Contains executable JavaScript call.")

    if not raw_findings and not hidden_findings:
        if has_html_tag:
            score += 45
            reasons.append("Contains raw HTML tag structure; review before forwarding.")
        elif has_special_chars:
            score += 25
            reasons.append("Contains raw HTML symbols (<, >, &) but looks like harmless math/text.")

    score = min(score, 98)

    if hidden_findings:
        verdict = "OBFUSCATED ATTACK"
        rec = "BLOCK"
        needs_review = True
    elif score >= 70:
        verdict = "HIGH RISK XSS"
        rec = "BLOCK"
        needs_review = True
    elif score >= 20:
        verdict = "AMBIGUOUS INPUT"
        rec = "ENCODE"
        needs_review = True
    else:
        verdict = "SAFE TEXT"
        rec = "ENCODE"
        needs_review = False
        reasons.append("Plain text with no HTML syntax or script intent - safe to auto-forward.")

    return {
        "risk_score": score,
        "verdict": verdict,
        "recommended_action": rec,
        "reason": " ".join(reasons),
        "decoded_preview": decoded if (was_obfuscated and hidden_findings) else "",
        "needs_human_review": needs_review,
        "learned_hit": False,
    }