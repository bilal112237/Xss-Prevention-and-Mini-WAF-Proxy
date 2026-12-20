# Main entry point: runs the 3-node TCP/HTTP network and serves the smooth animated UI.
import time
from interface.components import build_interface
from interface.styles import CUSTOM_CSS, CUSTOM_HEAD
from interface.visualizer import render_idle_state, render_animation
from network.client import ensure_network_running, send_through_proxy
from security.detector import detect_xss
from security.encoder import analyze_encoding

SPEED_SCALES = {
    "SLOW": 1.65,
    "NORMAL": 1.0,
    "INSTANT": 0.01,
}


def run_pipeline(user_input, proxy_mode, speed_mode):
    """Send payload over real TCP sockets and return the 60fps animated stage."""
    if not user_input or not user_input.strip():
        return render_idle_state()

    net_trace = send_through_proxy(user_input, proxy_mode)
    findings = detect_xss(user_input)
    encoding_data = analyze_encoding(user_input)
    speed_scale = SPEED_SCALES.get(speed_mode, 1.0)
    run_id = str(time.time_ns())

    return render_animation(
        run_id=run_id,
        speed_scale=speed_scale,
        user_input=user_input,
        findings=findings,
        encoding_data=encoding_data,
        net_trace=net_trace,
    )


ensure_network_running()
demo = build_interface(run_pipeline)

if __name__ == "__main__":
    demo.launch(css=CUSTOM_CSS, head=CUSTOM_HEAD)