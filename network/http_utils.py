# Shared helper to read and parse raw HTTP/1.1 messages over TCP sockets.


def read_http_message(conn, timeout=3.0):
    """Read a complete HTTP request or response from a TCP socket."""
    conn.settimeout(timeout)
    data = b""

    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            break
        data += chunk

    if b"\r\n\r\n" not in data:
        text = data.decode("utf-8", errors="replace")
        return text, "", {}, ""

    head_bytes, body_bytes = data.split(b"\r\n\r\n", 1)
    head_text = head_bytes.decode("utf-8", errors="replace")
    lines = head_text.split("\r\n")
    start_line = lines[0] if lines else ""

    headers = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()

    content_length = int(headers.get("content-length", "0"))
    while len(body_bytes) < content_length:
        chunk = conn.recv(4096)
        if not chunk:
            break
        body_bytes += chunk

    body_text = body_bytes[:content_length].decode("utf-8", errors="replace")
    raw_text = head_text + "\r\n\r\n" + body_text
    return raw_text, start_line, headers, body_text