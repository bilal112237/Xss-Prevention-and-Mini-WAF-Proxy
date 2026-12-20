# This module makes user input safe to display inside HTML.
import html

ESCAPE_MAP = {
    char: html.escape(char, quote=True)
    for char in ("&", "<", ">", '"', "'")
}


def encode_output(user_input):
    """Convert special HTML characters into HTML entities."""
    safe_output = html.escape(user_input, quote=True)
    return safe_output


def analyze_encoding(user_input):
    """Break input into character tokens and count each HTML entity conversion."""
    tokens = []
    counts = {char: 0 for char in ESCAPE_MAP}

    for char in user_input:
        if char in ESCAPE_MAP:
            counts[char] += 1
            tokens.append(
                {
                    "raw": char,
                    "encoded": ESCAPE_MAP[char],
                    "changed": True,
                }
            )
        else:
            tokens.append(
                {
                    "raw": char,
                    "encoded": char,
                    "changed": False,
                }
            )

    summary = [
        {"raw": char, "encoded": ESCAPE_MAP[char], "count": count}
        for char, count in counts.items()
        if count > 0
    ]

    return {
        "tokens": tokens,
        "summary": summary,
        "total_changed": sum(counts.values()),
    }