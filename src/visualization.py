"""All figures, grouped by the four parts required by the course.

  A. Data profiling & preparation   (fig_A*)
  B. Exploratory data analysis      (fig_B*)
  C. Technique diagram              (fig_C*)
  D. Results & findings             (fig_D*)
  E. Model validation               (fig_E*)

Design rules used everywhere:
  * one fixed colour per stakeholder group, identical in every figure;
  * proportions (row %) instead of raw counts whenever groups of very different
    size are compared (educators ~70% vs parents <1%);
  * numbers written on bars/cells so values can be read without the axis;
  * titles state the finding, not only the chart type.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from config import BERTOPIC_CONFIG, FIGURE_DIR, MIN_WORDS

GROUP_COLORS = {'educators': '#2a6f97', 'students': '#e07a2f', 'parents': '#6a994e'}
GROUP_ORDER = ['educators', 'students', 'parents']
SENT_COLORS = {'negative': '#c0392b', 'neutral': '#b0b0b0', 'positive': '#2e8b57'}
SENT_ORDER = ['negative', 'neutral', 'positive']
GREY = '#9a9a9a'
TOP_TOPICS = 15

sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams.update({'axes.titleweight': 'bold', 'axes.titlesize': 12, 'figure.dpi': 100})


def save_figure(name: str, fig) -> Path:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / name
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    return path


def _label_bars(ax, fmt='{:,.0f}', horizontal=True, pad=3):
    for c in ax.containers:
        ax.bar_label(c, fmt=fmt, padding=pad, fontsize=9)


# =============================================================================
# A. Data profiling & preparation
# =============================================================================

def plot_cleaning_funnel(log: pd.DataFrame):
    """A1. How many documents each preparation step removed."""
    log = log.copy()
    log['removed'] = (log['rows'].shift(1) - log['rows']).fillna(0).astype(int)
    fig, ax = plt.subplots(figsize=(9, 4))
    y = np.arange(len(log))[::-1]
    ax.barh(y, log['rows'], color='#2a6f97')
    for yi, (_, r) in zip(y, log.iterrows()):
        txt = f"{r['rows']:,}" + (f"   (-{r['removed']:,})" if r['removed'] else '')
        ax.text(r['rows'] + 80, yi, txt, va='center', fontsize=9)
    ax.set_yticks(y, log['step'])
    ax.set_xlim(0, log['rows'].max() * 1.25)
    ax.set_xlabel('Documents remaining')
    ax.set_title(f"Data preparation: {log['rows'].iloc[0]:,} -> {log['rows'].iloc[-1]:,} documents")
    return save_figure('fig_A1_cleaning_funnel.png', fig)


def plot_missing_values(raw: pd.DataFrame):
    """A2. Missing values per column in the raw file, explained by post/comment structure."""
    miss = (raw.isna().mean() * 100).sort_values()
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ['#c0392b' if v > 50 else '#2a6f97' for v in miss.values]
    ax.barh(miss.index, miss.values, color=colors)
    for i, v in enumerate(miss.values):
        ax.text(v + 1, i, f'{v:.1f}%', va='center', fontsize=9)
    ax.set_xlim(0, 115)
    ax.set_xlabel('% missing')
    ax.set_title('Missing values: title/num_comments exist only for posts (10.5%)')
    return save_figure('fig_A2_missing_values.png', fig)


def plot_top_subreddits(df: pd.DataFrame, top_n: int = 12):
    """A3. Concentration: a few subreddits supply most documents."""
    counts = df.groupby(['specific_subreddit', 'stakeholder_group']).size().reset_index(name='n')
    counts = counts.sort_values('n', ascending=False).head(top_n)
    counts['share'] = counts['n'] / len(df) * 100
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(counts['specific_subreddit'][::-1], counts['share'][::-1],
            color=[GROUP_COLORS[g] for g in counts['stakeholder_group'][::-1]])
    for i, v in enumerate(counts['share'][::-1]):
        ax.text(v + 0.3, i, f'{v:.1f}%', va='center', fontsize=9)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GROUP_COLORS[g]) for g in GROUP_ORDER]
    ax.legend(handles, GROUP_ORDER, title='Group label', loc='lower right')
    ax.set_xlabel('% of analysed documents')
    ax.set_title(f'Top {top_n} subreddits: r/{counts.iloc[0, 0]} alone = {counts.iloc[0]["share"]:.0f}%')
    return save_figure('fig_A3_top_subreddits.png', fig)


# =============================================================================
# B. Exploratory data analysis
# =============================================================================

def plot_stakeholder_distribution(df: pd.DataFrame):
    """B1. Group sizes (counts and %), groups now normalised (no separate 'educator')."""
    counts = df['stakeholder_group'].value_counts().reindex(GROUP_ORDER)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.barh(counts.index[::-1], counts.values[::-1], color=[GROUP_COLORS[g] for g in counts.index[::-1]])
    for i, v in enumerate(counts.values[::-1]):
        ax.text(v + 60, i, f'{v:,}  ({v / counts.sum():.1%})', va='center', fontsize=10)
    ax.set_xlim(0, counts.max() * 1.3)
    ax.set_xlabel('Documents')
    ax.set_title('Corpus is dominated by educators; parents are <1%')
    return save_figure('fig_B1_stakeholder_distribution.png', fig)


def plot_activity_over_time(df: pd.DataFrame):
    """B2. Monthly volume per group."""
    m = df.assign(month=df['created_utc'].dt.tz_localize(None).dt.to_period('M').dt.to_timestamp())
    tab = m.groupby(['month', 'stakeholder_group']).size().unstack(fill_value=0).reindex(columns=GROUP_ORDER, fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for g in GROUP_ORDER:
        ax.plot(tab.index, tab[g], marker='o', ms=3, color=GROUP_COLORS[g], label=g)
    peak = tab.sum(axis=1).idxmax()
    ax.annotate(f'peak {peak:%b %Y}: {tab.sum(axis=1).max():,} docs', xy=(peak, tab.loc[peak].max()),
                xytext=(-170, -10), textcoords='offset points', arrowprops=dict(arrowstyle='->', color='black'))
    ax.set_ylabel('Documents per month')
    ax.legend()
    ax.set_title('Activity is concentrated in mid-2025 (likely a collection artefact)')
    return save_figure('fig_B2_activity_over_time.png', fig)


def plot_text_length_by_group(df: pd.DataFrame):
    """B3. Text length per group on a log scale (distribution is strongly right-skewed)."""
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.boxplot(data=df, x='word_count', y='stakeholder_group', order=GROUP_ORDER, hue='stakeholder_group',
                palette=GROUP_COLORS, legend=False, showfliers=False, ax=ax)
    ax.set_xscale('log')
    med = df.groupby('stakeholder_group')['word_count'].median()
    for i, g in enumerate(GROUP_ORDER):
        ax.text(ax.get_xlim()[1] * 0.95, i, f'median {med[g]:.0f}', ha='right', va='center', fontsize=9)
    ax.set_xlabel('Words per document (log scale; outliers hidden)')
    ax.set_ylabel('')
    ax.set_title(f'Text length by group (documents with < {MIN_WORDS} words removed)')
    return save_figure('fig_B3_text_length_by_group.png', fig)


# =============================================================================
# C. Technique diagram
# =============================================================================

def plot_bertopic_diagram(n_docs: int, n_topics: int, outlier_share: float, example_topic: tuple[str, list[str]]):
    """C1. BERTopic pipeline with the real numbers of this run."""
    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.set_xlim(0, 13); ax.set_ylim(0, 5.2); ax.axis('off')
    steps = [
        ('Documents', f'{n_docs:,} Reddit\nposts & comments\n(cleaned, English)', '#e8eef4'),
        ('1. Embedding', 'Sentence-BERT\nall-MiniLM-L6-v2\n-> 384 numbers / doc\nsimilar meaning =\nnearby vectors', '#d6e6f2'),
        ('2. UMAP', f"384-d -> {BERTOPIC_CONFIG['umap_n_components']}-d\nkeeps neighbours\nclose; seed fixed", '#d6e6f2'),
        ('3. HDBSCAN', f"dense regions = topics\nmin size = {BERTOPIC_CONFIG['min_topic_size']}\nsparse docs -> -1\n(outliers)", '#d6e6f2'),
        ('4. c-TF-IDF', 'words frequent in\nTHIS topic but rare\nin others\n(stop words removed)', '#fbe3cf'),
    ]
    w, h, gap, y0 = 2.2, 2.3, 0.35, 2.3
    for i, (title, body, col) in enumerate(steps):
        x = 0.2 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle='round,pad=0.05', fc=col, ec='#34495e'))
        ax.text(x + w / 2, y0 + h - 0.3, title, ha='center', fontweight='bold', fontsize=11)
        ax.text(x + w / 2, y0 + h / 2 - 0.25, body, ha='center', va='center', fontsize=9)
        if i:
            ax.add_patch(FancyArrowPatch((x - gap + 0.02, y0 + h / 2), (x - 0.02, y0 + h / 2),
                                         arrowstyle='-|>', mutation_scale=15, color='#34495e'))
    ax.add_patch(FancyBboxPatch((0.2, 0.15), 12.6, 1.6, boxstyle='round,pad=0.05', fc='#fff8e1', ec='#c9a227'))
    label, words = example_topic
    ax.text(0.45, 1.35, 'Output of this run:', fontweight='bold', fontsize=10)
    ax.text(0.45, 0.95, f'{n_topics} topics + outliers ({outlier_share:.0%} of documents not assigned to any topic)', fontsize=10)
    ax.text(0.45, 0.5, f'Example - {label}:  ' + ', '.join(words[:8]), fontsize=10, style='italic')
    ax.text(8.6, 1.35, 'Steps 1-3 decide WHICH documents form a topic.\nStep 4 only decides how the topic is NAMED.',
            fontsize=9, color='#7f5f00', va='top')
    ax.set_title('How BERTopic turns text into topics (numbers from this run)', fontsize=13)
    return save_figure('fig_C1_bertopic_pipeline.png', fig)


def plot_ctfidf_example(model, topic_ids: list[int]):
    """C2. What c-TF-IDF outputs: weighted keywords per topic (small multiples)."""
    n = len(topic_ids)
    cols = 3
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(12, 2.6 * rows))
    for ax, t in zip(axes.flat, topic_ids):
        words = model.get_topic(t)[:6][::-1]
        ax.barh([w for w, _ in words], [s for _, s in words], color='#e07a2f')
        ax.set_title(f'Topic {t}', fontsize=10)
        ax.tick_params(labelsize=8)
        ax.set_xlabel('c-TF-IDF weight', fontsize=8)
    for ax in list(axes.flat)[n:]:
        ax.axis('off')
    fig.suptitle('c-TF-IDF keywords of the largest topics (higher = more specific to the topic)', fontweight='bold')
    return save_figure('fig_C2_ctfidf_keywords.png', fig)


# =============================================================================
# D. Results & findings
# =============================================================================

def plot_topic_frequency(topic_df: pd.DataFrame):
    """D1 (RQ1). Topic sizes, labelled by top words, outliers shown separately in grey."""
    t = topic_df.sort_values('Count', ascending=False)
    top = pd.concat([t[t.Topic == -1], t[t.Topic != -1].head(TOP_TOPICS)])
    total = topic_df['Count'].sum()
    fig, ax = plt.subplots(figsize=(10, 6.5))
    y = np.arange(len(top))[::-1]
    ax.barh(y, top['Count'], color=[GREY if i == -1 else '#2a6f97' for i in top['Topic']])
    for yi, c in zip(y, top['Count']):
        ax.text(c + 15, yi, f'{c:,} ({c / total:.1%})', va='center', fontsize=8)
    ax.set_yticks(y, top['Label'], fontsize=8)
    ax.set_xlabel('Documents')
    n_topics = (topic_df.Topic != -1).sum()
    ax.set_title(f'RQ1: {n_topics} topics found - largest {TOP_TOPICS} shown, outliers in grey')
    return save_figure('fig_D1_topic_frequency.png', fig)


def _top_topic_ids(df: pd.DataFrame) -> list[int]:
    return df.loc[df.topic_id != -1, 'topic_id'].value_counts().head(TOP_TOPICS).index.tolist()


def plot_topic_by_stakeholder(df: pd.DataFrame):
    """D2 (RQ2). Share of each group's documents in each topic (column %), not raw counts."""
    ids = _top_topic_ids(df)
    sub = df[df.topic_id != -1]
    tab = pd.crosstab(sub['topic_label'], sub['stakeholder_group'], normalize='columns') * 100
    labels = sub.drop_duplicates('topic_id').set_index('topic_id').loc[ids, 'topic_label']
    tab = tab.reindex(index=labels.values, columns=GROUP_ORDER)
    fig, ax = plt.subplots(figsize=(8, 7))
    sns.heatmap(tab, annot=True, fmt='.1f', cmap='Blues', cbar_kws={'label': '% of the group\'s documents'}, ax=ax)
    ax.set_xlabel('Stakeholder group (column = 100% of that group\'s topic documents)')
    ax.set_ylabel('')
    ax.set_title('RQ2: Topic share within each group (%)')
    return save_figure('fig_D2_topic_share_by_group.png', fig)


