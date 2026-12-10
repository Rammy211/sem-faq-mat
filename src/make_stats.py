import json

import faiss
import numpy as np
import pandas as pd

from src.categories import category_of
from src.config import (ARTIFACTS_DIR, CONFIDENCE_THRESHOLD, FAQ_PATH,
                        HIGH_CONFIDENCE, TEST_PATH, TRAIN_PATH)
from src.embedder import encode
from src.metrics import rank_metrics

test = pd.read_csv(TEST_PATH)
faq = pd.read_csv(FAQ_PATH)
n_train = len(pd.read_csv(TRAIN_PATH))
names = faq.intent.tolist()
y_test = test.category.map({n: i for i, n in enumerate(names)}).values

index = faiss.read_index(str(ARTIFACTS_DIR / "faq.index"))
labels = np.load(ARTIFACTS_DIR / "index_labels.npy")
all_emb = index.reconstruct_n(0, index.ntotal)

print("Encoding test queries (about 1 minute)...")
test_emb = encode(test.text, show_progress=True)

sim = test_emb @ all_emb.T
top = sim.max(axis=1)

per_intent = np.stack([sim[:, labels == i].max(axis=1) for i in range(len(names))], axis=1)
metrics = rank_metrics(per_intent, y_test)

lo, hi, bins = 0.4, 1.0, 24
counts, _ = np.histogram(np.clip(top, lo, hi - 1e-6), bins=bins, range=(lo, hi))

stats = {
    "n_faqs": len(faq),
    "n_train": n_train,
    "n_test": len(test),
    "n_vectors": int(index.ntotal),
    "dim": int(index.d),
    "recall1": metrics["Recall@1"],
    "recall3": metrics["Recall@3"],
    "recall5": metrics["Recall@5"],
    "mrr": metrics["MRR"],
    "mean_score": float(top.mean()),
    "hist": {"lo": lo, "hi": hi, "counts": counts.tolist()},
    "levels": {
        "high": int((top >= HIGH_CONFIDENCE).sum()),
        "medium": int(((top >= CONFIDENCE_THRESHOLD) & (top < HIGH_CONFIDENCE)).sum()),
        "low": int((top < CONFIDENCE_THRESHOLD).sum()),
    },
}

out = ARTIFACTS_DIR / "dashboard_stats.json"
out.write_text(json.dumps(stats, indent=2), encoding="utf-8")

print("\nUnmapped intents:", [n for n in names if category_of(n) == "Other"] or "none")
print({k: round(v, 4) for k, v in metrics.items()})
print("Levels:", stats["levels"])
print(f"\nSaved {out}")