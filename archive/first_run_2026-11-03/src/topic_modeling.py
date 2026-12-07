from __future__ import annotations

import pandas as pd
from bertopic import BERTopic

from config import BERTOPIC_CONFIG, OUTPUT_DIR, TOPIC_ASSIGNMENTS, TOPIC_SUMMARY


def train_bertopic_model(df: pd.DataFrame):
    if 'combined_text' not in df.columns:
        raise ValueError('The processed dataset must contain a combined_text column.')

    docs = df['combined_text'].astype(str).tolist()
    model = BERTopic(
        embedding_model=BERTOPIC_CONFIG['embedding_model'],
        language=BERTOPIC_CONFIG['language'],
        min_topic_size=BERTOPIC_CONFIG['min_topic_size'],
        nr_topics=BERTOPIC_CONFIG['nr_topics'],
        verbose=BERTOPIC_CONFIG['verbose'],
    )

    topics, _ = model.fit_transform(docs)
    topic_df = model.get_topic_info()
    topic_df.to_csv(TOPIC_SUMMARY, index=False)

    assignments = df.copy()
    assignments['topic_id'] = topics
    assignments['topic_id'] = assignments['topic_id'].astype(int)
    assignments['topic_name'] = assignments['topic_id'].map(
        {row['Topic']: row['Name'] for _, row in topic_df.iterrows() if 'Topic' in row}
    )

    if 'topic_name' not in assignments.columns:
        assignments['topic_name'] = 'No topic'

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    assignments.to_csv(TOPIC_ASSIGNMENTS, index=False)
    return model, assignments
