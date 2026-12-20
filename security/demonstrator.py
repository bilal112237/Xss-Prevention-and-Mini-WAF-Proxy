# This module SIMULATES unsafe output.
# Show the result only as plain text. Never render it as HTML.

# Warning name : what it could mean on an unsafe website
RISK_MESSAGES = {
    "Script tag": "A browser could run the code inside the script tag.",
    "JavaScript URL": "If used as a link, clicking it could run JavaScript.",
    "HTML event handler": "Code could run when an event occurs, such as content loading.",
    "Suspicious HTML element": "Unwanted or embedded content could be added to the page.",
}


def simulate_vulnerable_output(user_input):
    """Return the HTML that an unsafe website would build."""
    unsafe_html = f"<div>{user_input}</div>"
    return unsafe_html


def explain_risk(findings):
    """Explain in simple English what each warning could mean."""
    if not findings:
        return "No known suspicious pattern was found. This does not prove the input is safe."

    messages = []

    for finding in findings:
        messages.append(f"- {finding}: {RISK_MESSAGES[finding]}")

    return "\n".join(messages)