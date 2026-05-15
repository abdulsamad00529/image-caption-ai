"""
captioner.py — BLIP image captioning and Visual QA logic.
Models are loaded lazily on first call to avoid slow startup.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

from PIL import Image

# ---------------------------------------------------------------------------
# Lazy model handles
# ---------------------------------------------------------------------------
_caption_processor = None
_caption_model = None
_vqa_processor = None
_vqa_model = None


def _load_caption_model():
    """Load BLIP captioning model on first use."""
    global _caption_processor, _caption_model
    if _caption_model is None:
        from transformers import BlipProcessor, BlipForConditionalGeneration
        print("[BLIP] Loading captioning model (Salesforce/blip-image-captioning-large)…")
        _caption_processor = BlipProcessor.from_pretrained(
            "Salesforce/blip-image-captioning-large"
        )
        _caption_model = BlipForConditionalGeneration.from_pretrained(
            "Salesforce/blip-image-captioning-large"
        )
        _caption_model.eval()
        print("[BLIP] Captioning model ready.")
    return _caption_processor, _caption_model


def _load_vqa_model():
    """Load BLIP VQA model on first use."""
    global _vqa_processor, _vqa_model
    if _vqa_model is None:
        from transformers import BlipProcessor, BlipForQuestionAnswering
        print("[BLIP] Loading VQA model (Salesforce/blip-vqa-base)…")
        _vqa_processor = BlipProcessor.from_pretrained("Salesforce/blip-vqa-base")
        _vqa_model = BlipForQuestionAnswering.from_pretrained("Salesforce/blip-vqa-base")
        _vqa_model.eval()
        print("[BLIP] VQA model ready.")
    return _vqa_processor, _vqa_model


def _to_pil(image) -> Optional[Image.Image]:
    """Normalise input to a PIL RGB Image or return None on failure."""
    if image is None:
        return None
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    try:
        return Image.open(image).convert("RGB")
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Style post-processors (defined before the dispatch dict)
# ---------------------------------------------------------------------------

def _tweet_style(caption: str) -> str:
    """Trim to 240 chars and append emojis."""
    caption = caption.rstrip(".").strip()
    if len(caption) > 240:
        caption = caption[:237] + "…"
    return caption + " 📸✨🔥"


def _alt_text_style(caption: str) -> str:
    """Prepend 'Image of' for accessibility."""
    if not caption.lower().startswith("image of"):
        return "Image of " + caption
    return caption


def _product_style(caption: str) -> str:
    """Capitalise first letter and close with a period."""
    cap = caption.strip().rstrip(".")
    if not cap:
        return caption
    return cap[0].upper() + cap[1:] + "."


# ---------------------------------------------------------------------------
# Style configuration
# ---------------------------------------------------------------------------
_STYLE_PROMPTS = {
    "standard": "",
    "tweet": "a fun social media photo of",
    "alt_text": "an accessible description of",
    "product": "a professional product photo of",
}

_STYLE_POST = {
    "standard": lambda cap: cap,
    "tweet": _tweet_style,
    "alt_text": _alt_text_style,
    "product": _product_style,
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_caption(image, style: str = "standard") -> str:
    """
    Generate a natural language caption for *image*.

    Parameters
    ----------
    image : PIL.Image | file-like | str
        The input image.
    style : str
        One of "standard", "tweet", "alt_text", "product".

    Returns
    -------
    str
        The generated caption formatted for the requested style.
    """
    import torch

    pil_img = _to_pil(image)
    if pil_img is None:
        return "Error: Could not read image. Please upload a valid JPEG/PNG file."

    style = style.lower().replace(" ", "_").replace("-", "_")
    if style not in _STYLE_PROMPTS:
        style = "standard"

    processor, model = _load_caption_model()
    conditional_text = _STYLE_PROMPTS[style]

    with torch.no_grad():
        if conditional_text:
            inputs = processor(pil_img, conditional_text, return_tensors="pt")
        else:
            inputs = processor(pil_img, return_tensors="pt")

        out = model.generate(
            **inputs,
            max_new_tokens=80,
            num_beams=5,
            early_stopping=True,
        )

    raw = processor.decode(out[0], skip_special_tokens=True)
    return _STYLE_POST[style](raw)


def answer_question(image, question: str) -> str:
    """
    Answer a natural language question about *image* using BLIP VQA.

    Parameters
    ----------
    image : PIL.Image | file-like | str
        The input image.
    question : str
        A question about the image.

    Returns
    -------
    str
        The model's answer, or a prompt to ask a question if empty.
    """
    import torch

    if not question or not question.strip():
        return "Please ask a question about the image."

    pil_img = _to_pil(image)
    if pil_img is None:
        return "Error: Could not read image. Please upload a valid JPEG/PNG file."

    processor, model = _load_vqa_model()

    with torch.no_grad():
        inputs = processor(pil_img, question, return_tensors="pt")
        out = model.generate(**inputs, max_new_tokens=50)

    return processor.decode(out[0], skip_special_tokens=True)


def batch_caption(images: list) -> list[str]:
    """
    Generate standard captions for a list of images.

    Parameters
    ----------
    images : list
        A list of PIL images or file-like objects.

    Returns
    -------
    list[str]
        A caption string for each input image.
    """
    return [generate_caption(img, style="standard") for img in images]
