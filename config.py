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
CLEANING_LOG = OUTPUT_DIR / "cleaning_log.csv"
EMBEDDINGS_FILE = OUTPUT_DIR / "embeddings.npy"
TOPIC_ASSIGNMENTS = OUTPUT_DIR / "topic_assignments.csv"
TOPIC_SUMMARY = OUTPUT_DIR / "topic_summary.csv"
TOPIC_SENSITIVITY = OUTPUT_DIR / "topic_sensitivity.csv"
SENTIMENT_RESULTS = OUTPUT_DIR / "sentiment_predictions.csv"
SENTIMENT_CHECK_SAMPLE = OUTPUT_DIR / "sentiment_manual_check_sample.csv"
STATS_REPORT = OUTPUT_DIR / "statistical_tests.txt"

TEXT_COLUMN = "text"
TIMESTAMP_COLUMN = "created_utc"
STAKEHOLDER_COLUMN = "stakeholder_group"
SUBREDDIT_COLUMN = "specific_subreddit"
TITLE_COLUMN = "title"
ID_COLUMN = "id"
TYPE_COLUMN = "type"

# Fixed seed, now actually passed to UMAP so runs are reproducible.
SEED = 42

# ---- Data preparation -------------------------------------------------------
MIN_WORDS = 5  # shorter replies ("Thx", "Following") carry no topic
# Function words of the two non-English language clusters found in the first run
# (Topic 1: Filipino/Taglish, Topic 3: Portuguese/Spanish).
FOREIGN_FUNCTION_WORDS = set(
    "na sa ng ko mo yung ang lang ako ka kung pa din rin naman nga po ba mga sya siya ito yan "
    "nung kasi talaga hindi wala ung lng tapos "
    "de que para el la los las os um uma não nao eu se por com como mais é em do da es en y con "
    "pra vc também tem são muito isso ele ela".split()
)

# ---- BERTopic ---------------------------------------------------------------
BERTOPIC_CONFIG = {
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    # Vectorizer (used only by c-TF-IDF to name topics, not for clustering)
    "stop_words": "english",
    "n_gram_range": (1, 2),
    # c-TF-IDF joins all documents of a topic into ONE document before counting, so
    # min_df counts TOPICS, not documents. min_df > 1 would delete words that are
    # specific to a single topic - exactly the words we want. Keep 1.
    "min_df": 1,
    "top_n_words": 10,
    # UMAP: 384-d embeddings -> 5-d space for clustering
    "umap_n_neighbors": 15,
    "umap_n_components": 5,
    "umap_min_dist": 0.0,
    # HDBSCAN
    "min_topic_size": 25,
    "min_samples": 10,
    # None = keep HDBSCAN's clusters ("auto" merging collapsed them in the first run)
    "nr_topics": None,
    "verbose": True,
}
# Sensitivity check: refit with these min_topic_size values on the same embeddings.
SENSITIVITY_MIN_TOPIC_SIZES = [15, 25, 50, 100]

# ---- Topic interpretation -----------------------------------------------------
# Human-readable names, written after reading each topic's keywords AND its
# representative documents (topic_summary.csv). Topic IDs are stable because the
# UMAP seed is fixed; if settings change, re-check these names.
TOPIC_NAMES = {
    0: "Using ChatGPT (general)", 1: "AI vs. human work (general)", 2: "What LLMs can and cannot do",
    3: "AI's role in schooling", 4: "Subreddit meta / weekly threads", 5: "ChatGPT rules for students",
    6: "Suspected AI plagiarism", 7: "Teaching essay writing", 8: "Grading policy and exams",
    9: "AI and students' own writing", 10: "Free AI subscriptions for students", 11: "Studying with GPT",
    12: "Value of a degree", 13: "AI cheating and learning", 14: "Lesson planning with AI",
    15: "Academic job satisfaction", 16: "Audio, video and lecture tools", 17: "AI tools for study and teaching",
    18: "AI-generated citations", 19: "Board exam preparation (PANCE)", 20: "Writing services and PDFs (mixed)",
    21: "Online vs. in-person classes", 22: "Cheating accusations", 23: "Em dashes as an AI marker",
    24: "AI detectors (Turnitin)", 26: "Taglish (English-Tagalog) posts", 27: "Personal rules for AI use",
    30: "ChatGPT with Google Docs", 31: "AI in medicine", 33: "Research reading tools",
    41: "Prompt engineering", 44: "University admissions", 45: "Exam proctoring software",
}
# H3: topic groups compared directly. Defined from topic content (names above);
# topics with mixed content (e.g. 20) are excluded from both groups.
H3_TOPIC_GROUPS = {
    "integrity": [6, 13, 22, 23, 24, 45],   # plagiarism, cheating, detection, proctoring
    "tool_use": [10, 11, 14, 17, 30, 41],   # using AI tools for concrete tasks
}

# ---- Sentiment --------------------------------------------------------------
SENTIMENT_MODEL = "cardiffnlp/twitter-roberta-base-sentiment-latest"
SENTIMENT_BATCH_SIZE = 32
SENTIMENT_SAMPLE_SIZE = 60  # documents exported for manual checking
