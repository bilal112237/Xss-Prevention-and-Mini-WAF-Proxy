# Node 1: TCP HTTP Client connecting to the Mini-WAF Proxy (Port 8080).
import socket
import time
from network.http_utils import read_http_message
from network.proxy import PROXY_HOST, PROXY_PORT, LAST_HOP_TRACE, start_proxy_server
from network.backend import BACKEND_HOST, BACKEND_PORT, start_backend_server

_SERVERS_STARTED = False


def ensure_network_running():
    """Start Backend (9000) and Proxy (8080) servers once."""
    global _SERVERS_STARTED
    if _SERVERS_STARTED:
        return
    start_backend_server()
    start_proxy_server()
    time.sleep(0.15)
    _SERVERS_STARTED = True


def _normalize_mode(mode_label):
    upper = (mode_label or "").upper()
    if "CO-PILOT" in upper or "COPILOT" in upper:
        return "COPILOT"
    if "BLOCK" in upper:
        return "BLOCK"
    return "ENCODE"


def send_through_proxy(user_input, mode_label, human_decision=""):
    """Send user input as a real HTTP/1.1 request over a TCP socket to Port 8080."""
    ensure_network_running()

    proxy_mode = _normalize_mode(mode_label)
    body_bytes = user_input.encode("utf-8")

    req_lines = [
        "POST /submit HTTP/1.1",
        f"Host: {PROXY_HOST}:{PROXY_PORT}",
        "User-Agent: XSS-Lab-TCP-Client/2.0",
        f"X-Proxy-Mode: {proxy_mode}",
    ]
    if human_decision:
        req_lines.append(f"X-Human-Decision: {human_decision}")

    req_lines.extend([
        "Content-Type: text/plain; charset=utf-8",
        f"Content-Length: {len(body_bytes)}",
        "Connection: close",
        "",
        "",
    ])
    raw_request_bytes = "\r\n".join(req_lines).encode("utf-8") + body_bytes

    start_time = time.perf_counter()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((PROXY_HOST, PROXY_PORT))
        local_ip, local_port = sock.getsockname()
        sock.sendall(raw_request_bytes)
        raw_response, status_line, resp_headers, resp_body = read_http_message(sock)
    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

    blocked = "403" in status_line
    paused = "202" in status_line

    return {
        "client_addr": f"{local_ip}:{local_port}",
        "proxy_addr": f"{PROXY_HOST}:{PROXY_PORT}",
        "backend_addr": f"{BACKEND_HOST}:{BACKEND_PORT}",
        "proxy_mode": proxy_mode,
        "status_line": status_line,
        "blocked": blocked,
        "paused": paused,
        "backend_reached": resp_headers.get("x-backend-reached", "NO") == "YES",
        "waf_action": resp_headers.get("x-waf-action", "UNKNOWN"),
        "ai_risk": resp_headers.get("x-ai-risk", "0%"),
        "ai_verdict": resp_headers.get("x-ai-verdict", ""),
        "ai_recommend": resp_headers.get("x-ai-recommend", ""),
        "ai_reason": resp_headers.get("x-ai-reason", ""),
        "csp_header": resp_headers.get("content-security-policy", ""),
        "latency_ms": elapsed_ms,
        "raw_request": raw_request_bytes.decode("utf-8", errors="replace"),
        "raw_response": raw_response,
        "forwarded_request": LAST_HOP_TRACE.get("forwarded_request", ""),
        "response_body": resp_body,
    }