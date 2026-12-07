from __future__ import annotations

from typing import Dict, List

import pandas as pd
from transformers import pipeline

from config import OUTPUT_DIR, SENTIMENT_MODEL, SENTIMENT_RESULTS


_label_map = {
    'LABEL_0': 'negative',
    'LABEL_1': 'neutral',
    'LABEL_2': 'positive',
}


def get_sentiment_pipeline():
    return pipeline(
        'sentiment-analysis',
        model=SENTIMENT_MODEL,
        tokenizer=SENTIMENT_MODEL,
        top_k=None,
        truncation=True,
        device=-1,
    )


def classify_texts(texts: List[str], sentiment_pipe) -> List[str]:
    predictions: List[str] = []
    for text in texts:
        if not isinstance(text, str) or not text.strip():
            predictions.append('neutral')
            continue
        try:
            result = sentiment_pipe(text, truncation=True)[0]
            if isinstance(result, list):
                result = result[0]
            label = result.get('label', 'neutral')
            predictions.append(_label_map.get(label, 'neutral'))
        except Exception:
            predictions.append('neutral')
    return predictions


def run_sentiment_analysis(df: pd.DataFrame) -> pd.DataFrame:
    if 'combined_text' not in df.columns:
        raise ValueError('The processed dataset must contain a combined_text column.')

    pipe = get_sentiment_pipeline()
    sentiments = classify_texts(df['combined_text'].astype(str).tolist(), pipe)
    output = df.copy()
    output['sentiment'] = sentiments

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output.to_csv(SENTIMENT_RESULTS, index=False)
    return output
