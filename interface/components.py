# Minimal Gradio UI controls with contextual Human-in-the-Loop Co-Pilot bar.
import gradio as gr
from interface.visualizer import render_masthead, render_idle_state

SPECIMENS = [
    ("Normal", "Hello, this is normal text"),
    ("Math", "5 > 3 & 2 < 4"),
    ("Script XSS", "<script>alert('XSS')</script>"),
    ("Image XSS", "<img src=x onerror=alert(1)>"),
    ("Link XSS", '<a href="javascript:alert(1)">Click me</a>'),
    ("SVG XSS", "<svg onload=alert(1)>"),
    ("Hidden Trick", "<a href=java" + chr(38) + "#115;cript:alert(1)>x</a>"),
]


def build_interface(run_pipeline_fn, resolve_copilot_fn, clear_fn, forget_rules_fn):
    with gr.Blocks(title="Mini-WAF Proxy & Co-Intelligent XSS Shield") as demo:
        pending_payload = gr.State("")

        gr.HTML(render_masthead())

        with gr.Row(elem_classes="preset-row"):
            preset_buttons = []
            for label, payload in SPECIMENS:
                btn = gr.Button(label, elem_classes="preset-btn", size="sm")
                preset_buttons.append((btn, payload))

        user_input = gr.Textbox(
            label="PAYLOAD",
            placeholder="Pick an example above or type text/HTML...",
            lines=2,
            elem_id="payload-input",
        )

        with gr.Row():
            run_button = gr.Button("SEND", elem_id="run-btn", scale=2)
            reset_button = gr.Button("CLEAR", elem_id="reset-btn", scale=1)
            forget_button = gr.Button("RESET MEMORY", elem_id="forget-btn", scale=1, visible=False)
            proxy_mode = gr.Radio(
                choices=["ENCODE", "BLOCK (403)", "CO-PILOT"],
                value="CO-PILOT",
                show_label=False,
                elem_id="mode-radio",
                scale=4,
            )
            speed_mode = gr.Radio(
                choices=["SLOW", "NORMAL", "INSTANT"],
                value="NORMAL",
                show_label=False,
                elem_id="speed-radio",
                scale=3,
            )

        stage_view = gr.HTML(value=render_idle_state())

        # Hidden until Proxy pauses a packet in CO-PILOT mode
        with gr.Row(visible=False, elem_classes="copilot-bar") as copilot_bar:
            approve_btn = gr.Button("APPROVE & ENCODE (200)", elem_id="approve-btn")
            block_btn = gr.Button("CONFIRM BLOCK (403)", elem_id="block-btn")
            learn_btn = gr.Button("BLOCK + TEACH PROXY", elem_id="learn-btn")

        for btn, payload in preset_buttons:
            btn.click(fn=lambda text=payload: text, inputs=None, outputs=user_input)

        run_button.click(
            fn=run_pipeline_fn,
            inputs=[user_input, proxy_mode, speed_mode],
            outputs=[stage_view, copilot_bar, pending_payload, forget_button],
        )

        approve_btn.click(
            fn=lambda p, s: resolve_copilot_fn(p, s, "APPROVE_ENCODE"),
            inputs=[pending_payload, speed_mode],
            outputs=[stage_view, copilot_bar, pending_payload, forget_button],
        )

        block_btn.click(
            fn=lambda p, s: resolve_copilot_fn(p, s, "CONFIRM_BLOCK"),
            inputs=[pending_payload, speed_mode],
            outputs=[stage_view, copilot_bar, pending_payload, forget_button],
        )

        learn_btn.click(
            fn=lambda p, s: resolve_copilot_fn(p, s, "BLOCK_AND_LEARN"),
            inputs=[pending_payload, speed_mode],
            outputs=[stage_view, copilot_bar, pending_payload, forget_button],
        )

        reset_button.click(
            fn=clear_fn,
            inputs=None,
            outputs=[user_input, stage_view, copilot_bar, pending_payload],
        )

        forget_button.click(
            fn=forget_rules_fn,
            inputs=None,
            outputs=[stage_view, copilot_bar, pending_payload, forget_button],
        )

    return demo