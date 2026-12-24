# Minimal Swiss technical styling + 60fps 3-node TCP tunnel & Co-Pilot animations.

CUSTOM_HEAD = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
"""

CUSTOM_CSS = """
:root {
    --bg: #0C0C0B;
    --panel: #141412;
    --panel-2: #1A1A17;
    --line: #282723;
    --line-hi: #3F3D36;
    --ink: #F2EFE9;
    --ink-dim: #979389;
    --ink-faint: #5F5C55;
    --red: #E54836;
    --red-bg: rgba(229, 72, 54, 0.14);
    --amber: #E0A229;
    --amber-bg: rgba(224, 162, 41, 0.14);
    --green: #38B87C;
    --green-bg: rgba(56, 184, 124, 0.14);
    --sans: 'Space Grotesk', -apple-system, sans-serif;
    --mono: 'IBM Plex Mono', Consolas, monospace;
}

body, .gradio-container {
    background: var(--bg) !important;
    color: var(--ink) !important;
    font-family: var(--sans) !important;
    max-width: 1100px !important;
    margin: 0 auto !important;
}

.gradio-container .block,
.gradio-container .form,
.gradio-container .panel {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 0 !important;
}

/* Header */
.lab-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-top: 2px solid var(--ink);
    border-bottom: 1px solid var(--line);
    padding: 14px 0 12px 0;
    margin-bottom: 14px;
    gap: 12px;
    flex-wrap: wrap;
}
.lab-head h1 {
    margin: 0;
    font-size: 22px;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: var(--ink);
}
.lab-ports {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.08em;
    color: var(--ink-dim);
}

/* Preset Pills */
.preset-row { gap: 6px !important; flex-wrap: wrap !important; margin-bottom: 4px !important; }
.preset-btn {
    background: var(--panel) !important;
    border: 1px solid var(--line) !important;
    border-radius: 2px !important;
    color: var(--ink-dim) !important;
    font-family: var(--mono) !important;
    font-size: 11px !important;
    padding: 6px 10px !important;
    min-width: auto !important;
}
.preset-btn:hover { border-color: var(--ink) !important; color: var(--ink) !important; }

/* Input & Controls */
#payload-input textarea {
    background: var(--panel) !important;
    border: 1px solid var(--line-hi) !important;
    border-radius: 2px !important;
    color: var(--ink) !important;
    font-family: var(--mono) !important;
    font-size: 13.5px !important;
    padding: 11px 13px !important;
}
#payload-input textarea:focus { border-color: var(--ink) !important; outline: none !important; }
#payload-input label span {
    font-family: var(--mono) !important;
    font-size: 10px !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: var(--ink-dim) !important;
}

#run-btn {
    background: var(--ink) !important;
    color: var(--bg) !important;
    border: 1px solid var(--ink) !important;
    border-radius: 2px !important;
    font-family: var(--mono) !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    height: 40px !important;
}
#run-btn:hover { background: #FFFFFF !important; }

#reset-btn, #forget-btn {
    background: transparent !important;
    color: var(--ink-dim) !important;
    border: 1px solid var(--line-hi) !important;
    border-radius: 2px !important;
    font-family: var(--mono) !important;
    font-size: 11px !important;
    letter-spacing: 0.08em !important;
    height: 40px !important;
}
#reset-btn:hover, #forget-btn:hover { border-color: var(--ink) !important; color: var(--ink) !important; }

#mode-radio .wrap, #speed-radio .wrap { display: flex !important; gap: 6px !important; flex-wrap: wrap !important; }
#mode-radio label, #speed-radio label {
    background: var(--panel) !important;
    border: 1px solid var(--line) !important;
    border-radius: 2px !important;
    font-family: var(--mono) !important;
    font-size: 11px !important;
    color: var(--ink-dim) !important;
    padding: 8px 10px !important;
}
#mode-radio label.selected, #speed-radio label.selected {
    border-color: var(--ink) !important;
    color: var(--ink) !important;
    background: var(--panel-2) !important;
}

/* Contextual Co-Pilot Decision Bar */
.copilot-bar {
    margin-top: 10px !important;
    padding: 10px 12px !important;
    border: 1px solid var(--amber) !important;
    background: var(--amber-bg) !important;
    gap: 8px !important;
    align-items: center !important;
}
#approve-btn {
    background: var(--green-bg) !important;
    border: 1px solid var(--green) !important;
    color: var(--green) !important;
    border-radius: 2px !important;
    font-family: var(--mono) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    height: 38px !important;
}
#approve-btn:hover { background: var(--green) !important; color: #08140E !important; }

