# scripts/make_phoneme_csv.py
import pandas as pd
from datasets import load_dataset
from tqdm import tqdm
from gruut import sentences
import re

# Languages from FLEURS
languages = ["en_us", "es_419", "fr_fr", "de_de"]

# Map to Gruut supported codes
lang_map = {
    "en_us": "en-us",
    "es_419": "es",
    "fr_fr": "fr-fr",
    "de_de": "de-de"
}

def clean_text(t):
    """Remove extra punctuation and spaces."""
    t = re.sub(r"[^a-zA-Záéíóúüñàâçèêëïîôùûüÿœæ ]", " ", t)
    t = re.sub(r"\s+", " ", t).strip().lower()
    return t

all_rows = []

for lang in languages:
    print(f"\n🌍 Loading {lang} samples...")
    ds = load_dataset("google/fleurs", lang, split="train[:100]")
    gruut_lang = lang_map.get(lang, "en-us")

    for ex in tqdm(ds):
        text = ex.get("transcription", "")
        text = clean_text(text)
        if not text:
            continue

        try:
            phones = []
            for sent in sentences(text, lang=gruut_lang):
                for word in sent:
                    phones.extend(word.phonemes or [])
            phonemes = " ".join(phones)
        except Exception as e:
            phonemes = ""

        all_rows.append({"language": lang, "text": text, "phonemes": phonemes})

# Save to CSV
df = pd.DataFrame(all_rows)
output_path = "data/fleurs_phonemes.csv"
df.to_csv(output_path, index=False)

print(f"\n✅ Saved phoneme data to {output_path}")
print("\n📋 Sample preview:")
print(df.sample(min(5, len(df))))
