# Minimal Gradio UI controls for the 3-node TCP/HTTP Mini-WAF demonstrator.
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


def clear_all():
    return "", render_idle_state()


def build_interface(run_pipeline_fn):
    with gr.Blocks(title="Mini-WAF Proxy & XSS Encoder") as demo:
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
            proxy_mode = gr.Radio(
                choices=["ENCODE", "BLOCK (403)"],
                value="ENCODE",
                show_label=False,
                elem_id="mode-radio",
                scale=3,
            )
            speed_mode = gr.Radio(
                choices=["SLOW", "NORMAL", "INSTANT"],
                value="NORMAL",
                show_label=False,
                elem_id="speed-radio",
                scale=3,
            )

        stage_view = gr.HTML(value=render_idle_state())

        for btn, payload in preset_buttons:
            btn.click(fn=lambda text=payload: text, inputs=None, outputs=user_input)

        run_button.click(
            fn=run_pipeline_fn,
            inputs=[user_input, proxy_mode, speed_mode],
            outputs=stage_view,
        )

        reset_button.click(
            fn=clear_all,
            inputs=None,
            outputs=[user_input, stage_view],
        )

    return demo