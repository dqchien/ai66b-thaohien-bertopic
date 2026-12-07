"""Compare the sentiment model with manual labels.

1. Open data/outputs/sentiment_manual_check_sample.csv.
2. For each row, read `combined_text` and write negative / neutral / positive in
   `manual_label` WITHOUT looking at the `sentiment` column (to avoid anchoring).
3. Run:  python -m src.validate_sentiment

Reports accuracy, macro-F1, Cohen's kappa and the confusion matrix.
"""
from __future__ import annotations

import pandas as pd
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix, f1_score

from config import SENTIMENT_CHECK_SAMPLE, SENTIMENT_RESULTS

LABELS = ['negative', 'neutral', 'positive']


def main() -> None:
    df = pd.read_csv(SENTIMENT_CHECK_SAMPLE).dropna(how='all')   # Excel may append empty rows
    df['manual_label'] = df['manual_label'].astype(str).str.strip().str.lower()
    done = df[df['manual_label'].isin(LABELS)]
    if done.empty:
        print(f'No manual labels yet in {SENTIMENT_CHECK_SAMPLE.name} (column manual_label).')
        return
    y_true, y_pred = done['manual_label'], done['sentiment']
    print(f'Labelled documents: {len(done)} of {len(df)}')
    print(f'Accuracy:      {accuracy_score(y_true, y_pred):.3f}')
    print(f'Macro-F1:      {f1_score(y_true, y_pred, labels=LABELS, average="macro"):.3f}')
    print(f"Cohen's kappa: {cohen_kappa_score(y_true, y_pred, labels=LABELS):.3f}")
    cm = pd.DataFrame(confusion_matrix(y_true, y_pred, labels=LABELS),
                      index=[f'manual {l}' for l in LABELS], columns=[f'model {l}' for l in LABELS])
    print(cm.to_string())

    # The sample has the same number of documents per PREDICTED label, so plain accuracy
    # over-weights the rare 'positive' class. Precision per predicted label is unbiased;
    # weighting it by each label's share in the full corpus estimates corpus accuracy.
    prec = done.assign(ok=y_true == y_pred).groupby('sentiment')['ok'].mean()
    share = pd.read_csv(SENTIMENT_RESULTS, usecols=['sentiment'])['sentiment'].value_counts(normalize=True)
    print()
    print('Precision per predicted label (share of model labels a human agrees with):')
    for lab in LABELS:
        print(f'  {lab:<9} {prec.get(lab, float("nan")):.2f}  (corpus share {share.get(lab, 0):.1%})')
    print(f'Corpus-weighted accuracy: {(prec * share).sum():.3f}')
    conf = done['confidence']
    print(f'Median confidence: agree {conf[y_true == y_pred].median():.2f}, disagree {conf[y_true != y_pred].median():.2f}')


if __name__ == '__main__':
    main()
