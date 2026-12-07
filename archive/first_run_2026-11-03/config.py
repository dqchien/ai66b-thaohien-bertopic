from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_DIR = DATA_DIR / "outputs"
FIGURE_DIR = PROJECT_ROOT / "reports" / "figures"

RAW_DATA = {
    "unfiltered": RAW_DIR / "Data 1.csv",
    "filtered": RAW_DIR / "Data 2.csv",
    "subreddits": RAW_DIR / "Subreddits.csv",
}

PROCESSED_DATASET = PROCESSED_DIR / "filtered_dataset_processed.csv"
DATA_INSPECTION_REPORT = OUTPUT_DIR / "data_inspection_report.txt"
TOPIC_ASSIGNMENTS = OUTPUT_DIR / "topic_assignments.csv"
TOPIC_SUMMARY = OUTPUT_DIR / "topic_summary.csv"
SENTIMENT_RESULTS = OUTPUT_DIR / "sentiment_predictions.csv"

TEXT_COLUMN = "text"
TIMESTAMP_COLUMN = "created_utc"
STAKEHOLDER_COLUMN = "stakeholder_group"
SUBREDDIT_COLUMN = "specific_subreddit"
TITLE_COLUMN = "title"
ID_COLUMN = "id"
TYPE_COLUMN = "type"

SEED = 42

BERTOPIC_CONFIG = {
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "language": "english",
    "min_topic_size": 25,
    "nr_topics": "auto",
    "n_gram_range": (1, 2),
    "top_n_words": 10,
    "verbose": True,
}

SENTIMENT_MODEL = "cardiffnlp/twitter-roberta-base-sentiment-latest"