def plot_topic_residuals(residuals: pd.DataFrame, labels: dict):
    """D3 (RQ2). Which topics are over/under-represented among students vs educators."""
    r = residuals.T  # topics x groups
    r = r.loc[r.abs().max(axis=1).sort_values(ascending=False).index[:TOP_TOPICS]]
    r.index = [labels.get(i, i) for i in r.index]
    fig, ax = plt.subplots(figsize=(7, 7))
    lim = max(4, np.abs(r.values).max())
    sns.heatmap(r, annot=True, fmt='.1f', cmap='RdBu_r', center=0, vmin=-lim, vmax=lim,
                cbar_kws={'label': 'adjusted standardized residual'}, ax=ax)
    ax.set_ylabel('')
    ax.set_title('RQ2: Over- (red) / under-represented (blue) topics\n|value| > 2 = clearly different from independence')
    return save_figure('fig_D3_topic_residuals.png', fig)


def plot_sentiment_by_group(df: pd.DataFrame):
    """D4 (RQ3). 100% stacked bars: sentiment mix per group, with n."""
    tab = pd.crosstab(df['stakeholder_group'], df['sentiment'], normalize='index').reindex(index=GROUP_ORDER, columns=SENT_ORDER) * 100
    n = df['stakeholder_group'].value_counts()
    fig, ax = plt.subplots(figsize=(9, 3.4))
    left = np.zeros(len(tab))
    for s in SENT_ORDER:
        ax.barh(tab.index, tab[s], left=left, color=SENT_COLORS[s], label=s)
        for i, (l, v) in enumerate(zip(left, tab[s])):
            if v > 4:
                ax.text(l + v / 2, i, f'{v:.0f}%', ha='center', va='center', color='white', fontsize=9, fontweight='bold')
        left += tab[s].values
    ax.set_yticks(range(len(tab)), [f'{g}\n(n={n[g]:,})' for g in tab.index])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel('% of the group\'s documents')
    ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.25), frameon=False)
    ax.set_title('RQ3: Sentiment mix by stakeholder group')
    return save_figure('fig_D4_sentiment_by_group.png', fig)


