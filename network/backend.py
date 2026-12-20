# Node 3: Backend Web Server running on TCP Port 9000.
import socket
import threading
from network.http_utils import read_http_message

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 9000


def _handle_backend_client(conn):
    try:
        _, _, _, body = read_http_message(conn)
        response_body = f"<div>{body}</div>"
        body_bytes = response_body.encode("utf-8")

        response_lines = [
            "HTTP/1.1 200 OK",
            "Server: Local-Backend-Server/1.0",
            "Content-Type: text/html; charset=utf-8",
            "X-Backend-Port: 9000",
            f"Content-Length: {len(body_bytes)}",
            "Connection: close",
            "",
            "",
        ]
        conn.sendall("\r\n".join(response_lines).encode("utf-8") + body_bytes)
    finally:
        conn.close()


def _serve_backend():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((BACKEND_HOST, BACKEND_PORT))
    server.listen(10)

    while True:
        conn, _ = server.accept()
        t = threading.Thread(target=_handle_backend_client, args=(conn,), daemon=True)
        t.start()


def start_backend_server():
    """Start the backend TCP server in a background thread."""
    t = threading.Thread(target=_serve_backend, daemon=True)
    t.start()