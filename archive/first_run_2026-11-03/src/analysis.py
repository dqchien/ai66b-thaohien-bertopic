from __future__ import annotations

import pandas as pd


def summarize_group_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if 'stakeholder_group' not in df.columns:
        return pd.DataFrame({'message': ['stakeholder_group column is missing']})
    return df['stakeholder_group'].value_counts(dropna=False).rename_axis('stakeholder_group').reset_index(name='count')


def summarize_posts_and_comments(df: pd.DataFrame) -> pd.DataFrame:
    if 'type' not in df.columns:
        return pd.DataFrame({'message': ['type column is missing']})
    return df['type'].value_counts(dropna=False).rename_axis('type').reset_index(name='count')


def mention_time_activity(df: pd.DataFrame) -> pd.DataFrame:
    if 'created_utc' not in df.columns:
        return pd.DataFrame({'message': ['created_utc column is missing']})
    series = pd.to_datetime(df['created_utc'], errors='coerce')
    month_series = series.dt.to_period('M').dropna()
    return month_series.value_counts().sort_index().rename_axis('month').reset_index(name='count')


def most_active_subreddits(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    if 'specific_subreddit' not in df.columns:
        return pd.DataFrame({'message': ['specific_subreddit column is missing']})
    return df['specific_subreddit'].value_counts().head(top_n).rename_axis('subreddit').reset_index(name='count')


def text_length_summary(df: pd.DataFrame) -> pd.Series:
    if 'text_length' not in df.columns:
        raise ValueError('The processed dataset must contain a text_length column.')
    return df['text_length'].describe()


def most_frequent_words(df: pd.DataFrame, top_n: int = 20):
    if 'combined_text' not in df.columns:
        raise ValueError('The processed dataset must contain a combined_text column.')
    text = ' '.join(df['combined_text'].astype(str).tolist()).lower()
    tokens = [word for word in text.split() if len(word) > 3]
    counts = pd.Series(tokens).value_counts().head(top_n)
    return counts.rename_axis('word').reset_index(name='count')
