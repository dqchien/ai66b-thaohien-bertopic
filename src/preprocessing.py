"""Text cleaning and corpus preparation.

Every filtering step is logged in CLEANING_LOG so the data-preparation
funnel can be reported and visualised (see visualization.plot_cleaning_funnel).
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from config import (
    CLEANING_LOG,
    FOREIGN_FUNCTION_WORDS,
    MIN_WORDS,
    PROCESSED_DATASET,
    STAKEHOLDER_COLUMN,
    TEXT_COLUMN,
    TIMESTAMP_COLUMN,
    TITLE_COLUMN,
)

# Fix 1a: the raw file contains one row labelled "educator" next to 6,513 "educators".
STAKEHOLDER_NORMALISATION = {'educator': 'educators', 'student': 'students', 'parent': 'parents'}


def clean_text(text: Optional[str]) -> str:
    if pd.isna(text):
        return ''
    text = str(text)
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    text = re.sub(r'<.*?>', ' ', text)
    text = re.sub(r'\[.*?\]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def language_scores(text: str) -> Tuple[float, float]:
    """Share of tokens that are English stop words vs. Tagalog/Portuguese/Spanish function words.

    A transparent rule instead of a black-box language detector: function words
    ("the", "and" / "na", "sa" / "de", "que") make up a large share of any sentence
    in their language, so whichever list matches more tokens indicates the language.
    """
    tokens = re.findall(r'[^\W\d_]+', text.lower())
    n = len(tokens) or 1
    english = sum(t in ENGLISH_STOP_WORDS for t in tokens) / n
    foreign = sum(t in FOREIGN_FUNCTION_WORDS for t in tokens) / n
    return english, foreign


def prepare_text_column(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    cleaned['title_clean'] = cleaned[TITLE_COLUMN].apply(clean_text) if TITLE_COLUMN in cleaned else ''
    cleaned['text_clean'] = cleaned[TEXT_COLUMN].apply(clean_text) if TEXT_COLUMN in cleaned else ''

    cleaned['combined_text'] = (cleaned['title_clean'].fillna('') + ' ' + cleaned['text_clean'].fillna(''))
    cleaned['combined_text'] = cleaned['combined_text'].str.replace(r'\s+', ' ', regex=True).str.strip()

    if STAKEHOLDER_COLUMN in cleaned.columns:
        group = cleaned[STAKEHOLDER_COLUMN].astype(str).str.strip().str.lower()
        cleaned[STAKEHOLDER_COLUMN] = group.replace(STAKEHOLDER_NORMALISATION)

    cleaned['text_length'] = cleaned['combined_text'].str.len()
    cleaned['word_count'] = cleaned['combined_text'].str.split().str.len().fillna(0).astype(int)
    scores = cleaned['combined_text'].apply(language_scores)
    cleaned['english_ratio'] = [s[0] for s in scores]
    cleaned['foreign_ratio'] = [s[1] for s in scores]
    cleaned['is_english'] = cleaned['english_ratio'] >= cleaned['foreign_ratio']
    cleaned[TEXT_COLUMN] = cleaned['combined_text']
    return cleaned


def preprocess_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Clean, then filter step by step while recording how many rows each step removes."""
    log: List[dict] = [{'step': 'Raw filtered file (Data 2)', 'rows': len(df)}]
    cleaned = prepare_text_column(df)

    cleaned = cleaned[cleaned['combined_text'].str.len() > 0]
    log.append({'step': 'Remove empty after cleaning', 'rows': len(cleaned)})

    # Fix 1b: drop exact repeated texts (previously only id+type+text duplicates were dropped).
    cleaned = cleaned.drop_duplicates(subset=['combined_text'], keep='first')
    log.append({'step': 'Remove repeated texts', 'rows': len(cleaned)})

    # Fix 1c: very short replies ("Thx", "Following") carry no topic and confuse the embedding.
    cleaned = cleaned[cleaned['word_count'] >= MIN_WORDS]
    log.append({'step': f'Remove texts < {MIN_WORDS} words', 'rows': len(cleaned)})

    # Fix 1d: the embedding and sentiment models are English models; non-English
    # documents formed their own "language topics" (Topics 1 and 3 in the first run).
    cleaned = cleaned[cleaned['is_english']].copy()
    log.append({'step': 'Keep English texts', 'rows': len(cleaned)})

    if TIMESTAMP_COLUMN in cleaned.columns:
        cleaned[TIMESTAMP_COLUMN] = pd.to_datetime(cleaned[TIMESTAMP_COLUMN], errors='coerce', utc=True)

    PROCESSED_DATASET.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(PROCESSED_DATASET, index=False)
    pd.DataFrame(log).to_csv(CLEANING_LOG, index=False)
    return cleaned
