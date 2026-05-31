"""
OceanWatch — Content Filtering

Profanity detection and content sanitization.
"""

import re
from typing import Tuple

# Common profanity words (minimal set — extend or use better-profanity in production)
_PROFANITY_LIST = {
    "spam", "scam", "fake", "hoax", "fraud",
}

_SPAM_PATTERNS = [
    r"(?i)buy\s+now",
    r"(?i)click\s+here",
    r"(?i)free\s+money",
    r"(?i)earn\s+\$",
    r"(?i)congratulations.*winner",
]


def check_profanity(text: str) -> Tuple[bool, list]:
    """
    Check text for profanity and spam patterns.
    Returns (has_issues, list_of_flagged_words).
    """
    flagged = []
    words = set(re.findall(r'\b\w+\b', text.lower()))

    for word in words:
        if word in _PROFANITY_LIST:
            flagged.append(word)

    for pattern in _SPAM_PATTERNS:
        if re.search(pattern, text):
            flagged.append(f"spam_pattern:{pattern}")

    return len(flagged) > 0, flagged


def sanitize_input(text: str) -> str:
    """Basic input sanitization — strip dangerous characters."""
    # Remove potential script injection
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<[^>]+>', '', text)  # Strip HTML tags
    text = text.strip()
    return text


def calculate_content_quality_score(title: str, description: str) -> float:
    """
    Score content quality from 0.0 to 1.0.
    Higher = better quality report.
    """
    score = 0.0

    # Title quality
    if len(title) >= 10:
        score += 0.2
    if len(title) >= 20:
        score += 0.1

    # Description quality
    if len(description) >= 50:
        score += 0.2
    if len(description) >= 150:
        score += 0.2
    if len(description) >= 300:
        score += 0.1

    # Sentence structure
    sentences = description.split('.')
    if len(sentences) >= 3:
        score += 0.1

    # No profanity
    has_issues, _ = check_profanity(f"{title} {description}")
    if not has_issues:
        score += 0.1

    return min(score, 1.0)
