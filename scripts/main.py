# scripts/main.py
# --- Step 1: Load dataset sample ---
from datasets import load_dataset
from phonemizer import phonemize

# Load 100 English samples just to test
print("Loading dataset...")
ds = load_dataset("mlcommons/ml_spoken_words", "en", split="train[:100]", trust_remote_code=True)

# Show one example
example = ds[0]
print("\nExample:", example)

# --- Step 2: Convert text to sounds ---
word = example["keyword"]
print("\nWord:", word)

phones = phonemize(word, language='en-us')
print("Phonemes:", phones)
