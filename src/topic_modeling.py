"""BERTopic topic modelling.

BERTopic = four separate, swappable steps. Each one is built explicitly here so
its role (and its settings) is visible:

  1. Embedding  - Sentence-BERT turns each document into a 384-number vector;
                  documents with similar meaning get similar vectors.
  2. UMAP       - squeezes 384 dimensions down to 5 while keeping neighbours
                  close, because density-based clustering fails in high dimensions.
  3. HDBSCAN    - finds dense regions (= topics). Documents in sparse regions
                  are labelled -1 (outliers) instead of being forced into a topic.
  4. c-TF-IDF   - treats all documents of one topic as one big document and
                  ranks words that are frequent in this topic but rare in others.
                  This step only NAMES topics; it does not change the clusters.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from bertopic import BERTopic
from bertopic.dimensionality import BaseDimensionalityReduction
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from umap import UMAP

from config import (
    BERTOPIC_CONFIG as C,
    EMBEDDINGS_FILE,
    OUTPUT_DIR,
    SEED,
    SENSITIVITY_MIN_TOPIC_SIZES,
    TOPIC_ASSIGNMENTS,
    TOPIC_NAMES,
    TOPIC_SENSITIVITY,
    TOPIC_SUMMARY,
)


def compute_embeddings(docs: list[str]) -> np.ndarray:
    """Step 1. Cached on disk so later steps / reruns do not re-embed."""
    if EMBEDDINGS_FILE.exists():
        emb = np.load(EMBEDDINGS_FILE)
        if emb.shape[0] == len(docs):
            return emb
    model = SentenceTransformer(C['embedding_model'])
    emb = model.encode(docs, show_progress_bar=True, batch_size=64)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    np.save(EMBEDDINGS_FILE, emb)
    return emb


def make_umap(n_components: int) -> UMAP:
    return UMAP(
        n_neighbors=C['umap_n_neighbors'], n_components=n_components,
        min_dist=C['umap_min_dist'], metric='cosine', random_state=SEED,
    )


def make_hdbscan(min_topic_size: int) -> HDBSCAN:
    return HDBSCAN(
        min_cluster_size=min_topic_size, min_samples=C['min_samples'],
        metric='euclidean', cluster_selection_method='eom', prediction_data=True,
    )


def make_vectorizer() -> CountVectorizer:
    # FIX: the first run passed no stop-word list, so c-TF-IDF ranked "the, to, and" highest.
    return CountVectorizer(stop_words=C['stop_words'], ngram_range=C['n_gram_range'], min_df=C['min_df'])


def topic_diversity(model: BERTopic, top_n: int = 10) -> float:
    """Share of unique words among all topics' top-n words (1 = no overlap, low = redundant topics)."""
    words = [w for t, ws in model.get_topics().items() if t != -1 for w, _ in ws[:top_n]]
    return len(set(words)) / len(words) if words else float('nan')


def train_bertopic_model(df: pd.DataFrame):
    docs = df['combined_text'].astype(str).tolist()
    embeddings = compute_embeddings(docs)

    model = BERTopic(
        embedding_model=SentenceTransformer(C['embedding_model']),
        umap_model=make_umap(C['umap_n_components']),
        hdbscan_model=make_hdbscan(C['min_topic_size']),
        vectorizer_model=make_vectorizer(),
        top_n_words=C['top_n_words'],
        nr_topics=C['nr_topics'],
        calculate_probabilities=False,
        verbose=C['verbose'],
    )
    topics, _ = model.fit_transform(docs, embeddings=embeddings)

    topic_df = model.get_topic_info()
    topic_df['Keywords'] = topic_df['Topic'].map(lambda t: ', '.join(w for w, _ in model.get_topic(t)[:3]))
    # Label = interpreted name when one was assigned (config.TOPIC_NAMES), otherwise top keywords.
    topic_df['Label'] = topic_df.apply(
        lambda r: 'Outliers (-1)' if r['Topic'] == -1 else f"{r['Topic']}: {TOPIC_NAMES.get(r['Topic'], r['Keywords'])}",
        axis=1,
    )
    topic_df.to_csv(TOPIC_SUMMARY, index=False)

    assignments = df.copy()
    assignments['topic_id'] = np.asarray(topics, dtype=int)
    assignments['topic_label'] = assignments['topic_id'].map(dict(zip(topic_df['Topic'], topic_df['Label'])))

    # 2-D UMAP of the same embeddings, used only for plotting the topic map.
    coords = make_umap(2).fit_transform(embeddings)
    assignments['umap_x'], assignments['umap_y'] = coords[:, 0], coords[:, 1]

    assignments.to_csv(TOPIC_ASSIGNMENTS, index=False)
    return model, assignments, embeddings


def run_sensitivity_check(docs: list[str], embeddings: np.ndarray) -> pd.DataFrame:
    """Validation: are the topics stable when the main HDBSCAN setting changes?

    UMAP is run once and held fixed, so only min_topic_size varies.
    """
    reduced = make_umap(C['umap_n_components']).fit_transform(embeddings)
    rows = []
    for size in SENSITIVITY_MIN_TOPIC_SIZES:
        m = BERTopic(
            umap_model=BaseDimensionalityReduction(),  # identity: input is already reduced
            hdbscan_model=make_hdbscan(size),
            vectorizer_model=make_vectorizer(),
            top_n_words=C['top_n_words'],
        )
        topics, _ = m.fit_transform(docs, embeddings=reduced)
        topics = np.asarray(topics)
        sizes = pd.Series(topics[topics != -1]).value_counts()
        rows.append({
            'min_topic_size': size,
            'n_topics': int(sizes.size),
            'outlier_share': float((topics == -1).mean()),
            'largest_topic_share': float(sizes.max() / len(topics)) if sizes.size else float('nan'),
            'topic_diversity': topic_diversity(m),
        })
    out = pd.DataFrame(rows)
    out.to_csv(TOPIC_SENSITIVITY, index=False)
    return out
