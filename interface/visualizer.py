# Minimal, high-clarity 3-node TCP tunnel visualizer (entity-safe).
import html
from security.encoder import ESCAPE_MAP


def _esc(text):
    """Safely escape text before rendering into the visualizer DOM."""
    return html.escape(text, quote=True)


def render_masthead():
    return """
    <div class="lab-head">
        <h1>Mini-WAF Proxy & XSS Output Encoder</h1>
        <div class="lab-ports">TCP :8080 (PROXY) -> TCP :9000 (SERVER)</div>
    </div>
    """


def render_idle_state():
    return """
    <div class="net-stage">
        <div class="tunnel-canvas">
            <div class="topology-row">
                <div class="node-card">
                    <div class="node-tag">NODE 01</div>
                    <div class="node-name">Client</div>
                    <div class="node-port">127.0.0.1:AUTO</div>
                    <div class="node-pill">READY</div>
                </div>
                <div class="tunnel-pipe">
                    <div class="tunnel-lane-divider"></div>
                    <div class="tunnel-meta-top">TCP TUNNEL :8080</div>
                    <div class="tunnel-meta-bot">RESPONSE</div>
                </div>
                <div class="node-card">
                    <div class="node-tag">NODE 02</div>
                    <div class="node-name">Mini-WAF Proxy</div>
                    <div class="node-port">127.0.0.1:8080</div>
                    <div class="node-pill">LISTENING</div>
                </div>
                <div class="tunnel-pipe">
                    <div class="tunnel-lane-divider"></div>
                    <div class="tunnel-meta-top">TCP TUNNEL :9000</div>
                    <div class="tunnel-meta-bot">RESPONSE</div>
                </div>
                <div class="node-card">
                    <div class="node-tag">NODE 03</div>
                    <div class="node-name">Web Server</div>
                    <div class="node-port">127.0.0.1:9000</div>
                    <div class="node-pill">LISTENING</div>
                </div>
            </div>
        </div>
        <div class="idle-hint">
            Pick an example above and click <strong>SEND</strong> to watch the packet travel through the TCP tunnels.
        </div>
    </div>
    """


def _highlight_encoded(user_input):
    """Highlight converted HTML entities in green."""
    out = []
    for ch in user_input:
        if ch in ESCAPE_MAP:
            out.append(f'<span class="ent">{_esc(ESCAPE_MAP[ch])}</span>')
        else:
            out.append(_esc(ch))
    return "".join(out)


