# scripts/analyze_phonemes.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

# --- Step 1: Load and clean ---
df = pd.read_csv("data/fleurs_phonemes.csv")
print(f"Loaded {len(df)} rows with columns: {list(df.columns)}")

# Drop empty phoneme rows
df = df.dropna(subset=["phonemes"])
df = df[df["phonemes"].str.strip() != ""]
print("After cleaning:", len(df), "rows")

# --- Step 2: Count frequency of each phoneme per language ---
all_counts = []
for lang, group in df.groupby("language"):
    phoneme_list = " ".join(group["phonemes"].astype(str)).split()
    counts = Counter(phoneme_list)
    print(f"{lang}: {len(counts)} unique phonemes")
    for ph, c in counts.items():
        all_counts.append({"language": lang, "phoneme": ph, "count": c})

freq_df = pd.DataFrame(all_counts)
print("Built frequency table:", freq_df.shape)

# --- Step 3: Normalize ---
if not freq_df.empty:
    freq_df["norm"] = freq_df.groupby("language")["count"].transform(lambda x: x / x.sum())
else:
    print("❌ freq_df is empty — check phoneme parsing.")
    exit()

# --- Step 4: Plot Top 10 ---
for lang in freq_df["language"].unique():
    top10 = freq_df[freq_df["language"] == lang].nlargest(10, "norm")
    plt.figure(figsize=(8,4))
    sns.barplot(x="phoneme", y="norm", data=top10, palette="viridis")
    plt.title(f"Top 10 Phonemes — {lang}")
    plt.xlabel("Phoneme")
    plt.ylabel("Normalized Frequency")
    plt.tight_layout()
    plt.savefig(f"results/top10_{lang}.png")
    plt.close()
    print(f"✅ Saved plot for {lang}")

# --- Step 5: Cross-language heatmap ---
pivot = freq_df.pivot_table(index="phoneme", columns="language", values="norm", fill_value=0)
plt.figure(figsize=(10,8))
sns.heatmap(pivot, cmap="mako", cbar_kws={"label": "Normalized Frequency"})
plt.title("Phoneme Distribution Across Languages")
plt.tight_layout()
plt.savefig("results/phoneme_heatmap.png")
print("✅ Saved heatmap to results/phoneme_heatmap.png")
# --- Extra summary: print top phonemes and shared/unique sets ---

print("\n🔤 Top 10 phonemes per language:")
for lang in sorted(freq_df["language"].unique()):
    top10 = (
        freq_df[freq_df["language"] == lang]
        .sort_values("count", ascending=False)
        .head(10)
    )
    top_list = [p for p in top10["phoneme"].tolist()]
    print(f"{lang:>6}: {', '.join(top_list)}")

# Build language-to-phoneme sets
lang_sets = {
    lang: set(freq_df[freq_df["language"] == lang]["phoneme"])
    for lang in freq_df["language"].unique()
}

# Compute shared and unique phonemes
shared = set.intersection(*lang_sets.values())
unique = {
    lang: sorted(list(lang_sets[lang] - shared))
    for lang in lang_sets
}

print("\n🌍 Phonemes shared across all languages:")
print(", ".join(sorted(shared)) if shared else "None")

print("\n🎯 Unique phonemes per language:")
for lang, phones in unique.items():
    print(f"{lang:>6}: {', '.join(phones[:15])}{'...' if len(phones) > 15 else ''}")
