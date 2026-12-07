"""Recompute the statistics quoted in the final report from the saved pipeline outputs.

Run from the project root: python reports/report_statistics.py (requires pandas, numpy, scipy).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parent.parent
SEED = 42
PERMUTATIONS = 10000


def chi_square(table: pd.DataFrame, label: str):
    chi2, p, dof, expected = chi2_contingency(table, correction=False)
    n = table.values.sum()
    cramers_v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    print(f'{label}: chi2={chi2:.2f}, df={dof}, N={n}, p={p:.3g}, V={cramers_v:.3f}, '
          f'min expected={expected.min():.2f}, cells<5={(expected < 5).sum()}/{expected.size}')


def permutation_test(groups: pd.Series, topics: pd.Series):
    g = pd.Categorical(groups).codes.astype(int)
    t = pd.Categorical(topics).codes.astype(int)
    n_g, n_t = g.max() + 1, t.max() + 1

    def statistic(codes):
        observed = np.bincount(codes * n_t + t, minlength=n_g * n_t).reshape(n_g, n_t).astype(float)
        expected = observed.sum(1, keepdims=True) * observed.sum(0, keepdims=True) / observed.sum()
        return ((observed - expected) ** 2 / expected).sum()

    rng = np.random.default_rng(SEED)
    base = statistic(g)
    hits = sum(statistic(rng.permutation(g)) >= base for _ in range(PERMUTATIONS))
    print(f'Permutation test: hits={hits}/{PERMUTATIONS}, p={(hits + 1) / (PERMUTATIONS + 1):.5f}')


def main():
    df = pd.read_csv(ROOT / 'data' / 'outputs' / 'sentiment_predictions.csv')
    df['group'] = df['stakeholder_group'].replace({'educator': 'educators'})
    table = pd.crosstab(df['group'], df['topic_id'])

    print(df['group'].value_counts(), df['type'].value_counts(), df['sentiment'].value_counts(), sep='\n')
    print(table, (table.div(table.sum(axis=1), axis=0) * 100).round(2), sep='\n')

    chi_square(table, 'All groups x all topics')
    permutation_test(df['group'], df['topic_id'])
    chi_square(table.loc[['educators', 'students']], 'Educators vs students x all topics')
    chi_square(table.loc[['educators', 'students'], [0, 2]], 'Educators vs students x topics 0 and 2')


if __name__ == '__main__':
    main()
