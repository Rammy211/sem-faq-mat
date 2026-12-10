---
title: Banking Semantic FAQ Matcher
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 8501
pinned: false
short_description: Semantic FAQ matching for banking questions (Banking77, FAISS)
---

# Semantic FAQ Matcher
**Live demo:** PASTE_YOUR_LINK_HERE
A customer-support assistant that reads a banking question written in the user's own words and returns the most relevant FAQ answer, using sentence embeddings instead of keyword matching.

## Purpose
Support teams get the same question phrased in hundreds of ways ("my card hasn't shown up", "where is the plastic you posted me"). Keyword search misses these. This system matches by meaning, answers common questions automatically, and says "no confident match" for off-topic questions so they can go to a human.

## How it works
1. **FAQ base:** 77 FAQ entries (one per Banking77 intent) in `data/faq/faqs.csv`.
2. **Index:** the 10,003 training queries and the 77 FAQ questions are converted to vectors with `all-MiniLM-L6-v2` (384 dimensions) and stored in a FAISS index.
3. **Matching:** a new question is embedded, its nearest neighbours are found by cosine similarity, and each FAQ is scored by its closest example.
4. **Confidence:** a top score below 0.55 is rejected as "no confident match"; 0.80 and above counts as high confidence.
5. **Interface:** a Streamlit dashboard with live testing, session statistics, and Dark, Purple, Brown and Light themes.

## Dataset
Banking77 (PolyAI, CC BY 4.0): 10,003 training and 3,080 test queries across 77 banking intents.

## Results (3,080 test queries)
| Method | Recall@1 | Recall@3 | Recall@5 | MRR |
|---|---|---|---|---|
| TF-IDF, FAQ question only | 0.385 | 0.591 | 0.681 | 0.521 |
| TF-IDF, question + train queries | 0.844 | 0.953 | 0.973 | 0.900 |
| Embeddings, FAQ question only | 0.687 | 0.838 | 0.883 | 0.776 |
| Embeddings, question + centroid | 0.785 | 0.911 | 0.948 | 0.856 |
| **Embeddings, nearest train query** | **0.921** | **0.983** | **0.991** | **0.952** |

Off-topic questions scored 0.22 to 0.44, while the lowest 1% of real test queries scored 0.665, so the 0.55 threshold separates them cleanly.

## Limitations
- Closely related intents are confused (for example `top_up_failed` vs `top_up_reverted`, `card_arrival` vs `card_delivery_estimate`).
- A few Banking77 labels are noisy, so 100% accuracy is not reachable.
- The FAQ answers are generic examples written for a demo bank.
- English only.

## Project structure