# Minimal, high-clarity 3-node TCP tunnel visualizer with Offline Co-Intelligence telemetry.
import html
from security.encoder import ESCAPE_MAP


def _esc(text):
    """Safely escape text before rendering into the visualizer DOM."""
    return html.escape(text, quote=True)


def render_masthead():
    return """
    <div class="lab-head">
        <h1>Mini-WAF Proxy & Co-Intelligent XSS Shield</h1>
        <div class="lab-ports">TCP :8080 (PROXY + OFFLINE AI) -> TCP :9000 (SERVER)</div>
    </div>
    """


def render_idle_state(learned_count=0):
    mem_pill = f"LISTENING // {learned_count} LEARNED" if learned_count else "LISTENING"
    return f"""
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
                    <div class="node-pill">{mem_pill}</div>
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
            Pick an example above, choose <strong>CO-PILOT</strong>, and click <strong>SEND</strong> to test Human + Offline AI defense.
        </div>
    </div>
    """


def _highlight_encoded(user_input):
    out = []
    for ch in user_input:
        if ch in ESCAPE_MAP:
            out.append(f'<span class="ent">{_esc(ESCAPE_MAP[ch])}</span>')
        else:
            out.append(_esc(ch))
    return "".join(out)


def render_animation(run_id, speed_scale, user_input, findings, encoding_data, ai_report, net_trace, learned_count=0):
    """Render the smooth 60fps 3-node tunnel animation + compact 3-card summary."""
    blocked = net_trace["blocked"]
    paused = net_trace["paused"]
    flow_cls = "flow-pause" if paused else ("flow-block" if blocked else "flow-encode")

    client_addr = _esc(net_trace["client_addr"])
    latency = net_trace["latency_ms"]
    status_line = _esc(net_trace["status_line"])
    total_changed = encoding_data["total_changed"]
    risk_score = ai_report["risk_score"]

    # Incoming request capsule color
    req_pkt_cls = "red" if (findings or risk_score >= 70) else "amber"
    req_pkt_txt = "XSS POST" if (findings or risk_score >= 70) else "HTTP POST"

    if paused:
        client_pill = "WAITING (202)"
        proxy_pill = "AWAITING HUMAN"
        server_pill = "STANDBY"
        tunnel2_inner = '<div class="tunnel-barrier hold"><span>CO-PILOT HOLD</span></div>'
        t1_res_html = ""
        legend_html = f"""
        <div class="flow-legend">
            <span class="legend-item"><i class="dot amber"></i>1. Packet reached Proxy :8080</span>
            <span class="legend-item"><i class="dot amber"></i>2. Offline AI scored {risk_score}% ({_esc(ai_report["verdict"])}) - Recommend: {_esc(ai_report["recommended_action"])}</span>
            <span class="legend-item"><i class="dot green"></i>3. Choose your human decision below</span>
        </div>
        """
    elif blocked:
        client_pill = "403 REJECTED"
        proxy_pill = "AUTO-BLOCKED" if ai_report["learned_hit"] else "BLOCKED (403)"
        server_pill = "UNTOUCHED"
        tunnel2_inner = '<div class="tunnel-barrier"><span>403 DROPPED</span></div>'
        t1_res_html = '<div class="pkt pkt-bot red t1-res">403 FORBIDDEN</div>'
        legend_html = """
        <div class="flow-legend">
            <span class="legend-item"><i class="dot red"></i>1. Client sent payload to :8080</span>
            <span class="legend-item"><i class="dot amber"></i>2. Proxy dropped threat at firewall gate</span>
            <span class="legend-item"><i class="dot green"></i>3. Server :9000 remained untouched</span>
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
            <span class="legend-item"><i class="dot amber"></i>1. Client sent HTTP to :8080</span>
            <span class="legend-item"><i class="dot green"></i>2. Proxy encoded & forwarded to :9000</span>
            <span class="legend-item"><i class="dot green"></i>3. Server replied 200 OK + CSP header</span>
        </div>
        """

    # Card 1: Static Regex + Offline AI Risk Score
    regex_badge = (
        f'<span class="sum-badge red">REGEX: {_esc(", ".join(findings))}</span>'
        if findings
        else '<span class="sum-badge amber">REGEX: 0 MATCHES</span>'
    )
    ai_cls = "red" if risk_score >= 70 else ("amber" if risk_score >= 20 else "green")
    ai_badge = f'<span class="sum-badge {ai_cls}">OFFLINE AI: {risk_score}% ({_esc(ai_report["verdict"])})</span>'

    # Card 2: Co-Intelligence Verdict & Action
    if paused:
        act_badge = f'<span class="sum-badge amber">AI RECOMMENDS: {_esc(ai_report["recommended_action"])}</span>'
    elif blocked:
        act_badge = f'<span class="sum-badge red">{_esc(net_trace["waf_action"])}</span>'
    else:
        act_badge = f'<span class="sum-badge green">{_esc(net_trace["waf_action"])}</span>'

    decoded_html = ""
    if ai_report.get("decoded_preview"):
        decoded_html = (
            f'<div class="sum-code">Decoded: <span class="dec">{_esc(ai_report["decoded_preview"])}</span></div>'
        )
    mem_note = f" (Proxy memory: {learned_count} learned rule(s).)" if learned_count else ""
    action_note = _esc(ai_report["reason"]) + mem_note

    # Card 3: Final Outcome
    if paused:
        final_code = "Paused at Proxy :8080 (HTTP 202)."
        final_note = "Human Co-Pilot must approve encoding or confirm blocking below."
    elif blocked:
        final_code = "Server :9000 received 0 bytes."
        final_note = "Threat stopped at the proxy gate before reaching the backend server."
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
                <div class="sum-label">1. INPUT + HYBRID SCAN</div>
                <div class="sum-code">{_esc(user_input)}</div>
                <div class="badge-row">{regex_badge}{ai_badge}</div>
            </div>
            <div class="sum-card">
                <div class="sum-label">2. CO-INTELLIGENCE (AI + HUMAN)</div>
                <div class="badge-row">{act_badge}</div>
                {decoded_html}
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