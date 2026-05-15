"""
app.py — AI Image Caption Generator (Gradio 6 compatible).

Tabs:
  1. Caption Generator  - styled captions + hashtags + SEO keywords
  2. Visual Q&A         - BLIP-powered image question answering
  3. Batch Captions     - caption multiple images, download CSV

Run:
    python app.py
"""

from __future__ import annotations

import time
from pathlib import Path

import gradio as gr
import pandas as pd
from PIL import Image

from captioner import generate_caption, answer_question
from hashtag_gen import generate_hashtags, generate_seo_tags

BASE_DIR = Path(__file__).parent

_STYLE_MAP = {
    "Standard": "standard",
    "Tweet": "tweet",
    "Alt-Text": "alt_text",
    "Product Description": "product",
}


# ---------------------------------------------------------------------------
# Handler functions
# ---------------------------------------------------------------------------

def run_caption(image, style_label: str):
    """Generate caption, hashtags, SEO keywords and timing for image."""
    if image is None:
        return "Please upload an image first.", "", "", ""

    style_key = _STYLE_MAP.get(style_label, "standard")
    t0 = time.time()
    caption = generate_caption(image, style=style_key)
    elapsed_ms = int((time.time() - t0) * 1000)

    seo = generate_seo_tags(caption)
    hashtags = seo["hashtags"]
    keywords_str = ", ".join(seo["keywords"])
    timing = f"Inference: {elapsed_ms} ms"
    return caption, hashtags, keywords_str, timing


def char_count(caption: str, style: str) -> str:
    """Return tweet character count, empty string for other styles."""
    if style != "Tweet":
        return ""
    n = len(caption)
    icon = "RED -" if n > 280 else "OK -"
    return f"{icon} {n} / 280 characters"


def run_vqa(image, question: str) -> str:
    """Run BLIP VQA and return the answer string."""
    if image is None:
        return "Please upload an image first."
    return answer_question(image, question)


def run_batch(images):
    """Caption each uploaded image and return DataFrame + CSV path."""
    if not images:
        empty = pd.DataFrame(columns=["Image Name", "Caption", "Hashtags"])
        return empty, None

    if not isinstance(images, list):
        images = [images]

    rows = []
    for img_path in images:
        path_str = (
            img_path if isinstance(img_path, str) else str(img_path)
        )
        name = Path(path_str).name
        try:
            pil = Image.open(path_str).convert("RGB")
            cap = generate_caption(pil, style="standard")
            tags = generate_hashtags(cap, count=8)
        except Exception as exc:
            cap = f"Error: {exc}"
            tags = ""
        rows.append({"Image Name": name, "Caption": cap, "Hashtags": tags})

    df = pd.DataFrame(rows)
    csv_path = str(BASE_DIR / "batch_results.csv")
    df.to_csv(csv_path, index=False)
    return df, csv_path


def run_batch_ui(images):
    """Wrapper that shows the CSV download component after batch run."""
    df, csv_path = run_batch(images)
    if csv_path and Path(csv_path).exists():
        return df, csv_path
    empty = pd.DataFrame(columns=["Image Name", "Caption", "Hashtags"])
    return empty, None


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

