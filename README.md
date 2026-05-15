# 🖼️ AI Image Caption Generator

> Automatically generate captions, hashtags, and visual Q&A answers for any image — powered by BLIP, running fully local with no API keys.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![HuggingFace](https://img.shields.io/badge/HuggingFace-BLIP-yellow?logo=huggingface)
![Gradio](https://img.shields.io/badge/Gradio-4.31-orange?logo=gradio)
![BLIP](https://img.shields.io/badge/Model-BLIP--Large-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## What It Does

Upload any image and this app will:
- Generate a natural language caption using **BLIP-Large**
- Format the caption for **tweets, alt-text, or product descriptions**
- Auto-generate **SEO hashtags** and metadata keywords
- Answer any **natural language question** about the image (Visual QA)
- Batch-caption **multiple images** and export results to CSV

---

## Features

- **4 Caption Styles** — Standard, Tweet (≤280 chars + emojis), Alt-Text (accessibility), Product Description
- **Visual Question Answering** — Ask "Is there a person in the image?" and get an instant answer
- **Hashtag Engine** — Auto-detects category (nature/food/travel/tech/business/lifestyle) and generates relevant tags
- **SEO Metadata** — Returns Instagram hashtags, Twitter tags, keyword list, and alt-text in one call
- **Batch Mode** — Caption up to 5 images at once, download results as CSV
- **100% Local** — Models run on your machine; no internet needed after first download
- **CPU-friendly** — No GPU required; works on any modern laptop

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate sample images (optional)
python generate_samples.py

# 3. Launch the app
python app.py
```

Open your browser at **http://localhost:7860**

> ⚠️ **First run:** BLIP models (~1 GB total) are downloaded automatically from HuggingFace Hub.
> Subsequent runs load from cache and start in seconds.

---

## How BLIP Works

BLIP (Bootstrapped Language-Image Pretraining) is a vision-language model that learns to connect images and text by training on hundreds of millions of image-caption pairs from the internet. It uses a visual encoder (ViT) to turn pixels into feature vectors, then a language decoder (BERT-style transformer) to convert those features into natural English sentences. For Visual QA, a second model variant is fine-tuned to predict short, precise answers instead of open-ended descriptions.

---

## Use Cases

| Who | How They Use It |
|-----|-----------------|
| **Content Creators** | Generate hashtag-rich captions for Instagram/TikTok in one click |
| **Accessibility Teams** | Produce WCAG-compliant alt-text for every image on a website |
| **E-commerce Teams** | Auto-generate professional product descriptions from photos |
| **Social Media Managers** | Draft tweet-length captions with emojis, ready to post |

---

## Demo

> 🎬 *Coming soon — Hugging Face Spaces deployment*

---

## Project Structure

```
image-caption-ai/
├── app.py                  # Gradio UI (3 tabs)
├── captioner.py            # BLIP caption + VQA inference
├── hashtag_gen.py          # Keyword extraction + hashtag generation
├── requirements.txt        # Pinned dependencies
├── generate_samples.py     # Creates sample images with PIL
├── download_samples.py     # Downloads real photos (requires internet)
└── sample_images/
    ├── nature.jpg
    ├── city.jpg
    ├── food.jpg
    └── workspace.jpg
```

---

## License

MIT © 2024 — Free to use, modify, and distribute.
