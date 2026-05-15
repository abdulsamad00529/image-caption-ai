"""
hashtag_gen.py — Lightweight hashtag and SEO tag generation from captions.
No external NLP libraries required; uses simple tokenisation and keyword rules.
"""

from __future__ import annotations

import re
import string

# ---------------------------------------------------------------------------
# Stop words (common English words with no semantic value for hashtags)
# ---------------------------------------------------------------------------
_STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "up", "about", "into", "through", "during",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "will", "would", "could", "should", "may", "might",
    "this", "that", "these", "those", "it", "its", "as", "so", "if", "then",
    "there", "their", "they", "we", "you", "he", "she", "i", "my", "your",
    "his", "her", "our", "can", "not", "no", "very", "just", "also",
    "some", "any", "all", "each", "than", "over", "under", "while",
    "image", "photo", "picture", "view", "shows", "show", "two", "three",
    "one", "many", "large", "small",
}

# ---------------------------------------------------------------------------
# Category detection: keyword set → category hashtag list
# ---------------------------------------------------------------------------
_CATEGORY_MAP = {
    "nature": {
        "keywords": {"tree", "forest", "mountain", "river", "lake", "sky", "cloud",
                     "flower", "grass", "ocean", "beach", "sunset", "sunrise",
                     "nature", "outdoor", "landscape", "hill", "valley", "field",
                     "animal", "bird", "wildlife", "leaf", "leaves", "garden"},
        "tags": ["#nature", "#naturephotography", "#outdoors", "#landscape", "#wildlife"],
    },
    "food": {
        "keywords": {"food", "meal", "dish", "plate", "bowl", "cup", "drink",
                     "restaurant", "kitchen", "cooking", "baked", "fresh",
                     "salad", "pizza", "burger", "coffee", "cake", "bread",
                     "fruit", "vegetable", "meat", "soup", "pasta", "rice",
                     "dessert", "breakfast", "lunch", "dinner", "snack"},
        "tags": ["#food", "#foodphotography", "#foodie", "#delicious", "#yummy"],
    },
    "travel": {
        "keywords": {"city", "street", "building", "architecture", "bridge", "road",
                     "travel", "journey", "destination", "landmark", "skyline",
                     "urban", "downtown", "museum", "market", "harbour", "harbor",
                     "village", "town", "tourist", "wanderlust"},
        "tags": ["#travel", "#travelgram", "#wanderlust", "#explore", "#citylife"],
    },
    "tech": {
        "keywords": {"computer", "laptop", "phone", "screen", "keyboard", "monitor",
                     "desk", "office", "technology", "device", "gadget", "robot",
                     "code", "software", "hardware", "data", "digital", "ai",
                     "workspace", "setup"},
        "tags": ["#tech", "#technology", "#workspace", "#productivity", "#innovation"],
    },
    "lifestyle": {
        "keywords": {"person", "people", "man", "woman", "child", "family", "friends",
                     "portrait", "smile", "happy", "life", "living", "home",
                     "style", "fashion", "fitness", "yoga", "sport", "exercise",
                     "wellness", "health", "beauty"},
        "tags": ["#lifestyle", "#lifestyleblogger", "#daily", "#instagood", "#photooftheday"],
    },
    "business": {
        "keywords": {"meeting", "conference", "presentation", "team", "work",
                     "business", "professional", "corporate", "office", "suit",
                     "chart", "graph", "finance", "money", "strategy", "project",
                     "startup"},
        "tags": ["#business", "#entrepreneur", "#professional", "#success", "#leadership"],
    },
}

# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------

def _clean_token(word: str) -> str:
    """Strip punctuation and lowercase a single word."""
    return word.strip(string.punctuation).lower()


def extract_keywords(caption: str) -> list[str]:
    """
    Extract meaningful keywords from *caption* using lightweight NLP.

    Splits on whitespace, removes stop words and short tokens, and
    deduplicates while preserving order.

    Parameters
    ----------
    caption : str
        A natural language image caption.

    Returns
    -------
    list[str]
        Cleaned, de-duplicated keywords in order of appearance.
    """
    tokens = caption.split()
    seen: set[str] = set()
    keywords: list[str] = []
    for token in tokens:
        cleaned = _clean_token(token)
        if (
            cleaned
            and len(cleaned) > 2
            and cleaned not in _STOP_WORDS
            and cleaned not in seen
            and re.match(r"^[a-zA-Z]+$", cleaned)
        ):
            seen.add(cleaned)
            keywords.append(cleaned)
    return keywords


def _detect_categories(keywords: list[str]) -> list[str]:
    """Return category-specific hashtag lists that match *keywords*."""
    kw_set = set(keywords)
    matched: list[str] = []
    for cat_data in _CATEGORY_MAP.values():
        if kw_set & cat_data["keywords"]:
            matched.extend(cat_data["tags"])
    return matched


def generate_hashtags(caption: str, count: int = 10) -> str:
    """
    Generate a space-separated hashtag string from *caption*.

    Combines keyword-based hashtags with category-specific ones and
    trims the result to *count* tags.

    Parameters
    ----------
    caption : str
        Image caption text.
    count : int
        Maximum number of hashtags to return.

    Returns
    -------
    str
        Formatted string: ``#tag1 #tag2 #tag3…``
    """
    keywords = extract_keywords(caption)
    kw_tags = [f"#{kw}" for kw in keywords]
    cat_tags = _detect_categories(keywords)

    # Merge, deduplicate, cap length
    seen: set[str] = set()
    all_tags: list[str] = []
    for tag in kw_tags + cat_tags:
        if tag not in seen:
            seen.add(tag)
            all_tags.append(tag)
        if len(all_tags) >= count:
            break

    return " ".join(all_tags) if all_tags else "#photo #image #ai"


def generate_seo_tags(caption: str) -> dict:
    """
    Build a structured dictionary of SEO and social metadata from *caption*.

    Parameters
    ----------
    caption : str
        Image caption text.

    Returns
    -------
    dict
        Keys:
        - ``hashtags``    – Instagram-style string (up to 15 tags)
        - ``twitter_tags``– Twitter-style string (max 3 tags)
        - ``keywords``    – list of raw keyword strings for <meta> tags
        - ``alt_text``    – accessibility-friendly description string
    """
    keywords = extract_keywords(caption)

    instagram = generate_hashtags(caption, count=15)

    twitter_kws = keywords[:3] if keywords else ["photo"]
    twitter = " ".join(f"#{kw}" for kw in twitter_kws)

    alt = caption.strip()
    if not alt.lower().startswith("image of"):
        alt = "Image of " + alt

    return {
        "hashtags": instagram,
        "twitter_tags": twitter,
        "keywords": keywords[:10],
        "alt_text": alt,
    }