#block-btn {
    background: var(--red-bg) !important;
    border: 1px solid var(--red) !important;
    color: var(--red) !important;
    border-radius: 2px !important;
    font-family: var(--mono) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    height: 38px !important;
}
#block-btn:hover { background: var(--red) !important; color: #FFFFFF !important; }

#learn-btn {
    background: var(--amber) !important;
    border: 1px solid var(--amber) !important;
    color: #0C0C0B !important;
    border-radius: 2px !important;
    font-family: var(--mono) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    height: 38px !important;
}
#learn-btn:hover { filter: brightness(1.08); }

/* ================= MAIN 3-NODE TUNNEL STAGE ================= */
.net-stage {
    margin-top: 12px;
    border: 1px solid var(--line);
    background: var(--panel);
}

.tunnel-canvas {
    padding: 28px 22px 22px 22px;
    background: radial-gradient(circle at 50% 0%, #171714 0%, #0D0D0C 72%);
    border-bottom: 1px solid var(--line);
}

.topology-row {
    display: grid;
    grid-template-columns: 185px 1fr 210px 1fr 185px;
    align-items: center;
    gap: 0;
}

.node-card {
    position: relative;
    border: 1px solid var(--line-hi);
    background: var(--panel);
    padding: 16px 14px;
    font-family: var(--mono);
    overflow: hidden;
    z-index: 2;
}
.node-tag {
    font-size: 10px;
    letter-spacing: 0.12em;
    color: var(--ink-faint);
    text-transform: uppercase;
}
.node-name {
    font-family: var(--sans);
    font-size: 15px;
    font-weight: 600;
    color: var(--ink);
    margin: 4px 0 3px 0;
}
.node-port {
    font-size: 11.5px;
    color: var(--ink-dim);
}
.node-pill {
    display: inline-block;
    margin-top: 10px;
    padding: 3px 7px;
    font-size: 10px;
    letter-spacing: 0.08em;
    border: 1px solid var(--line-hi);
    color: var(--ink-dim);
    background: var(--bg);
}

.proxy-scan-bar {
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent 0%, rgba(224, 162, 41, 0.24) 50%, transparent 100%);
    transform: translateX(-100%);
    pointer-events: none;
}

/* TCP Tunnels */
.tunnel-pipe {
    position: relative;
    height: 76px;
    background: #090908;
    border-top: 1px solid var(--line-hi);
    border-bottom: 1px solid var(--line-hi);
    overflow: hidden;
}
.tunnel-lane-divider {
    position: absolute;
    top: 50%;
    left: 0;
    right: 0;
    border-top: 1px dashed #262521;
}
.tunnel-meta-top {
    position: absolute;
    top: 4px;
    left: 8px;
    font-family: var(--mono);
    font-size: 9px;
    letter-spacing: 0.1em;
    color: var(--ink-faint);
    pointer-events: none;
}
.tunnel-meta-bot {
    position: absolute;
    bottom: 4px;
    right: 8px;
    font-family: var(--mono);
    font-size: 9px;
    letter-spacing: 0.1em;
    color: var(--ink-faint);
    pointer-events: none;
}

