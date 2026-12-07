# How Educators and Students Discuss Generative AI on Reddit

Final project for the Data Visualisation course (National Economics University).
The project analyses 8,881 Reddit posts and comments about generative AI in education.
BERTopic finds the discussion topics, and a RoBERTa model estimates sentiment. Effect sizes
compare educators and students. The IEEE-style report is in [`paper/`](paper/).

**Research questions**

- RQ1: What major topics appear in Reddit discussions about GenAI in education?
- RQ2: How do topic distributions differ between stakeholder groups?
- RQ3: How does sentiment vary across stakeholder groups and topics?

**Main results:** 46 topics, with 43.1% of documents as outliers. Topic distributions differ
between educators and students (Cramér's V = 0.394). Sentiment barely differs between the two
groups (V = 0.045). Integrity topics are far more negative than tool-use topics
(rank-biserial r = 0.60). Against 60 manually labelled documents, the sentiment model reaches
an accuracy of 0.70 (κ = 0.55) but over-predicts negative sentiment.

## Folder structure

```text
.
├── main.py                  # runs the whole pipeline
├── config.py                # paths, seed, model settings, topic names
├── requirements.txt
├── src/
│   ├── data_loader.py       # read and inspect the raw files
│   ├── preprocessing.py     # clean and filter (step-by-step log)
│   ├── topic_modeling.py    # BERTopic + sensitivity check
│   ├── sentiment.py         # RoBERTa sentiment (+ manual-check sample)
│   ├── validate_sentiment.py# compare the model with manual labels
│   ├── analysis.py          # descriptive statistics and tests
│   └── visualization.py     # all figures (parts A-E)
├── data/
│   ├── raw/                 # original dataset (do not edit)
│   ├── processed/           # cleaned corpus (generated, not in git)
│   └── outputs/             # topics, sentiment, tests, manual labels
├── reports/figures/         # fig_A* ... fig_E*
├── paper/                   # report (.docx/.pdf) and the script that builds it
└── archive/first_run_2026-11-03/   # first (failed) run, kept for comparison
```

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python main.py                  # full pipeline: data -> topics -> sentiment -> tests -> figures
python -m src.validate_sentiment   # model vs. manual sentiment labels
python paper/build_paper.py .   # rebuild paper/REPORT_FINAL_IEEE.docx from the figures
```

Both Hugging Face models are downloaded on the first run.
`data/outputs/sentiment_predictions.csv` is included in the repository as a cache.
While the texts are unchanged, `main.py` reuses it instead of running the sentiment model
again (about 40 minutes on CPU), so a full run takes about 5 minutes.
Delete the file to recompute sentiment.
`embeddings.npy`, `topic_assignments.csv` and `data/processed/` are regenerated and are not
stored in git.

## Dataset

P. M. Kumarage, S. Gunasekara and M. Saarela, *Reddit discussions on generative AI in education
dataset*, Mendeley Data, v1, doi:[10.17632/z6794ft3fs.1](https://doi.org/10.17632/z6794ft3fs.1).
The dataset's own documentation is in `data/raw/DATASET_README.txt`. Please cite the DOI when you
reuse the data.

- `Data 1.csv`: the unfiltered dataset (49,003 rows). It is inspected but not analysed.
- `Data 2.csv`: the filtered dataset (9,330 rows), labelled by `stakeholder_group`. This is the
  dataset analysed here.
- `Subreddits.csv`: the subreddits grouped by stakeholder category.

The CSV files use `;` as the separator. Usernames were removed by the dataset authors, and
only aggregate results are reported.

## Pipeline

| Step | Code | Output |
|---|---|---|
| 1. Inspect raw files | `src/data_loader.py` | `data_inspection_report.txt` |
| 2. Clean and filter (logged step by step) | `src/preprocessing.py` | `data/processed/…`, `cleaning_log.csv` |
| 3. BERTopic (embedding → UMAP → HDBSCAN → c-TF-IDF) | `src/topic_modeling.py` | `topic_summary.csv`, `topic_assignments.csv` |
| 4. Sentiment (RoBERTa, 3 probabilities per document) | `src/sentiment.py` | `sentiment_predictions.csv`, `sentiment_manual_check_sample.csv` |
| 5. Tests (chi-square, Cramér's V, residuals, Kruskal–Wallis, Mann–Whitney, robustness) | `src/analysis.py` | `statistical_tests.txt` |
| 6. Sensitivity check (min_topic_size = 15/25/50/100) | `src/topic_modeling.py` | `topic_sensitivity.csv` |
| 7. Figures | `src/visualization.py` | `reports/figures/fig_*.png` |

All settings are in `config.py`: the seed, stop words, UMAP/HDBSCAN/vectorizer parameters,
minimum words, the interpreted topic names and the H3 topic groups.

### Preparation rules

1. Merge the stakeholder label `educator` (1 row) into `educators`.
2. Build one document per row. A post is its title plus body; a comment is its body only.
3. Remove texts that are empty after URLs, HTML tags and `[...]` are removed.
4. Remove exact repeated texts.
5. Remove texts with fewer than 5 words.
6. Keep English texts only. A text counts as English when English stop words make up a larger
   share of its tokens than Tagalog/Portuguese/Spanish function words do.

### Sentiment validation

`sentiment_manual_check_sample.csv` holds 60 documents, 20 per predicted label. Each has a
manual label based on the overall tone of the text. `python -m src.validate_sentiment` reports
accuracy, macro-F1, Cohen's kappa, the confusion matrix and precision per predicted label.
The pipeline never overwrites a sample that already contains manual labels.

## Figure map

| Part | Figure | In paper | Question it answers |
|---|---|---|---|
| A. Data profiling & preparation | `fig_A1_cleaning_funnel` | Fig. 1 | How many documents does each cleaning step remove? |
| | `fig_A2_missing_values` | - | Which fields are missing, and why? |
| | `fig_A3_top_subreddits` | Fig. 3 | Are the documents concentrated in a few communities? |
| B. EDA | `fig_B1_stakeholder_distribution` | - | How large is each stakeholder group? |
| | `fig_B2_activity_over_time` | Fig. 4 | When were the documents written? |
| | `fig_B3_text_length_by_group` | - | Do the groups write texts of different lengths? |
| C. Technique | `fig_C1_bertopic_pipeline` | Fig. 2 | How does BERTopic work, shown with the numbers from this run? |
| | `fig_C2_ctfidf_keywords` | - | What does c-TF-IDF output? |
| D. Results | `fig_D1_topic_frequency` | Fig. 5 | RQ1: which topics exist, and how large are they? |
| | `fig_D2_topic_share_by_group` | - | RQ2: what share of each group's documents falls in each topic? |
| | `fig_D3_topic_residuals` | Fig. 6 | RQ2: which topics drive the difference between groups? |
| | `fig_D4_sentiment_by_group` | Fig. 7 | RQ3: what is the sentiment mix of each group? |
| | `fig_D5_sentiment_by_topic` | Fig. 8 | RQ3: which topics are the most negative or positive? |
| E. Validation | `fig_E1_umap_topic_map` | Fig. 9 | Do the topics form separate regions of the document map? |
| | `fig_E2_topic_sensitivity` | Fig. 10 | Do the results change when `min_topic_size` changes? |
| | `fig_E3_sentiment_confidence` | Fig. 11 | How confident is the sentiment model? |

Figures marked "-" are exploratory or used in the slides and do not appear in the paper.

## Limitations

The data cover only Reddit users, and r/Professors supplies 35% of the documents.
Stakeholder labels come from subreddits, so role and community are confounded.
Documents are nested in threads, which makes p-values too optimistic; interpretation therefore
relies on effect sizes. The sentiment model over-predicts negative labels, and it was checked
on only 60 documents. All results are associations, not causes.
