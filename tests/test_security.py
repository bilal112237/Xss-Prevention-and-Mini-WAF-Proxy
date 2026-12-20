# Automated tests for our security functions.
import unittest

from security.encoder import encode_output
from security.detector import detect_xss
from security.demonstrator import simulate_vulnerable_output, explain_risk


class TestEncoder(unittest.TestCase):
    def test_script_tag_is_encoded(self):
        result = encode_output("<script>alert(1)</script>")
        self.assertEqual(result, "&lt;script&gt;alert(1)&lt;/script&gt;")

    def test_quotes_and_ampersand_are_encoded(self):
        result = encode_output('"hi" & \'bye\'')
        self.assertEqual(result, "&quot;hi&quot; &amp; &#x27;bye&#x27;")

    def test_normal_text_is_unchanged(self):
        self.assertEqual(encode_output("Hello world"), "Hello world")


class TestDetector(unittest.TestCase):
    def test_detects_script_tag(self):
        self.assertIn("Script tag", detect_xss("<SCRIPT>alert(1)</SCRIPT>"))

    def test_detects_javascript_url(self):
        findings = detect_xss('<a href="javascript:alert(1)">x</a>')
        self.assertIn("JavaScript URL", findings)

    def test_detects_event_handler(self):
        self.assertIn("HTML event handler", detect_xss("<img src=x onerror=alert(1)>"))

    def test_detects_suspicious_element(self):
        self.assertIn("Suspicious HTML element", detect_xss("<iframe src=x></iframe>"))

    def test_normal_text_has_no_findings(self):
        self.assertEqual(detect_xss("Hello world"), [])

    def test_known_limitation_entity_trick_is_missed(self):
        # This documents a LIMITATION: the detector does not decode entities.
        self.assertEqual(detect_xss("<a href=java&#115;cript:alert(1)>x</a>"), [])


class TestDemonstrator(unittest.TestCase):
    def test_vulnerable_output_keeps_input_unchanged(self):
        result = simulate_vulnerable_output("<b>Hi</b>")
        self.assertEqual(result, "<div><b>Hi</b></div>")

    def test_explain_risk_with_no_findings(self):
        self.assertIn("does not prove", explain_risk([]))

    def test_explain_risk_with_known_finding(self):
        self.assertIn("Script tag", explain_risk(["Script tag"]))