/* Moving Packet Capsules */
.pkt {
    position: absolute;
    height: 22px;
    padding: 0 9px;
    display: inline-flex;
    align-items: center;
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.06em;
    border-radius: 2px;
    white-space: nowrap;
    opacity: 0;
    will-change: left, transform, opacity;
}
.pkt-top { top: 28%; }
.pkt-bot { top: 72%; }
.pkt.amber { background: var(--amber); color: #0C0C0B; box-shadow: 0 0 14px rgba(224, 162, 41, 0.55); }
.pkt.red { background: var(--red); color: #FFFFFF; box-shadow: 0 0 14px rgba(229, 72, 54, 0.6); }
.pkt.green { background: var(--green); color: #08140E; box-shadow: 0 0 14px rgba(56, 184, 124, 0.55); }

/* Tunnel Barriers (Red 403 or Amber Co-Pilot Hold) */
.tunnel-barrier {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: repeating-linear-gradient(
        -45deg,
        rgba(229, 72, 54, 0.10),
        rgba(229, 72, 54, 0.10) 8px,
        transparent 8px,
        transparent 16px
    );
    border-left: 4px solid var(--red);
    transform-origin: top;
    transform: scaleY(0);
    opacity: 0;
}
.tunnel-barrier span {
    font-family: var(--mono);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.12em;
    color: var(--red);
    background: #0C0C0B;
    border: 1px solid var(--red);
    padding: 3px 8px;
}
.tunnel-barrier.hold {
    background: repeating-linear-gradient(
        -45deg,
        rgba(224, 162, 41, 0.10),
        rgba(224, 162, 41, 0.10) 8px,
        transparent 8px,
        transparent 16px
    );
    border-left: 4px solid var(--amber);
}
.tunnel-barrier.hold span {
    color: var(--amber);
    border-color: var(--amber);
}

/* ================= SYNCHRONIZED ANIMATION TIMELINES ================= */
/* Flow A: ENCODE AND FORWARD */
.flow-encode .t1-req { animation: travelRight calc(1.05s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(0.08s * var(--s)) both; }
.flow-encode .proxy-scan-bar { animation: scanAcross calc(0.9s * var(--s)) ease-in-out calc(1.05s * var(--s)) both; }
.flow-encode .node-proxy { animation: pulseAmberThenGreen calc(1.15s * var(--s)) ease calc(1.05s * var(--s)) forwards; }
.flow-encode .t2-req { animation: travelRight calc(1.05s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(1.95s * var(--s)) both; }
.flow-encode .node-server { animation: lockGreen calc(0.45s * var(--s)) ease calc(2.95s * var(--s)) forwards; }
.flow-encode .t2-res { animation: travelLeft calc(0.95s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(3.25s * var(--s)) both; }
.flow-encode .t1-res { animation: travelLeft calc(0.95s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(4.2s * var(--s)) both; }
.flow-encode .node-client { animation: lockGreen calc(0.45s * var(--s)) ease calc(5.05s * var(--s)) forwards; }
.flow-encode .summary-grid { animation: fadeUp calc(0.35s * var(--s)) ease calc(2.0s * var(--s)) both; }

/* Flow B: BLOCKED (403) */
.flow-block .t1-req { animation: travelRight calc(1.05s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(0.08s * var(--s)) both; }
.flow-block .proxy-scan-bar { animation: scanAcross calc(0.8s * var(--s)) ease-in-out calc(1.05s * var(--s)) both; }
.flow-block .node-proxy { animation: lockRed calc(0.45s * var(--s)) ease calc(1.75s * var(--s)) forwards; }
.flow-block .tunnel-barrier { animation: dropBarrier calc(0.35s * var(--s)) cubic-bezier(0.2, 0.9, 0.3, 1) calc(1.8s * var(--s)) forwards; }
.flow-block .t1-res { animation: travelLeft calc(1.0s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(2.1s * var(--s)) both; }
.flow-block .node-client { animation: lockRed calc(0.45s * var(--s)) ease calc(3.0s * var(--s)) forwards; }
.flow-block .node-server { animation: lockGreen calc(0.45s * var(--s)) ease calc(1.9s * var(--s)) forwards; }
.flow-block .summary-grid { animation: fadeUp calc(0.35s * var(--s)) ease calc(1.95s * var(--s)) both; }

/* Flow C: CO-PILOT PAUSED (AWAITING HUMAN) */
.flow-pause .t1-req { animation: travelRight calc(1.05s * var(--s)) cubic-bezier(0.4, 0, 0.2, 1) calc(0.08s * var(--s)) both; }
.flow-pause .proxy-scan-bar { animation: scanAcross calc(0.95s * var(--s)) ease-in-out calc(1.05s * var(--s)) infinite; }
.flow-pause .node-proxy { animation: holdAmber calc(0.45s * var(--s)) ease calc(1.05s * var(--s)) forwards; }
.flow-pause .tunnel-barrier.hold { animation: dropBarrier calc(0.35s * var(--s)) cubic-bezier(0.2, 0.9, 0.3, 1) calc(1.2s * var(--s)) forwards; }
.flow-pause .summary-grid { animation: fadeUp calc(0.35s * var(--s)) ease calc(1.15s * var(--s)) both; }

/* Legend */
.flow-legend {
    margin-top: 18px;
    display: flex;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    font-family: var(--mono);
    font-size: 11px;
    color: var(--ink-dim);
}
.legend-item { display: inline-flex; align-items: center; gap: 7px; }
.dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
.dot.amber { background: var(--amber); }
.dot.green { background: var(--green); }
.dot.red { background: var(--red); }

/* ================= COMPACT 3-CARD SUMMARY ================= */
.summary-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    border-bottom: 1px solid var(--line);
}
.sum-card {
    padding: 15px 17px;
    border-right: 1px solid var(--line);
    display: flex;
    flex-direction: column;
    gap: 8px;
}
.sum-card:last-child { border-right: none; }
.sum-label {
    font-family: var(--mono);
    font-size: 10px;
    letter-spacing: 0.12em;
    color: var(--ink-faint);
    text-transform: uppercase;
}
.sum-code {
    background: var(--bg);
    border: 1px solid var(--line);
    padding: 9px 10px;
    font-family: var(--mono);
    font-size: 12px;
    color: var(--ink);
    word-break: break-all;
    line-height: 1.5;
}
.sum-code .ent { color: var(--green); background: var(--green-bg); padding: 0 2px; }
.sum-code .dec { color: var(--amber); background: var(--amber-bg); padding: 0 2px; }
.badge-row { display: flex; flex-wrap: wrap; gap: 6px; }
.sum-badge {
    font-family: var(--mono);
    font-size: 10px;
    padding: 3px 7px;
    border: 1px solid var(--line-hi);
    color: var(--ink-dim);
}
.sum-badge.red { border-color: var(--red); color: var(--red); background: var(--red-bg); }
.sum-badge.amber { border-color: var(--amber); color: var(--amber); background: var(--amber-bg); }
.sum-badge.green { border-color: var(--green); color: var(--green); background: var(--green-bg); }
.sum-note { font-size: 12.5px; color: var(--ink-dim); line-height: 1.45; }

/* Collapsible Raw HTTP Drawer */
.packet-drawer { background: var(--bg); font-family: var(--mono); }
.packet-drawer summary {
    padding: 12px 18px;
    font-size: 11px;
    letter-spacing: 0.08em;
    color: var(--ink-dim);
    cursor: pointer;
    user-select: none;
    list-style: none;
    display: flex;
    justify-content: space-between;
}
.packet-drawer summary:hover { color: var(--ink); }
.drawer-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 0 18px 18px 18px; }
.drawer-box { border: 1px solid var(--line); background: var(--panel); padding: 12px; }
.drawer-title { font-size: 10px; letter-spacing: 0.1em; color: var(--ink-faint); margin-bottom: 8px; }
.drawer-pre {
    margin: 0;
    font-family: var(--mono);
    font-size: 11px;
    line-height: 1.55;
    color: var(--ink);
    white-space: pre-wrap;
    word-break: break-all;
}
.idle-hint { padding: 16px 20px; text-align: center; font-family: var(--mono); font-size: 12px; color: var(--ink-dim); }

/* Keyframes */
@keyframes travelRight {
    0%   { left: 0%;   transform: translate(0%, -50%) scale(0.86);   opacity: 0; }
    10%  { left: 10%;  transform: translate(-10%, -50%) scale(1);    opacity: 1; }
    90%  { left: 90%;  transform: translate(-90%, -50%) scale(1);    opacity: 1; }
    100% { left: 100%; transform: translate(-100%, -50%) scale(0.86); opacity: 0; }
}
@keyframes travelLeft {
    0%   { left: 100%; transform: translate(-100%, -50%) scale(0.86); opacity: 0; }
    10%  { left: 90%;  transform: translate(-90%, -50%) scale(1);     opacity: 1; }
    90%  { left: 10%;  transform: translate(-10%, -50%) scale(1);     opacity: 1; }
    100% { left: 0%;   transform: translate(0%, -50%) scale(0.86);    opacity: 0; }
}
@keyframes scanAcross {
    0%   { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}
@keyframes pulseAmberThenGreen {
    0%   { border-color: var(--amber); background: var(--amber-bg); }
    65%  { border-color: var(--amber); background: var(--amber-bg); }
    100% { border-color: var(--green); background: var(--panel); }
}
@keyframes holdAmber {
    to { border-color: var(--amber); background: var(--amber-bg); }
}
@keyframes lockGreen { to { border-color: var(--green); } }
@keyframes lockRed { to { border-color: var(--red); background: var(--red-bg); } }
@keyframes dropBarrier {
    0%   { transform: scaleY(0); opacity: 0; }
    100% { transform: scaleY(1); opacity: 1; }
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(5px); }
    to   { opacity: 1; transform: translateY(0); }
}

@media (max-width: 860px) {
    .topology-row { grid-template-columns: 1fr; gap: 10px; }
    .tunnel-pipe { height: 58px; }
    .summary-grid, .drawer-grid { grid-template-columns: 1fr; }
    .sum-card { border-right: none; border-bottom: 1px solid var(--line); }
}
"""