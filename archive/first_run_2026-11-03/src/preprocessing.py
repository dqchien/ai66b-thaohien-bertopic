from __future__ import annotations

import re
from typing import Optional

import pandas as pd

from config import PROCESSED_DATASET, STAKEHOLDER_COLUMN, TEXT_COLUMN, TIMESTAMP_COLUMN, TITLE_COLUMN


def clean_text(text: Optional[str]) -> str:
    if pd.isna(text):
        return ''
    text = str(text)
    text = re.sub(r'https?://\S+|www\.\S+', ' ', text)
    text = re.sub(r'<.*?>', ' ', text)
    text = re.sub(r'\[.*?\]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def prepare_text_column(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()

    if TITLE_COLUMN in cleaned.columns:
        cleaned['title_clean'] = cleaned[TITLE_COLUMN].apply(clean_text)
    else:
        cleaned['title_clean'] = ''

    if TEXT_COLUMN in cleaned.columns:
        cleaned['text_clean'] = cleaned[TEXT_COLUMN].apply(clean_text)
    else:
        cleaned['text_clean'] = ''

    cleaned['combined_text'] = cleaned['title_clean'].fillna('') + ' ' + cleaned['text_clean'].fillna('')
    cleaned['combined_text'] = cleaned['combined_text'].apply(lambda x: re.sub(r'\s+', ' ', x).strip())

    if STAKEHOLDER_COLUMN in cleaned.columns:
        cleaned[STAKEHOLDER_COLUMN] = cleaned[STAKEHOLDER_COLUMN].astype(str).str.strip().str.lower()

    cleaned['text_length'] = cleaned['combined_text'].str.len()
    cleaned[TEXT_COLUMN] = cleaned['combined_text']
    cleaned['original_text'] = cleaned['combined_text']
    return cleaned


def preprocess_dataset(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = prepare_text_column(df)

    cleaned = cleaned[cleaned['combined_text'].str.len() > 0].copy()
    cleaned = cleaned.drop_duplicates(subset=['id', 'type', 'combined_text'], keep='first')

    if TIMESTAMP_COLUMN in cleaned.columns:
        cleaned[TIMESTAMP_COLUMN] = pd.to_datetime(cleaned[TIMESTAMP_COLUMN], errors='coerce', utc=True)

    cleaned['text_length'] = cleaned['combined_text'].str.len()
    PROCESSED_DATASET.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(PROCESSED_DATASET, index=False)
    return cleaned
