"""Sentiment classification with a RoBERTa model trained on ~124M tweets.

For each document the model outputs three probabilities that sum to 1
(negative, neutral, positive). We keep all three instead of only the top label,
which lets us (a) report a continuous polarity score = P(pos) - P(neg) and
(b) inspect how confident the model is.

FIXES compared with the first run:
  * The model's labels are 'negative' / 'neutral' / 'positive', but the old code
    looked for 'LABEL_0/1/2'; every unknown label silently became 'neutral'.
    Labels are now read from the model's own config (id2label).
  * Errors are no longer converted into 'neutral'; they stop the run.
  * A sanity check fails if the output contains only one label.
"""
from __future__ import annotations

import pandas as pd
from tqdm import tqdm
from transformers import pipeline

from config import (
    OUTPUT_DIR,
    SEED,
    SENTIMENT_BATCH_SIZE,
    SENTIMENT_CHECK_SAMPLE,
    SENTIMENT_MODEL,
    SENTIMENT_RESULTS,
    SENTIMENT_SAMPLE_SIZE,
)

LABELS = ['negative', 'neutral', 'positive']


def get_sentiment_pipeline():
    pipe = pipeline('sentiment-analysis', model=SENTIMENT_MODEL, tokenizer=SENTIMENT_MODEL, top_k=None, device=-1)
    model_labels = {v.lower() for v in pipe.model.config.id2label.values()}
    if model_labels != set(LABELS):
        raise ValueError(f'Unexpected model labels {model_labels}; expected {LABELS}')
    return pipe


def classify_texts(texts: list[str], pipe) -> pd.DataFrame:
    # Texts in a batch are padded to the longest one, so batches are built from texts of
    # similar length (sorted), then results are put back in the original order.
    # truncation: RoBERTa reads at most 512 tokens; longer texts are cut (see limitations).
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    results = [None] * len(texts)
    for start in tqdm(range(0, len(order), SENTIMENT_BATCH_SIZE), desc='Sentiment batches'):
        idx = order[start:start + SENTIMENT_BATCH_SIZE]
        out = pipe([texts[i] for i in idx], batch_size=SENTIMENT_BATCH_SIZE, truncation=True, max_length=512)
        for i, scores in zip(idx, out):
            results[i] = scores
    rows = []
    for scores in results:
        probs = {d['label'].lower(): d['score'] for d in scores}
        rows.append({f'p_{lab}': probs[lab] for lab in LABELS})
    out = pd.DataFrame(rows)
    out['sentiment'] = out[[f'p_{lab}' for lab in LABELS]].idxmax(axis=1).str.replace('p_', '', regex=False)
    out['confidence'] = out[[f'p_{lab}' for lab in LABELS]].max(axis=1)
    out['polarity'] = out['p_positive'] - out['p_negative']
    return out


def sanity_check(pred: pd.DataFrame) -> None:
    n_labels = pred['sentiment'].nunique()
    if n_labels < 2:
        raise RuntimeError(f'Sentiment output contains only {n_labels} label(s) - check the label mapping.')


def export_manual_check_sample(df: pd.DataFrame) -> None:
    """Stratified sample (equal per predicted label) for a human to label in column 'manual_label'.

    Never overwrites a sample that already contains manual labels.
    """
    if SENTIMENT_CHECK_SAMPLE.exists():
        existing = pd.read_csv(SENTIMENT_CHECK_SAMPLE)
        if existing.get('manual_label', pd.Series(dtype=str)).notna().any():
            print('Manual check sample already labelled - kept unchanged.')
            return
    per_label = SENTIMENT_SAMPLE_SIZE // len(LABELS)
    parts = [g.sample(min(len(g), per_label), random_state=SEED) for _, g in df.groupby('sentiment')]
    sample = pd.concat(parts)[['id', 'stakeholder_group', 'combined_text', 'sentiment', 'confidence']]
    sample['manual_label'] = ''
    sample.to_csv(SENTIMENT_CHECK_SAMPLE, index=False)


def load_cached_predictions(df: pd.DataFrame) -> pd.DataFrame | None:
    """Reuse saved predictions (slow step, ~40 min on CPU) if they cover exactly the same texts."""
    if not SENTIMENT_RESULTS.exists():
        return None
    cached = pd.read_csv(SENTIMENT_RESULTS)
    texts = df['combined_text'].astype(str).reset_index(drop=True)
    if len(cached) != len(texts) or not cached['combined_text'].astype(str).equals(texts):
        return None
    cols = [f'p_{lab}' for lab in LABELS] + ['sentiment', 'confidence', 'polarity']
    return cached[cols]


def run_sentiment_analysis(df: pd.DataFrame) -> pd.DataFrame:
    pred = load_cached_predictions(df)
    if pred is None:
        pred = classify_texts(df['combined_text'].astype(str).tolist(), get_sentiment_pipeline())
    else:
        print('Sentiment: reusing cached predictions from', SENTIMENT_RESULTS.name)
    sanity_check(pred)

    output = df.reset_index(drop=True).copy()
    output = pd.concat([output, pred], axis=1)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output.to_csv(SENTIMENT_RESULTS, index=False)
    export_manual_check_sample(output)
    return output