def render_animation(run_id, speed_scale, user_input, findings, encoding_data, net_trace):
    """Render the smooth 60fps 3-node tunnel animation + compact summary."""
    blocked = net_trace["blocked"]
    flow_cls = "flow-block" if blocked else "flow-encode"
    client_addr = _esc(net_trace["client_addr"])
    latency = net_trace["latency_ms"]
    status_line = _esc(net_trace["status_line"])
    total_changed = encoding_data["total_changed"]

    # Packet labels & node pills
    req_pkt_cls = "red" if findings else "amber"
    req_pkt_txt = "XSS POST" if findings else "HTTP POST"

    if blocked:
        client_pill = "403 REJECTED"
        proxy_pill = "BLOCKED (403)"
        server_pill = "UNTOUCHED"
        tunnel2_inner = '<div class="tunnel-barrier"><span>403 DROPPED</span></div>'
        t1_res_html = '<div class="pkt pkt-bot red t1-res">403 FORBIDDEN</div>'
        legend_html = """
        <div class="flow-legend">
            <span class="legend-item"><i class="dot red"></i>1. Client sends payload to :8080</span>
            <span class="legend-item"><i class="dot amber"></i>2. Proxy detects XSS & drops connection</span>
            <span class="legend-item"><i class="dot green"></i>3. Server :9000 never touched</span>
        </div>
        """
    else:
        client_pill = "200 OK"
        proxy_pill = f"ENCODED ({total_changed})" if total_changed else "PASSED + CSP"
        server_pill = "200 OK"
        tunnel2_inner = (
            '<div class="pkt pkt-top green t2-req">SAFE DATA</div>'
            '<div class="pkt pkt-bot green t2-res">200 OK</div>'
        )
        t1_res_html = '<div class="pkt pkt-bot green t1-res">200 + CSP</div>'
        legend_html = """
        <div class="flow-legend">
            <span class="legend-item"><i class="dot amber"></i>1. Client sends HTTP to :8080</span>
            <span class="legend-item"><i class="dot green"></i>2. Proxy encodes & forwards to :9000</span>
            <span class="legend-item"><i class="dot green"></i>3. Server replies 200 OK + CSP header</span>
        </div>
        """

    # Card 1: Scan result
    if findings:
        scan_badge = f'<span class="sum-badge red">DETECTED: {_esc(", ".join(findings))}</span>'
    else:
        scan_badge = '<span class="sum-badge amber">0 REGEX MATCHES (STILL ENCODED)</span>'

    # Card 2: Proxy Action
    if blocked:
        action_badge = '<span class="sum-badge red">DROPPED AT PROXY (:8080)</span>'
        action_note = "Block Mode stopped the packet at the firewall and returned HTTP 403 Forbidden."
    elif total_changed > 0:
        syms = ", ".join(item["raw"] for item in encoding_data["summary"])
        action_badge = f'<span class="sum-badge green">ESCAPED {total_changed} SYMBOL(S)</span>'
        action_note = f"Converted ({_esc(syms)}) into safe HTML text codes, forwarded to :9000, and added CSP headers."
    else:
        action_badge = '<span class="sum-badge green">CLEAN + FORWARDED</span>'
        action_note = "No special HTML symbols found. Forwarded to :9000 and attached CSP security headers."

    # Card 3: Final Result
    if blocked:
        final_code = "Server :9000 received 0 bytes."
        final_note = "Attack blocked before reaching the web server."
    else:
        div_o = _esc("<div>")
        div_c = _esc("</div>")
        final_code = f"{div_o}{_highlight_encoded(user_input)}{div_c}"
        final_note = "Browser displays this strictly as plain text - zero scripts can run."

    return f"""
    <div id="run-{run_id}" class="net-stage {flow_cls}" style="--s: {speed_scale};">
        <div class="tunnel-canvas">
            <div class="topology-row">
                <div class="node-card node-client">
                    <div class="node-tag">NODE 01</div>
                    <div class="node-name">Client</div>
                    <div class="node-port">{client_addr}</div>
                    <div class="node-pill">{client_pill}</div>
                </div>

                <div class="tunnel-pipe">
                    <div class="tunnel-lane-divider"></div>
                    <div class="tunnel-meta-top">TCP :8080</div>
                    <div class="tunnel-meta-bot">REPLY</div>
                    <div class="pkt pkt-top {req_pkt_cls} t1-req">{req_pkt_txt}</div>
                    {t1_res_html}
                </div>

                <div class="node-card node-proxy">
                    <div class="proxy-scan-bar"></div>
                    <div class="node-tag">NODE 02</div>
                    <div class="node-name">Mini-WAF Proxy</div>
                    <div class="node-port">127.0.0.1:8080</div>
                    <div class="node-pill">{proxy_pill}</div>
                </div>

                <div class="tunnel-pipe">
                    <div class="tunnel-lane-divider"></div>
                    <div class="tunnel-meta-top">TCP :9000</div>
                    <div class="tunnel-meta-bot">REPLY</div>
                    {tunnel2_inner}
                </div>

                <div class="node-card node-server">
                    <div class="node-tag">NODE 03</div>
                    <div class="node-name">Web Server</div>
                    <div class="node-port">127.0.0.1:9000</div>
                    <div class="node-pill">{server_pill}</div>
                </div>
            </div>
            {legend_html}
        </div>

        <div class="summary-grid">
            <div class="sum-card">
                <div class="sum-label">1. INPUT & SCAN</div>
                <div class="sum-code">{_esc(user_input)}</div>
                {scan_badge}
            </div>
            <div class="sum-card">
                <div class="sum-label">2. PROXY ACTION</div>
                {action_badge}
                <div class="sum-note">{action_note}</div>
            </div>
            <div class="sum-card">
                <div class="sum-label">3. SAFE OUTPUT</div>
                <div class="sum-code">{final_code}</div>
                <div class="sum-note">{final_note}</div>
            </div>
        </div>

        <details class="packet-drawer">
            <summary>
                <span>+ INSPECT RAW TCP / HTTP PACKETS</span>
                <span>{status_line} // {latency} MS</span>
            </summary>
            <div class="drawer-grid">
                <div class="drawer-box">
                    <div class="drawer-title">RAW HTTP REQUEST (CLIENT TO :8080)</div>
                    <pre class="drawer-pre">{_esc(net_trace["raw_request"])}</pre>
                </div>
                <div class="drawer-box">
                    <div class="drawer-title">RAW HTTP RESPONSE (PROXY TO CLIENT)</div>
                    <pre class="drawer-pre">{_esc(net_trace["raw_response"])}</pre>
                </div>
            </div>
        </details>
    </div>
    """