def build_ui() -> gr.Blocks:
    """Construct and return the Gradio Blocks application."""

    with gr.Blocks(title="AI Image Caption Generator") as demo:

        gr.Markdown("# AI Image Caption Generator")
        gr.Markdown(
            "Powered by **BLIP** (Salesforce) - "
            "fully local, no API keys needed."
        )

        # ------------------------------------------------------------------ #
        # TAB 1
        # ------------------------------------------------------------------ #
        with gr.Tab("Caption Generator"):
            with gr.Row():
                with gr.Column(scale=1):
                    cap_image = gr.Image(
                        type="pil",
                        label="Upload Image",
                        height=300,
                    )
                    style_dd = gr.Dropdown(
                        choices=list(_STYLE_MAP.keys()),
                        value="Standard",
                        label="Caption Style",
                    )
                    cap_btn = gr.Button(
                        "Generate Caption", variant="primary"
                    )

                with gr.Column(scale=1):
                    cap_output = gr.Textbox(
                        label="Generated Caption",
                        lines=3,
                        placeholder="Caption appears here...",
                    )
                    char_label = gr.Markdown(visible=False)
                    hashtag_output = gr.Textbox(
                        label="Hashtags",
                        lines=2,
                        placeholder="#hashtags appear here...",
                    )
                    keywords_output = gr.Textbox(
                        label="SEO Keywords",
                        lines=2,
                        placeholder="keywords, for, meta, tags",
                    )
                    timing_output = gr.Markdown("")

            cap_btn.click(
                fn=run_caption,
                inputs=[cap_image, style_dd],
                outputs=[
                    cap_output,
                    hashtag_output,
                    keywords_output,
                    timing_output,
                ],
            )

            cap_output.change(
                fn=char_count,
                inputs=[cap_output, style_dd],
                outputs=[char_label],
            )
            style_dd.change(
                fn=char_count,
                inputs=[cap_output, style_dd],
                outputs=[char_label],
            )

        # ------------------------------------------------------------------ #
        # TAB 2
        # ------------------------------------------------------------------ #
        with gr.Tab("Visual Q&A"):
            gr.Markdown(
                "Upload an image and ask BLIP any question about it."
            )
            with gr.Row():
                with gr.Column(scale=1):
                    vqa_image = gr.Image(
                        type="pil",
                        label="Upload Image",
                        height=300,
                    )
                    vqa_question = gr.Textbox(
                        label="Question",
                        placeholder="What color is the sky?",
                        lines=2,
                    )
                    vqa_btn = gr.Button("Ask", variant="primary")

                with gr.Column(scale=1):
                    vqa_answer = gr.Textbox(
                        label="Answer",
                        lines=4,
                        placeholder="Answer appears here...",
                    )

            gr.Markdown(
                "**Try these questions:**\n\n"
                "- What is the main subject of this image?\n"
                "- What color is the dominant object?\n"
                "- Is there a person in this image?\n"
                "- What is the weather like?\n"
                "- What time of day does this look like?"
            )

            vqa_btn.click(
                fn=run_vqa,
                inputs=[vqa_image, vqa_question],
                outputs=[vqa_answer],
            )

        # ------------------------------------------------------------------ #
        # TAB 3
        # ------------------------------------------------------------------ #
        with gr.Tab("Batch Captions"):
            gr.Markdown(
                "Upload up to 5 images at once. "
                "Results download as CSV."
            )
            with gr.Row():
                with gr.Column(scale=1):
                    batch_upload = gr.File(
                        file_count="multiple",
                        label="Upload Images (up to 5)",
                    )
                    batch_btn = gr.Button(
                        "Caption All", variant="primary"
                    )

                with gr.Column(scale=2):
                    batch_table = gr.Dataframe(
                        headers=["Image Name", "Caption", "Hashtags"],
                        label="Results",
                        wrap=True,
                    )
                    batch_csv = gr.File(
                        label="Download CSV",
                        visible=True,
                    )

            batch_btn.click(
                fn=run_batch_ui,
                inputs=[batch_upload],
                outputs=[batch_table, batch_csv],
            )

        gr.Markdown(
            "---\n"
            "Day 6 of 7-Day AI Portfolio Sprint | "
            "Model: Salesforce/blip-image-captioning-large"
        )

    return demo


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 60)
    print("  AI Image Caption Generator")
    print("  Day 6 - 7-Day AI Portfolio Sprint")
    print("=" * 60)
    print()
    print("WARNING: First run downloads ~1 GB of BLIP weights.")
    print("         Subsequent runs load from cache instantly.")
    print()

    app = build_ui()
    app.launch(
        server_name="127.0.0.1",
        share=False,
        show_error=True,
    )
