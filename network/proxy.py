# Node 2: Security Proxy / Mini-WAF running on TCP Port 8080.
import socket
import threading
from network.http_utils import read_http_message
from network.backend import BACKEND_HOST, BACKEND_PORT
from security.detector import detect_xss
from security.encoder import encode_output

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 8080

# Stores the proxy-to-backend hop packet so the UI can display it
LAST_HOP_TRACE = {
    "forwarded_request": "",
    "backend_response": "",
    "proxy_outbound_addr": "",
}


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


def _handle_proxy_client(conn):
    try:
        _, _, headers, raw_payload = read_http_message(conn)
        proxy_mode = headers.get("x-proxy-mode", "ENCODE").upper()
        findings = detect_xss(raw_payload)

        # BLOCK MODE: Drop malicious packet before it ever reaches Port 9000
        if proxy_mode == "BLOCK" and findings:
            LAST_HOP_TRACE["forwarded_request"] = ""
            LAST_HOP_TRACE["backend_response"] = ""
            LAST_HOP_TRACE["proxy_outbound_addr"] = ""

            block_msg = "BLOCKED BY PROXY FIREWALL: " + ", ".join(findings)
            body_bytes = block_msg.encode("utf-8")
            response_lines = [
                "HTTP/1.1 403 Forbidden",
                "Server: Mini-WAF-Proxy/1.0",
                "Content-Type: text/plain; charset=utf-8",
                "X-WAF-Action: BLOCKED",
                "X-Backend-Reached: NO",
                "Content-Security-Policy: default-src 'self'; script-src 'none'",
                "X-Content-Type-Options: nosniff",
                f"Content-Length: {len(body_bytes)}",
                "Connection: close",
                "",
                "",
            ]
            conn.sendall("\r\n".join(response_lines).encode("utf-8") + body_bytes)
            return

        # ENCODE & FORWARD MODE (or clean traffic in BLOCK mode):
        # Defense-in-depth: always encode before forwarding to Backend Port 9000
        safe_payload = encode_output(raw_payload)
        backend_body = _forward_to_backend(safe_payload)
        body_bytes = backend_body.encode("utf-8")

        action_label = "ENCODED-AND-FORWARDED" if raw_payload != safe_payload else "PASSED-AND-FORWARDED"
        response_lines = [
            "HTTP/1.1 200 OK",
            "Server: Mini-WAF-Proxy/1.0",
            "Content-Type: text/html; charset=utf-8",
            f"X-WAF-Action: {action_label}",
            "X-Backend-Reached: YES",
            "Content-Security-Policy: default-src 'self'; script-src 'none'",
            "X-Content-Type-Options: nosniff",
            f"Content-Length: {len(body_bytes)}",
            "Connection: close",
            "",
            "",
        ]
        conn.sendall("\r\n".join(response_lines).encode("utf-8") + body_bytes)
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