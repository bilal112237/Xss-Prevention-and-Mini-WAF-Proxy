# Main entry point: 3-node TCP/HTTP Mini-WAF with 100% Offline Co-Intelligence.
import time
import gradio as gr
from interface.components import build_interface
from interface.styles import CUSTOM_CSS, CUSTOM_HEAD
from interface.visualizer import render_idle_state, render_animation
from network.client import ensure_network_running, send_through_proxy
from security.detector import detect_xss
from security.encoder import analyze_encoding
from security.ai_analyst import (
    analyze_payload_offline,
    clear_learned_signatures,
    get_learned_count,
)

SPEED_SCALES = {
    "SLOW": 1.65,
    "NORMAL": 1.0,
    "INSTANT": 0.01,
}


def _forget_btn_update():
    count = get_learned_count()
    return gr.update(visible=count > 0, value=f"RESET MEMORY ({count})")


def run_pipeline(user_input, proxy_mode, speed_mode):
    """Send payload over TCP sockets and return the 60fps animated stage."""
    if not user_input or not user_input.strip():
        return (
            render_idle_state(get_learned_count()),
            gr.update(visible=False),
            "",
            _forget_btn_update(),
        )

    ai_report = analyze_payload_offline(user_input)
    net_trace = send_through_proxy(user_input, proxy_mode)
    findings = detect_xss(user_input)
    encoding_data = analyze_encoding(user_input)

    html_out = render_animation(
        run_id=str(time.time_ns()),
        speed_scale=SPEED_SCALES.get(speed_mode, 1.0),
        user_input=user_input,
        findings=findings,
        encoding_data=encoding_data,
        ai_report=ai_report,
        net_trace=net_trace,
        learned_count=get_learned_count(),
    )

    is_paused = net_trace["paused"]
    return (
        html_out,
        gr.update(visible=is_paused),
        user_input if is_paused else "",
        _forget_btn_update(),
    )


def resolve_copilot(pending_payload, speed_mode, human_decision):
    """Send the Human Co-Pilot's final decision back to Proxy :8080 over TCP."""
    if not pending_payload:
        return (
            render_idle_state(get_learned_count()),
            gr.update(visible=False),
            "",
            _forget_btn_update(),
        )

    ai_report = analyze_payload_offline(pending_payload)
    net_trace = send_through_proxy(pending_payload, "CO-PILOT", human_decision=human_decision)
    findings = detect_xss(pending_payload)
    encoding_data = analyze_encoding(pending_payload)

    html_out = render_animation(
        run_id=str(time.time_ns()),
        speed_scale=SPEED_SCALES.get(speed_mode, 1.0),
        user_input=pending_payload,
        findings=findings,
        encoding_data=encoding_data,
        ai_report=ai_report,
        net_trace=net_trace,
        learned_count=get_learned_count(),
    )

    return html_out, gr.update(visible=False), "", _forget_btn_update()


def clear_all():
    return "", render_idle_state(get_learned_count()), gr.update(visible=False), ""


def forget_rules():
    clear_learned_signatures()
    return render_idle_state(0), gr.update(visible=False), "", gr.update(visible=False)


ensure_network_running()
demo = build_interface(run_pipeline, resolve_copilot, clear_all, forget_rules)

if __name__ == "__main__":
    demo.launch(css=CUSTOM_CSS, head=CUSTOM_HEAD)