def plot_sentiment_by_topic(df: pd.DataFrame):
    """D5 (RQ3). Mean polarity (P(pos) - P(neg)) per topic with 95% CI, sorted."""
    ids = _top_topic_ids(df)
    sub = df[df.topic_id.isin(ids)]
    stats = sub.groupby('topic_label')['polarity'].agg(['mean', 'std', 'count'])
    stats['ci'] = 1.96 * stats['std'] / np.sqrt(stats['count'])
    stats = stats.sort_values('mean')
    overall = df['polarity'].mean()
    fig, ax = plt.subplots(figsize=(9, 6.5))
    colors = [SENT_COLORS['negative'] if m < 0 else SENT_COLORS['positive'] for m in stats['mean']]
    ax.barh(stats.index, stats['mean'], xerr=stats['ci'], color=colors, alpha=0.85, error_kw=dict(lw=1, capsize=2))
    ax.axvline(0, color='black', lw=0.8)
    ax.axvline(overall, color='black', ls='--', lw=0.8)
    ax.text(overall, len(stats) - 0.4, f' corpus mean {overall:+.2f}', fontsize=8)
    ax.tick_params(axis='y', labelsize=8)
    ax.set_xlabel('Mean polarity = P(positive) - P(negative)   (bars: 95% CI)')
    ax.set_title('RQ3: Which topics are discussed most negatively / positively')
    return save_figure('fig_D5_sentiment_by_topic.png', fig)


