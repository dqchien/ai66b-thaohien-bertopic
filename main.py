"""Full pipeline: inspection -> preparation -> EDA -> BERTopic -> sentiment -> tests -> figures.

Run:  python main.py            (first run ~15-25 min on CPU, mostly sentiment)
"""
from __future__ import annotations

import pandas as pd

from config import BERTOPIC_CONFIG, CLEANING_LOG
from src import visualization as viz
from src.analysis import (
    most_active_subreddits,
    run_statistical_tests,
    summarize_group_distribution,
    summarize_posts_and_comments,
    text_length_summary,
)
from src.data_loader import load_raw_datasets, save_inspection_report
from src.preprocessing import preprocess_dataset
from src.sentiment import run_sentiment_analysis
from src.topic_modeling import run_sensitivity_check, train_bertopic_model


def main():
    # ---- A. Data profiling & preparation ----------------------------------
    datasets = load_raw_datasets()
    save_inspection_report()
    raw = datasets.get('filtered')
    if raw is None:
        raise FileNotFoundError('The filtered dataset file Data 2.csv is required.')

    processed = preprocess_dataset(raw)
    print(pd.read_csv(CLEANING_LOG).to_string(index=False))
    print(summarize_group_distribution(processed), summarize_posts_and_comments(processed),
          most_active_subreddits(processed), text_length_summary(processed), sep='\n\n')

    viz.plot_cleaning_funnel(pd.read_csv(CLEANING_LOG))
    viz.plot_missing_values(raw)
    viz.plot_top_subreddits(processed)

    # ---- B. EDA -------------------------------------------------------------
    viz.plot_stakeholder_distribution(processed)
    viz.plot_activity_over_time(processed)
    viz.plot_text_length_by_group(processed)

    # ---- BERTopic ------------------------------------------------------------
    model, topics_df, embeddings = train_bertopic_model(processed)
    topic_info = pd.read_csv('data/outputs/topic_summary.csv')
    n_topics = int((topic_info.Topic != -1).sum())
    outlier_share = float((topics_df.topic_id == -1).mean())
    print(f'\nBERTopic: {n_topics} topics, outlier share {outlier_share:.1%}')
    print(topic_info[['Topic', 'Count', 'Label']].head(20).to_string(index=False))

    largest = topics_df.loc[topics_df.topic_id != -1, 'topic_id'].value_counts().index.tolist()
    ex = largest[0]
    viz.plot_bertopic_diagram(len(topics_df), n_topics, outlier_share,
                              (f'Topic {ex}', [w for w, _ in model.get_topic(ex)]))
    viz.plot_ctfidf_example(model, largest[:9])

    # ---- Sentiment ------------------------------------------------------------
    result = run_sentiment_analysis(topics_df)
    print('\nSentiment:', result['sentiment'].value_counts().to_dict())

    # ---- Statistical tests ----------------------------------------------------
    tests = run_statistical_tests(result)
    for name, r in tests.items():
        if 'chi2' in r:
            print(f"{name}: chi2={r['chi2']:.1f}, p={r['p']:.3g}, V={r['cramers_v']:.3f}")
        else:
            print(f'{name}: ' + ', '.join(f'{k}={v:.3g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()))

    # ---- D. Results -------------------------------------------------------------
    labels = dict(zip(topic_info.Topic, topic_info.Label))
    viz.plot_topic_frequency(topic_info)
    viz.plot_topic_by_stakeholder(result)
    viz.plot_topic_residuals(tests['RQ2 topic x group (educators vs students)']['residuals'], labels)
    viz.plot_sentiment_by_group(result)
    viz.plot_sentiment_by_topic(result)

    # ---- E. Validation -----------------------------------------------------------
    viz.plot_umap_topic_map(result)
    sens = run_sensitivity_check(processed['combined_text'].tolist(), embeddings)
    print('\nSensitivity check:\n', sens.to_string(index=False))
    viz.plot_sensitivity(sens, BERTOPIC_CONFIG['min_topic_size'])
    viz.plot_sentiment_confidence(result)

    print('\nDone. Outputs in data/outputs, figures in reports/figures.')


if __name__ == '__main__':
    main()
