from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from config import FIGURE_DIR


def save_figure(name: str, fig) -> Path:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / name
    fig.tight_layout()
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    return path


def plot_stakeholder_distribution(df: pd.DataFrame):
    counts = df['stakeholder_group'].value_counts().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=counts.index, y=counts.values, palette='Set2', ax=ax)
    ax.set_title('Stakeholder group distribution')
    ax.set_xlabel('Stakeholder group')
    ax.set_ylabel('Number of records')
    return save_figure('stakeholder_distribution.png', fig)


def plot_activity_over_time(df: pd.DataFrame):
    activity = pd.to_datetime(df['created_utc'], errors='coerce').dt.to_period('M').value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(10, 5))
    activity.plot(kind='line', marker='o', ax=ax, color='steelblue')
    ax.set_title('Discussion activity over time')
    ax.set_xlabel('Month')
    ax.set_ylabel('Number of comments/posts')
    return save_figure('discussion_activity_over_time.png', fig)


def plot_text_length_distribution(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df['text_length'], bins=40, kde=True, color='darkorange', ax=ax)
    ax.set_title('Distribution of text length')
    ax.set_xlabel('Text length (characters)')
    ax.set_ylabel('Frequency')
    return save_figure('text_length_distribution.png', fig)


def plot_topic_frequency(topic_df: pd.DataFrame):
    topic_df = topic_df[topic_df['Topic'] != -1].copy()
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=topic_df, x='Topic', y='Count', palette='viridis', ax=ax)
    ax.set_title('Topic frequency')
    ax.set_xlabel('Topic ID')
    ax.set_ylabel('Document count')
    return save_figure('topic_frequency.png', fig)


def plot_topic_by_stakeholder(df: pd.DataFrame):
    if 'topic_id' not in df.columns or 'stakeholder_group' not in df.columns:
        raise ValueError('The result table must include topic_id and stakeholder_group.')
    heatmap = df.groupby(['topic_id', 'stakeholder_group']).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(heatmap, cmap='YlGnBu', annot=False, fmt='d', ax=ax)
    ax.set_title('Topic distribution by stakeholder group')
    ax.set_xlabel('Stakeholder group')
    ax.set_ylabel('Topic ID')
    return save_figure('topic_distribution_by_stakeholder.png', fig)


def plot_sentiment_by_topic(df: pd.DataFrame):
    if 'sentiment' not in df.columns or 'topic_id' not in df.columns:
        raise ValueError('The sentiment result must include sentiment and topic_id.')
    heatmap = df.groupby(['topic_id', 'sentiment']).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(heatmap, cmap='RdYlGn', annot=True, fmt='d', ax=ax)
    ax.set_title('Sentiment distribution by topic')
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Topic ID')
    return save_figure('sentiment_by_topic.png', fig)


def plot_sentiment_by_group(df: pd.DataFrame):
    if 'sentiment' not in df.columns or 'stakeholder_group' not in df.columns:
        raise ValueError('The sentiment result must include stakeholder_group and sentiment.')
    heatmap = df.groupby(['stakeholder_group', 'sentiment']).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(heatmap, cmap='coolwarm', annot=True, fmt='d', ax=ax)
    ax.set_title('Sentiment distribution by stakeholder group')
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Stakeholder group')
    return save_figure('sentiment_by_stakeholder.png', fig)