# =============================================================================
# E. Model validation
# =============================================================================

def plot_umap_topic_map(df: pd.DataFrame):
    """E1. 2-D UMAP map: do topics form separate regions? Outliers in grey."""
    ids = _top_topic_ids(df)[:10]
    fig, ax = plt.subplots(figsize=(9, 7))
    other = df[~df.topic_id.isin(ids)]
    ax.scatter(other.umap_x, other.umap_y, s=2, c='#d5d5d5', label='outliers / smaller topics', rasterized=True)
    palette = sns.color_palette('tab10', len(ids))
    for c, t in zip(palette, ids):
        s = df[df.topic_id == t]
        ax.scatter(s.umap_x, s.umap_y, s=3, color=c, label=s['topic_label'].iloc[0][:40], rasterized=True)
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(markerscale=4, fontsize=7, loc='center left', bbox_to_anchor=(1, 0.5))
    ax.set_title('Document map (UMAP 2-D): each dot = one document, colour = topic')
    return save_figure('fig_E1_umap_topic_map.png', fig)


def plot_sensitivity(sens: pd.DataFrame, chosen: int):
    """E2. How the result depends on HDBSCAN's min_topic_size."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
    specs = [('n_topics', 'Number of topics', '{:.0f}'), ('outlier_share', 'Outlier share', '{:.0%}'),
             ('topic_diversity', 'Topic diversity (0-1)', '{:.2f}')]
    for ax, (col, title, fmt) in zip(axes, specs):
        ax.plot(sens['min_topic_size'], sens[col], marker='o', color='#2a6f97')
        for x, v in zip(sens['min_topic_size'], sens[col]):
            ax.annotate(fmt.format(v), (x, v), textcoords='offset points', xytext=(0, 7), ha='center', fontsize=9)
        ax.axvline(chosen, color='#e07a2f', ls='--', lw=1)
        ax.set_xlabel('min_topic_size')
        ax.set_title(title, fontsize=11)
        ax.margins(y=0.25)
    fig.suptitle(f'Sensitivity check (orange line = chosen setting {chosen})', fontweight='bold')
    return save_figure('fig_E2_topic_sensitivity.png', fig)


def plot_sentiment_confidence(df: pd.DataFrame):
    """E3. How sure the sentiment model is about each predicted label."""
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for s in SENT_ORDER:
        sns.kdeplot(df.loc[df.sentiment == s, 'confidence'], ax=ax, color=SENT_COLORS[s], fill=True, alpha=0.25,
                    label=f"{s} (n={(df.sentiment == s).sum():,})", clip=(1 / 3, 1))
    low = (df['confidence'] < 0.5).mean()
    ax.axvline(0.5, color='black', ls='--', lw=0.8)
    ax.text(0.505, ax.get_ylim()[1] * 0.9, f'{low:.0%} of documents\nbelow 0.5', fontsize=9)
    ax.set_xlabel('Probability of the predicted label (1/3 = guessing, 1 = certain)')
    ax.legend()
    ax.set_title('Sentiment model confidence by predicted label')
    return save_figure('fig_E3_sentiment_confidence.png', fig)
