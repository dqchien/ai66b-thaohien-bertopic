from __future__ import annotations

from pathlib import Path

from src.analysis import (
    most_active_subreddits,
    most_frequent_words,
    summarize_group_distribution,
    summarize_posts_and_comments,
    text_length_summary,
)
from src.data_loader import load_raw_datasets, save_inspection_report
from src.preprocessing import preprocess_dataset
from src.sentiment import run_sentiment_analysis
from src.topic_modeling import train_bertopic_model
from src.visualization import (
    plot_activity_over_time,
    plot_sentiment_by_group,
    plot_sentiment_by_topic,
    plot_stakeholder_distribution,
    plot_text_length_distribution,
    plot_topic_by_stakeholder,
    plot_topic_frequency,
)


def main():
    datasets = load_raw_datasets()
    save_inspection_report()

    filtered = datasets.get('filtered')
    if filtered is None:
        raise FileNotFoundError('The filtered dataset file Data 2.csv is required for the stakeholder analysis.')

    processed = preprocess_dataset(filtered)

    group_summary = summarize_group_distribution(processed)
    post_type_summary = summarize_posts_and_comments(processed)
    subreddit_summary = most_active_subreddits(processed, top_n=10)
    text_length_stats = text_length_summary(processed)
    top_words = most_frequent_words(processed, top_n=20)

    print('Stakeholder group summary:')
    print(group_summary)
    print('\nPost/comment summary:')
    print(post_type_summary)
    print('\nMost active subreddits:')
    print(subreddit_summary.head(10))
    print('\nText length summary:')
    print(text_length_stats)
    print('\nTop frequent words:')
    print(top_words.head(15))

    plot_stakeholder_distribution(processed)
    plot_activity_over_time(processed)
    plot_text_length_distribution(processed)

    model, topic_assignments = train_bertopic_model(processed)
    topic_df = model.get_topic_info()
    plot_topic_frequency(topic_df)
    plot_topic_by_stakeholder(topic_assignments)

    sentiment_df = run_sentiment_analysis(topic_assignments)
    plot_sentiment_by_topic(sentiment_df)
    plot_sentiment_by_group(sentiment_df)

    print('\nBERTopic completed. Results exported to data/outputs and reports/figures.')


if __name__ == '__main__':
    main()
