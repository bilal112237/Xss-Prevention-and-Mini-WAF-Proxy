# Node 2: Security Proxy / Mini-WAF with Offline Co-Intelligence (TCP Port 8080).
import socket
import threading
from network.http_utils import read_http_message
from network.backend import BACKEND_HOST, BACKEND_PORT
from security.detector import detect_xss
from security.encoder import encode_output
from security.ai_analyst import analyze_payload_offline, learn_signature

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 8080

LAST_HOP_TRACE = {
    "forwarded_request": "",
    "backend_response": "",
    "proxy_outbound_addr": "",
}


def _clean_header(text):
    """Ensure header values are single-line ASCII/UTF-8 safe."""
    return (text or "").replace("\r", " ").replace("\n", " ").strip()


def _forward_to_backend(safe_payload):
    """Open a second TCP socket from Proxy -> Backend Server (Port 9000)."""
    body_bytes = safe_payload.encode("utf-8")
    req_lines = [
        "POST /render HTTP/1.1",
        f"Host: {BACKEND_HOST}:{BACKEND_PORT}",
        "X-Forwarded-By: Mini-WAF-Proxy",
        "Content-Type: text/plain; charset=utf-8",
        f"Content-Length: {len(body_bytes)}",
        "Connection: close",
        "",
        "",
    ]
    raw_forward = "\r\n".join(req_lines).encode("utf-8") + body_bytes

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as backend_sock:
        backend_sock.connect((BACKEND_HOST, BACKEND_PORT))
        local_ip, local_port = backend_sock.getsockname()
        backend_sock.sendall(raw_forward)
        raw_resp, _, _, resp_body = read_http_message(backend_sock)

    LAST_HOP_TRACE["forwarded_request"] = raw_forward.decode("utf-8", errors="replace")
    LAST_HOP_TRACE["backend_response"] = raw_resp
    LAST_HOP_TRACE["proxy_outbound_addr"] = f"{local_ip}:{local_port}"
    return resp_body


def _send_response(conn, status_line, content_type, waf_action, backend_reached, ai_report, body_text):
    body_bytes = body_text.encode("utf-8")
    response_lines = [
        status_line,
        "Server: Mini-WAF-Proxy/2.0-CoPilot",
        f"Content-Type: {content_type}; charset=utf-8",
        f"X-WAF-Action: {waf_action}",
        f"X-Backend-Reached: {backend_reached}",
        f"X-AI-Risk: {ai_report['risk_score']}%",
        f"X-AI-Verdict: {_clean_header(ai_report['verdict'])}",
        f"X-AI-Recommend: {_clean_header(ai_report['recommended_action'])}",
        f"X-AI-Reason: {_clean_header(ai_report['reason'])}",
        "Content-Security-Policy: default-src 'self'; script-src 'none'",
        "X-Content-Type-Options: nosniff",
        f"Content-Length: {len(body_bytes)}",
        "Connection: close",
        "",
        "",
    ]
    conn.sendall("\r\n".join(response_lines).encode("utf-8") + body_bytes)


def _clear_hop():
    LAST_HOP_TRACE["forwarded_request"] = ""
    LAST_HOP_TRACE["backend_response"] = ""
    LAST_HOP_TRACE["proxy_outbound_addr"] = ""


def _handle_proxy_client(conn):
    try:
        _, _, headers, raw_payload = read_http_message(conn)
        proxy_mode = headers.get("x-proxy-mode", "ENCODE").upper()
        human_decision = headers.get("x-human-decision", "").upper()

        findings = detect_xss(raw_payload)
        ai_report = analyze_payload_offline(raw_payload)

        # 1. Human confirmed BLOCK or BLOCK_AND_LEARN in Co-Pilot mode
        if human_decision in ("CONFIRM_BLOCK", "BLOCK_AND_LEARN"):
            _clear_hop()
            action = "HUMAN-BLOCKED"
            if human_decision == "BLOCK_AND_LEARN":
                learn_signature(raw_payload)
                action = "HUMAN-BLOCKED-AND-LEARNED"
            _send_response(
                conn,
                "HTTP/1.1 403 Forbidden",
                "text/plain",
                action,
                "NO",
                ai_report,
                f"BLOCKED BY HUMAN + AI CO-PILOT: {ai_report['verdict']}",
            )
            return

        # 2. CO-PILOT MODE (without human decision yet)
        if proxy_mode == "COPILOT" and human_decision != "APPROVE_ENCODE":
            if ai_report["learned_hit"]:
                _clear_hop()
                _send_response(
                    conn,
                    "HTTP/1.1 403 Forbidden",
                    "text/plain",
                    "AUTO-BLOCKED-LEARNED",
                    "NO",
                    ai_report,
                    f"AUTO-BLOCKED BY LEARNED PROXY RULE: {ai_report['reason']}",
                )
                return

            if ai_report["needs_human_review"]:
                _clear_hop()
                _send_response(
                    conn,
                    "HTTP/1.1 202 Accepted",
                    "text/plain",
                    "PENDING-HUMAN-REVIEW",
                    "NO",
                    ai_report,
                    "PAUSED AT PROXY :8080 - WAITING FOR HUMAN CO-PILOT DECISION",
                )
                return

        # 3. Standard BLOCK MODE (static regex OR learned threat)
        if proxy_mode == "BLOCK" and (findings or ai_report["learned_hit"]):
            _clear_hop()
            reason_txt = ", ".join(findings) if findings else ai_report["verdict"]
            _send_response(
                conn,
                "HTTP/1.1 403 Forbidden",
                "text/plain",
                "BLOCKED",
                "NO",
                ai_report,
                f"BLOCKED BY PROXY FIREWALL: {reason_txt}",
            )
            return

        # 4. ENCODE & FORWARD (default, clean Co-Pilot traffic, or Human-approved encode)
        safe_payload = encode_output(raw_payload)
        backend_body = _forward_to_backend(safe_payload)

        if human_decision == "APPROVE_ENCODE":
            action_label = "HUMAN-APPROVED-ENCODE"
        elif raw_payload != safe_payload:
            action_label = "ENCODED-AND-FORWARDED"
        else:
            action_label = "PASSED-AND-FORWARDED"

        _send_response(
            conn,
            "HTTP/1.1 200 OK",
            "text/html",
            action_label,
            "YES",
            ai_report,
            backend_body,
        )
    finally:
        conn.close()


def _serve_proxy():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((PROXY_HOST, PROXY_PORT))
    server.listen(10)

    while True:
        conn, _ = server.accept()
        t = threading.Thread(target=_handle_proxy_client, args=(conn,), daemon=True)
        t.start()


def start_proxy_server():
    """Start the proxy TCP server in a background thread."""
    t = threading.Thread(target=_serve_proxy, daemon=True)
    t.start()