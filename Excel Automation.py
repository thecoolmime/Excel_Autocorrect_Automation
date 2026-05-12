import pandas as pd
import inflect
from spellchecker import SpellChecker
from functools import lru_cache

# Initialize engines
p = inflect.engine()
spell = SpellChecker()

# Load data
df = pd.read_csv(r"file.csv")
df['Series'] = df['Series'].astype(str).str.strip()

# Create a set of all known phrases (lowercase for normalization)
known_phrases = set(df['Series'].str.lower())

@lru_cache(maxsize=None)
def safe_plural(word):
    plural = p.plural(word)
    return plural if plural != word else ""

@lru_cache(maxsize=None)
def safe_spellcheck(word):
    correction = spell.correction(word)
    return correction if correction != word else ""

def correct_phrase(text):
    if not isinstance(text, str) or not text.strip():
        return ""

    words = text.strip().split()
    original_phrase = ' '.join(words).lower()

    # Try word-by-word corrections
    candidates = []

    for i in range(len(words)):
        # Plural version
        w_plural = safe_plural(words[i])
        if w_plural:
            candidate = words.copy()
            candidate[i] = w_plural
            candidates.append(' '.join(candidate).lower())

        # Spellchecked version
        w_corrected = safe_spellcheck(words[i])
        if w_corrected:
            candidate = words.copy()
            candidate[i] = w_corrected
            candidates.append(' '.join(candidate).lower())

    # Return first match that exists in the dataset
    for phrase in candidates:
        if phrase in known_phrases and phrase != original_phrase:
            return phrase

    return "" # No valid correction found

# Apply corrections
df['Strict_Correction'] = df['Series'].apply(correct_phrase)

# Save it
df.to_excel("strict_phrase_corrections.xlsx", index=False)