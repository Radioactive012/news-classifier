"""Evaluate DistilBERT, and DistilBERT + TF-IDF combined, on the held-out test split.

The test split was never used for training or for choosing the best epoch,
so this is a fair estimate of accuracy on unseen articles.
"""

import json

import joblib
import numpy as np
import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from common import DATA_DIR, MODEL_DIR, load_labels, save_results
from train_bert import BATCH_SIZE, MAX_LENGTH, OUTPUT_DIR, pick_device  # noqa: F401


@torch.no_grad()
def predict_proba(texts: list[str], tokenizer, model, device) -> np.ndarray:
    model.eval()
    predictions = []
    for start in range(0, len(texts), BATCH_SIZE * 2):
        batch = tokenizer(
            texts[start : start + BATCH_SIZE * 2],
            truncation=True,
            max_length=MAX_LENGTH,
            padding=True,
            return_tensors="pt",
        ).to(device)
        predictions.append(torch.softmax(model(**batch).logits, dim=-1).cpu().numpy())
    return np.concatenate(predictions)


def main() -> None:
    if not (OUTPUT_DIR / "config.json").exists():
        raise SystemExit("No trained model in models/distilbert. Run: python training/train_bert.py")

    labels = load_labels()
    device = pick_device()
    tokenizer = AutoTokenizer.from_pretrained(OUTPUT_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(OUTPUT_DIR).to(device)
    if [model.config.id2label[i] for i in range(len(labels))] != labels:
        raise ValueError("Model labels do not match data/labels.json")

    test = pd.read_csv(DATA_DIR / "test.csv")
    bert = predict_proba(test["text"].tolist(), tokenizer, model, device)
    print(f"Test articles: {len(test)}")

    training = json.loads((OUTPUT_DIR / "training_history.json").read_text(encoding="utf-8"))
    print("\n== DistilBERT ==")
    save_results("distilbert", "DistilBERT (fine-tuned)", test["label"],
                 [labels[i] for i in bert.argmax(axis=1)], labels, test["source"].tolist(), {"training": training})

    # Combined model: a weighted average of DistilBERT's and the baseline's
    # probabilities. This is what the web app uses. The weight is chosen on the
    # VALIDATION split (never the test split): try 0%, 5%, ... 100% DistilBERT
    # and keep the one with the best validation accuracy.
    baseline = joblib.load(MODEL_DIR / "baseline.joblib")
    val = pd.read_csv(DATA_DIR / "val.csv")
    val_bert = predict_proba(val["text"].tolist(), tokenizer, model, device)
    val_tfidf = baseline.predict_proba(val["text"])
    val_truth = val["label"].map({label: i for i, label in enumerate(labels)}).to_numpy()
    scores = {}
    for step in range(21):
        weight = step / 20
        mixed = weight * val_bert + (1 - weight) * val_tfidf
        scores[weight] = float((mixed.argmax(axis=1) == val_truth).mean())
    # Best validation accuracy; on a tie, the weight closest to an even 50/50 mix.
    bert_weight = max(scores, key=lambda w: (round(scores[w], 6), -abs(w - 0.5)))
    print(f"\nBest mix on validation: {bert_weight:.0%} DistilBERT + {1 - bert_weight:.0%} TF-IDF "
          f"({scores[bert_weight]:.2%}; an even 50/50 mix scores {scores[0.5]:.2%})")

    combined = bert_weight * bert + (1 - bert_weight) * baseline.predict_proba(test["text"])
    print("\n== Combined (DistilBERT + TF-IDF) ==")
    save_results("combined", "DistilBERT + TF-IDF (combined)", test["label"],
                 [labels[i] for i in combined.argmax(axis=1)], labels, test["source"].tolist(),
                 {"bert_weight": bert_weight, "val_accuracy_by_weight": scores})

if __name__ == "__main__":
    main()
