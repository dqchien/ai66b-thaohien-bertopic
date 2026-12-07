from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, kruskal, mannwhitneyu

from config import H3_TOPIC_GROUPS, STATS_REPORT


# ---- Descriptive summaries ------------------------------------------------------

def summarize_group_distribution(df: pd.DataFrame) -> pd.DataFrame:
    return df['stakeholder_group'].value_counts(dropna=False).rename_axis('stakeholder_group').reset_index(name='count')


def summarize_posts_and_comments(df: pd.DataFrame) -> pd.DataFrame:
    return df['type'].value_counts(dropna=False).rename_axis('type').reset_index(name='count')


def most_active_subreddits(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    return df['specific_subreddit'].value_counts().head(top_n).rename_axis('subreddit').reset_index(name='count')


def text_length_summary(df: pd.DataFrame) -> pd.Series:
    return df['text_length'].describe()


# ---- Statistical tests (FIX: previously computed outside the pipeline) --------

def chi_square(table: pd.DataFrame) -> dict:
    """Chi-square test of independence + effect size + standardized residuals.

    * chi2 / p : is the distribution of the columns different across the rows?
    * Cramér's V (0-1): HOW different. With thousands of documents even tiny
      differences become 'significant', so V is what should be interpreted
      (~0.1 small, ~0.3 medium, ~0.5 large).
    * adjusted standardized residuals: which cells drive the difference
      (|r| > 2 means the cell is clearly above/below what independence predicts).
    """
    table = table.loc[table.sum(axis=1) > 0, table.sum(axis=0) > 0]
    chi2, p, dof, expected = chi2_contingency(table, correction=False)
    n = table.values.sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    row_p = table.sum(axis=1).values[:, None] / n
    col_p = table.sum(axis=0).values[None, :] / n
    resid = (table.values - expected) / np.sqrt(expected * (1 - row_p) * (1 - col_p))
    return {
        'chi2': chi2, 'dof': dof, 'p': p, 'n': int(n), 'cramers_v': v,
        'min_expected': float(expected.min()), 'cells_lt5': int((expected < 5).sum()), 'cells': int(expected.size),
        'residuals': pd.DataFrame(resid, index=table.index, columns=table.columns),
    }


def run_statistical_tests(df: pd.DataFrame) -> dict:
    """Tests for RQ2 (topic x group) and RQ3 (sentiment x group / topic).

    Parents (very few documents) are excluded from the tests and reported
    descriptively; outliers (topic -1) are excluded from topic tests.
    """
    two = df[df['stakeholder_group'].isin(['educators', 'students'])]
    in_topic = two[two['topic_id'] != -1]
    results = {
        'RQ2 topic x group (educators vs students)': chi_square(pd.crosstab(in_topic['stakeholder_group'], in_topic['topic_id'])),
        'RQ3 sentiment x group (educators vs students)': chi_square(pd.crosstab(two['stakeholder_group'], two['sentiment'])),
        'RQ3 sentiment x topic (all groups)': chi_square(pd.crosstab(df.loc[df.topic_id != -1, 'topic_id'], df.loc[df.topic_id != -1, 'sentiment'])),
    }
    # Polarity is continuous and skewed -> rank-based Kruskal-Wallis instead of ANOVA.
    groups = [g['polarity'].values for _, g in two.groupby('stakeholder_group')]
    h, p = kruskal(*groups)
    results['RQ3 polarity by group (Kruskal-Wallis)'] = {'H': h, 'p': p}

    results['H3 integrity vs tool-use topics'] = h3_group_test(df)
    results['Robustness without r/Professors'] = robustness_without(df, 'Professors')
    results['Outlier profile'] = outlier_profile(df)

    lines = ['Statistical tests', '=================']
    for name, r in results.items():
        lines.append(f'\n{name}')
        if 'chi2' in r:
            lines.append(f"  chi2({r['dof']}, N={r['n']}) = {r['chi2']:.2f}, p = {r['p']:.3g}, Cramér's V = {r['cramers_v']:.3f}")
            lines.append(f"  min expected count = {r['min_expected']:.1f}; cells with expected < 5: {r['cells_lt5']}/{r['cells']}")
            lines.append('  adjusted standardized residuals:')
            lines.append(r['residuals'].round(2).to_string())
        else:
            lines += [f'  {k} = {v:.4g}' if isinstance(v, float) else f'  {k} = {v}' for k, v in r.items()]
    STATS_REPORT.write_text('\n'.join(lines), encoding='utf-8')
    return results


def h3_group_test(df: pd.DataFrame) -> dict:
    """Direct test of H3: polarity of integrity topics vs. tool-use topics.

    Mann-Whitney U (polarity is skewed) with rank-biserial correlation as effect
    size: r = 1 - 2U/(n1*n2), range -1..1; |r| ~0.1 small, ~0.3 medium, ~0.5 large.
    Positive r here means tool-use documents tend to have higher polarity.
    """
    a = df.loc[df['topic_id'].isin(H3_TOPIC_GROUPS['integrity']), 'polarity']
    b = df.loc[df['topic_id'].isin(H3_TOPIC_GROUPS['tool_use']), 'polarity']
    u, p = mannwhitneyu(a, b, alternative='two-sided')
    sub = df[df['topic_id'].isin(H3_TOPIC_GROUPS['integrity'] + H3_TOPIC_GROUPS['tool_use'])]
    group = np.where(sub['topic_id'].isin(H3_TOPIC_GROUPS['integrity']), 'integrity', 'tool_use')
    labels = chi_square(pd.crosstab(group, sub['sentiment']))
    neg = pd.crosstab(group, sub['sentiment'], normalize='index')['negative']
    return {
        'n_integrity': len(a), 'n_tool_use': len(b),
        'mean_polarity_integrity': float(a.mean()), 'mean_polarity_tool_use': float(b.mean()),
        'share_negative_integrity': float(neg['integrity']), 'share_negative_tool_use': float(neg['tool_use']),
        'mann_whitney_U': float(u), 'p': float(p), 'rank_biserial_r': float(1 - 2 * u / (len(a) * len(b))),
        'labels_chi2': float(labels['chi2']), 'labels_p': float(labels['p']), 'labels_cramers_v': float(labels['cramers_v']),
    }


def robustness_without(df: pd.DataFrame, subreddit: str) -> dict:
    """Documents from one subreddit/thread are not independent, which makes chi-square
    p-values too optimistic. As a check, the effect sizes are recomputed without the
    largest community; similar V values mean one community does not drive the result."""
    rest = df[df['specific_subreddit'] != subreddit]
    two = rest[rest['stakeholder_group'].isin(['educators', 'students'])]
    in_topic = two[two['topic_id'] != -1]
    return {
        'documents_left': len(rest),
        'V_topic_x_group': float(chi_square(pd.crosstab(in_topic['stakeholder_group'], in_topic['topic_id']))['cramers_v']),
        'V_sentiment_x_group': float(chi_square(pd.crosstab(two['stakeholder_group'], two['sentiment']))['cramers_v']),
    }


def outlier_profile(df: pd.DataFrame) -> dict:
    """Are outliers (topic -1) a biased subset? Compare them with topic documents."""
    o = df['topic_id'] == -1
    out = {'outlier_share': float(o.mean())}
    for g, sub in df.groupby('stakeholder_group'):
        out[f'outlier_share_{g}'] = float((sub['topic_id'] == -1).mean())
    out['median_words_outliers'] = float(df.loc[o, 'word_count'].median())
    out['median_words_topics'] = float(df.loc[~o, 'word_count'].median())
    out['mean_polarity_outliers'] = float(df.loc[o, 'polarity'].mean())
    out['mean_polarity_topics'] = float(df.loc[~o, 'polarity'].mean())
    return out
