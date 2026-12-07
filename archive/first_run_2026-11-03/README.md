# First run (3 Nov 2026) - kept for comparison only

This folder holds the code, figures and topic summary of the first, failed run.
It is not used by the pipeline. The paper (Section V-B) explains why it failed:

1. No stop-word list reached c-TF-IDF, so topics were described by "the", "and", ...
2. The sentiment code expected `LABEL_0/1/2`, but the model returns
   `negative/neutral/positive`, so every document became neutral.
3. With `min_topic_size` >= 50, HDBSCAN put 98% of documents into one topic.

`paper/` holds the report written from this run.
