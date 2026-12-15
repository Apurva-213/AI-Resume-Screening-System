"""Text cleaning and NLP preprocessing with a graceful spaCy fallback."""

import re
from functools import lru_cache

try:
    import spacy
except ImportError:  # pragma: no cover - dependency is declared in requirements
    spacy = None


@lru_cache(maxsize=1)
def _load_nlp():
    if spacy is None:
        return None
    # Prefer the full English model when installed. The blank model provides
    # tokenization only and keeps first-run setup lightweight.
    try:
        return spacy.load("en_core_web_sm", disable=["ner", "parser"])
    except OSError:
        return spacy.blank("en")


def preprocess_text(text: str) -> str:
    """Normalize resume/JD text for TF-IDF while retaining useful skill tokens."""
    text = (text or "").lower()
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"[^a-z0-9+#./\s-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    nlp = _load_nlp()
    if nlp is None:
        return text

    doc = nlp(text)
    tokens = []
    for token in doc:
        if token.is_space or token.is_punct or token.is_stop:
            continue
        lemma = token.lemma_.strip() if token.lemma_ and token.lemma_ != "-PRON-" else token.text
        tokens.append(lemma or token.text)
    return " ".join(tokens)
