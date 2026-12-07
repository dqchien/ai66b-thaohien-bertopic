"""Build the IEEE-style report (two columns, A4) from the pipeline's figures.

Usage:  python paper/build_paper.py <project root>
Citations are written as C('key', ...) and numbered by order of first use;
the script checks that every reference is cited and prints the word count.
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips

ROOT = Path(sys.argv[1])
FIG = ROOT / 'reports' / 'figures'
OUT = ROOT / 'paper' / 'REPORT_FINAL_IEEE.docx'
FONT = 'Times New Roman'
COL_W = Inches(3.42)
FULL_W = Inches(6.9)

# ================================================================ references
REFS = {
    'unesco': 'UNESCO, Guidance for Generative AI in Education and Research. Paris, France: UNESCO, 2023.',
    'miao_t': 'F. Miao and M. Cukurova, AI Competency Framework for Teachers. Paris, France: UNESCO, 2024.',
    'miao_s': 'F. Miao, K. Shiohira, and N. Lao, AI Competency Framework for Students. Paris, France: UNESCO, 2024.',
    'lda': 'D. M. Blei, A. Y. Ng, and M. I. Jordan, “Latent Dirichlet allocation,” J. Mach. Learn. Res., '
           'vol. 3, pp. 993–1022, 2003.',
    'bertopic': 'M. Grootendorst, “BERTopic: Neural topic modeling with a class-based TF-IDF procedure,” '
                '2022, arXiv:2203.05794.',
    'tam': 'F. D. Davis, “Perceived usefulness, perceived ease of use, and user acceptance of information '
           'technology,” MIS Quart., vol. 13, no. 3, pp. 319–340, 1989.',
    'scot': 'T. J. Pinch and W. E. Bijker, “The social construction of facts and artefacts,” Soc. Stud. '
            'Sci., vol. 14, no. 3, pp. 399–441, 1984.',
    'detect': 'W. Liang, M. Yuksekgonul, Y. Mao, E. Wu, and J. Zou, “GPT detectors are biased against '
              'non-native English writers,” Patterns, vol. 4, no. 7, Art. no. 100779, 2023.',
    'data_paper': 'P. M. Kumarage, S. Gunasekara, and M. Saarela, “Stakeholder perspectives on generative AI '
                  'in education: A dataset of Reddit posts and comments (2022–2025),” Data Brief, vol. 66, '
                  'Art. no. 112871, 2026, doi: 10.1016/j.dib.2026.112871.',
    'data_repo': 'P. M. Kumarage, S. Gunasekara, and M. Saarela, “Reddit discussions on generative AI in '
                 'education dataset,” Mendeley Data, v1, doi: 10.17632/z6794ft3fs.1.',
    'ethics': 'N. Proferes, N. Jones, S. Gilbert, C. Fiesler, and M. Zimmer, “Studying Reddit: A systematic '
              'overview of disciplines, approaches, methods, and ethics,” Soc. Media Soc., vol. 7, no. 2, 2021.',
    'sbert': 'N. Reimers and I. Gurevych, “Sentence-BERT: Sentence embeddings using Siamese BERT-networks,” '
             'in Proc. EMNLP-IJCNLP, 2019, pp. 3982–3992.',
    'minilm': 'W. Wang, F. Wei, L. Dong, H. Bao, N. Yang, and M. Zhou, “MiniLM: Deep self-attention '
              'distillation for task-agnostic compression of pre-trained transformers,” in Proc. NeurIPS, 2020, '
              'pp. 5776–5788.',
    'umap': 'L. McInnes, J. Healy, and J. Melville, “UMAP: Uniform manifold approximation and projection for '
            'dimension reduction,” 2018, arXiv:1802.03426.',
    'hdbscan': 'R. J. G. B. Campello, D. Moulavi, and J. Sander, “Density-based clustering based on '
               'hierarchical density estimates,” in Proc. PAKDD, 2013, pp. 160–172.',
    'hdbscan_sw': 'L. McInnes, J. Healy, and S. Astels, “hdbscan: Hierarchical density based clustering,” '
                  'J. Open Source Softw., vol. 2, no. 11, Art. no. 205, 2017.',
    'timelms': 'D. Loureiro, F. Barbieri, L. Neves, L. Espinosa-Anke, and J. Camacho-Collados, “TimeLMs: '
               'Diachronic language models from Twitter,” in Proc. 60th Annu. Meeting ACL: Syst. Demonstrations, '
               '2022, pp. 251–260.',
    'cohen': 'J. Cohen, Statistical Power Analysis for the Behavioral Sciences, 2nd ed. Hillsdale, NJ, USA: '
             'Lawrence Erlbaum, 1988.',
    'agresti': 'A. Agresti, Categorical Data Analysis, 3rd ed. Hoboken, NJ, USA: Wiley, 2013.',
    'kruskal': 'W. H. Kruskal and W. A. Wallis, “Use of ranks in one-criterion variance analysis,” J. '
               'Amer. Statist. Assoc., vol. 47, no. 260, pp. 583–621, 1952.',
    'mannwhitney': 'H. B. Mann and D. R. Whitney, “On a test of whether one of two random variables is '
                   'stochastically larger than the other,” Ann. Math. Statist., vol. 18, no. 1, pp. 50–60, '
                   '1947.',
    'kerby': 'D. S. Kerby, “The simple difference formula: An approach to teaching nonparametric '
             'correlation,” Compr. Psychol., vol. 3, Art. no. 11.IT.3.1, 2014.',
    'diversity': 'A. B. Dieng, F. J. R. Ruiz, and D. M. Blei, “Topic modeling in embedding spaces,” Trans. '
                 'Assoc. Comput. Linguist., vol. 8, pp. 439–453, 2020.',
    'kappa': 'J. Cohen, “A coefficient of agreement for nominal scales,” Educ. Psychol. Meas., vol. 20, '
             'no. 1, pp. 37–46, 1960.',
}
ORDER = list(REFS)          # numbering = order in REFS; check below verifies it matches first use
NUM = {k: i + 1 for i, k in enumerate(ORDER)}
USED = []


def C(*keys):
    """Citation text, e.g. C('a','b','c') -> [1]-[3] when consecutive, else [1], [4]."""
    for k in keys:
        if k not in USED: USED.append(k)
    nums = sorted(NUM[k] for k in keys)
    if len(nums) > 2 and nums == list(range(nums[0], nums[-1] + 1)):
        return f'[{nums[0]}]–[{nums[-1]}]'
    return ', '.join(f'[{n}]' for n in nums)


doc = Document()

# ================================================================ styles
def set_font(style_or_run, size=None, bold=None, italic=None):
    f = style_or_run.font
    f.name = FONT
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic
    f.color.rgb = RGBColor(0, 0, 0)
    rpr = style_or_run.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
        rf.attrib.pop(qn('w:' + a), None)
    for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
        rf.set(qn('w:' + a), FONT)


normal = doc.styles['Normal']
set_font(normal, 10)
pf = normal.paragraph_format
pf.space_before = Pt(0); pf.space_after = Pt(0); pf.line_spacing = 1.0
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

h1 = doc.styles['Heading 1']
set_font(h1, 10, bold=True, italic=False)
h1.font.small_caps = True
h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
h1.paragraph_format.space_before = Pt(10); h1.paragraph_format.space_after = Pt(4)
h1.paragraph_format.keep_with_next = True

h2 = doc.styles['Heading 2']
set_font(h2, 10, bold=False, italic=True)
h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
h2.paragraph_format.space_before = Pt(6); h2.paragraph_format.space_after = Pt(2)
h2.paragraph_format.keep_with_next = True

sec = doc.sections[0]
sec.page_width, sec.page_height = Twips(11906), Twips(16838)
sec.top_margin, sec.bottom_margin = Twips(1077), Twips(1417)
sec.left_margin = sec.right_margin = Twips(812)


def set_columns(section, n):
    cols = section._sectPr.find(qn('w:cols'))
    if cols is None:
        cols = OxmlElement('w:cols'); section._sectPr.append(cols)
    cols.set(qn('w:num'), str(n)); cols.set(qn('w:space'), '360')


# ================================================================ helpers
def runs(p, text, size=None, italic=False):
    """Add text; **x** becomes bold (used only for key statistics)."""
    for i, part in enumerate(re.split(r'\*\*(.+?)\*\*', text)):
        if not part: continue
        r = p.add_run(part)
        r.bold = (i % 2 == 1)
        r.italic = italic
        if size: r.font.size = Pt(size)
    return p


def para(text, indent=True, after=0):
    p = doc.add_paragraph()
    if indent: p.paragraph_format.first_line_indent = Inches(0.17)
    p.paragraph_format.space_after = Pt(after)
    return runs(p, text)


def heading(text, level=1):
    return doc.add_heading(text, level=level)


def item(label, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(label + ' '); r.italic = True
    runs(p, text)
    return p


def bullet(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.17)
    p.paragraph_format.first_line_indent = Inches(-0.17)
    p.paragraph_format.space_after = Pt(1)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    runs(p, '•\t' + text)
    return p


fig_no = [0]
def figure(file, caption, width=COL_W):
    fig_no[0] += 1
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / file), width=width)
    c = doc.add_paragraph(); c.paragraph_format.space_after = Pt(8)
    c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    runs(c, f'Fig. {fig_no[0]}.  {caption}', size=8)
    return fig_no[0]


def full_width_figure(file, caption):
    set_columns(doc.add_section(WD_SECTION.CONTINUOUS), 1)
    n = figure(file, caption, FULL_W)
    set_columns(doc.add_section(WD_SECTION.CONTINUOUS), 2)
    return n


def set_cell_border(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    for edge, sz in edges.items():
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz)); e.set(qn('w:color'), '000000')
        b.append(e)


tab_no = [0]
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI']
def table(title, header, rows, widths, note=None):
    """rows: list of lists; a row given as ('section', text) becomes a merged italic group row."""
    tab_no[0] += 1
    for text, sc in ((f'TABLE {ROMAN[tab_no[0] - 1]}', False), (title, True)):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        if text.startswith('TABLE'): p.paragraph_format.space_before = Pt(6)
        r = p.add_run(text); r.font.size = Pt(8); r.font.small_caps = sc
    t = doc.add_table(rows=len(rows) + 1, cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for ci, w in enumerate(widths):           # grid widths: needed so merged rows keep the layout
        t.columns[ci].width = Inches(w)
        for cell in t.columns[ci].cells: cell.width = Inches(w)
    all_rows = [header] + rows
    for ri, row in enumerate(all_rows):
        last = ri == len(rows)
        if isinstance(row, tuple) and row[0] == 'section':
            cell = t.cell(ri, 0).merge(t.cell(ri, len(header) - 1))
            r = cell.paragraphs[0].add_run(row[1]); r.font.size = Pt(8); r.italic = True
            if last: set_cell_border(cell, bottom=8)
            continue
        for ci, val in enumerate(row):
            cell = t.cell(ri, ci); cell.width = Inches(widths[ci])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if widths[ci] >= 1.0 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val)); r.font.size = Pt(8)
            if ri == 0:
                r.bold = True
                set_cell_border(cell, top=8, bottom=4)
            elif last:
                set_cell_border(cell, bottom=8)
    end = doc.add_paragraph(); end.paragraph_format.space_after = Pt(4)
    if note:
        r = end.add_run(note); r.font.size = Pt(7.5)


# ================================================================ content
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('How Educators and Students Discuss Generative AI on Reddit: '
              'A BERTopic Analysis of Topics and Sentiment')
r.font.size = Pt(22); r.bold = True
p.paragraph_format.space_after = Pt(10)
for line, it in (('Chu Vu Thao Hien', False),
                 ('Faculty of Data Science and Artificial Intelligence', True),
                 ('College of Technology, National Economics University, Hanoi, Vietnam', True),
                 ('hienchuvuthao1806@gmail.com', False)):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(line); r.italic = it; r.font.size = Pt(10 if not it else 9)
doc.paragraphs[-1].paragraph_format.space_after = Pt(14)

set_columns(doc.add_section(WD_SECTION.CONTINUOUS), 2)

p = doc.add_paragraph()
r = p.add_run('Abstract—'); r.bold = True; r.italic = True; r.font.size = Pt(9)
runs(p, 'This study analyzes 8,881 English Reddit posts and comments about generative AI (GenAI) in education, '
     'written in educator, student and parent communities. BERTopic was used to discover discussion topics, a '
     'RoBERTa model estimated sentiment, and effect sizes compared groups. The model found 46 topics and left 43.1% '
     'of documents as outliers. Topics covered chatbot use, academic integrity (plagiarism, cheating, AI '
     'detectors), writing, grading and careers. Topic distributions differed clearly between educators and students '
     '(V = 0.394), partly because the two groups post in different communities. Model-estimated sentiment differed '
     'little between groups (V = 0.045) but strongly between topics: integrity topics were far more negative than '
     'topics about using AI tools (rank-biserial r = 0.60). A sensitivity check showed that larger minimum topic '
     'sizes collapse the corpus into one cluster, which explains a failed first run. On 60 manually labeled documents the sentiment model reached 70% '
     'accuracy (Cohen’s κ = 0.55) but over-predicted negative sentiment. All findings describe active '
     'Reddit users and indicate associations, not causes.', size=9)
p.paragraph_format.space_after = Pt(6)
p = doc.add_paragraph()
r = p.add_run('Index Terms—'); r.bold = True; r.italic = True; r.font.size = Pt(9)
runs(p, 'BERTopic, data visualization, education, generative AI, Reddit, sentiment analysis, topic modeling.', size=9)
p.paragraph_format.space_after = Pt(4)

# ---------------------------------------------------------------- I
heading('I. Introduction')
para('Generative AI tools such as ChatGPT can draft essays, explain concepts and produce teaching materials. '
     f'International guidance calls for a human-centered approach and AI literacy {C("unesco", "miao_t", "miao_s")}. '
     'Whether such guidance works depends on how students and teachers actually experience these tools.')
para('Most evidence comes from surveys, interviews and experiments, which are small in scale and use questions '
     'chosen by researchers. Online discussions offer a complementary view because people raise issues in their own '
     'words. Reddit suits this purpose because its communities (subreddits) are organized around roles, such as '
     'r/Professors or r/GradSchool.')
para(f'Large text collections are often analyzed with bag-of-words topic models such as LDA {C("lda")}, which '
     f'ignore context. This study uses BERTopic, which groups documents by meaning {C("bertopic")}. It asks:')
item('RQ1:', 'What major topics appear in Reddit discussions about GenAI in education?')
item('RQ2:', 'How do topic distributions differ between stakeholder groups?')
item('RQ3:', 'How does sentiment vary across stakeholder groups and topics?')
para('Parents are described but not tested, because only 66 parent documents remained after cleaning. A failed '
     'first run is also reported, because its causes show how the technique behaves on this kind of data.')

# ---------------------------------------------------------------- II
heading('II. Background and Hypotheses')
para(f'The Technology Acceptance Model explains adoption through perceived usefulness and ease of use {C("tam")}. '
     'The Social Construction of Technology holds that social groups give a technology different meanings '
     f'according to their interests {C("scot")}; Reddit communities are one place where these meanings are '
     'negotiated. AI detection adds a specific tension, since detectors can wrongly flag non-native English '
     f'writers {C("detect")}. Three hypotheses follow:')
item('H1:', 'Topic distributions differ between educators and students, because the two groups face different '
     'tasks: teaching and assessing versus studying and being assessed.')
item('H2:', 'Educators express more negative sentiment than students, because they carry the burden of '
     'assessment and academic integrity.')
item('H3:', 'Topics about academic integrity (cheating, plagiarism, detection) are more negative than topics '
     'about using AI tools.')

# ---------------------------------------------------------------- III
heading('III. Data and Methods')
heading('A. Dataset', 2)
para(f'The study uses secondary data published by Kumarage et al. {C("data_paper", "data_repo")}, collected from '
     '320 education-related subreddits between September 2022 and October 2025. Their filtered file (9,330 rows) '
     'was manually validated as discussing both GenAI and education, and each row carries a stakeholder label '
     'derived from its subreddit. Usernames were removed by the dataset authors. Because public availability does '
     f'not remove all ethical concerns {C("ethics")}, only aggregate results are reported.')
heading('B. Data Profiling and Preparation', 2)
para('Each row is either a post (966 in the final corpus) or a comment (7,915). Only posts have a title, so a '
     'post document is its title plus body and a comment document is its body alone. Each comment is treated as an '
     'independent document and is not merged with its parent post. Cleaning removed URLs, HTML tags and text in '
     'square brackets, and normalized white space. The bracket rule also deletes the visible text of Markdown links, '
     'which affects 338 raw texts (3.6%).')
para('Profiling revealed one row labeled “educator” next to “educators,” 28 repeated texts, '
     'many very short replies and several non-English communities. Fig. 1 shows the resulting steps. Texts with '
     'fewer than five words were removed because they carry no topic. Non-English texts were removed because both '
     'models are English models: a text was kept when English stop words made up a larger share of its tokens than '
     'common Tagalog, Portuguese and Spanish function words. The final corpus contains 8,881 documents.')
figure('fig_A1_cleaning_funnel.png',
       'Data preparation. Each bar shows the documents remaining after a step; the number in brackets is the '
       'number removed by that step.')

heading('C. Topic Modeling With BERTopic', 2)
para(f'BERTopic {C("bertopic")} divides topic modeling into four steps (Fig. 2); Table I lists the settings.')
item('1)', f'Embedding: Sentence-BERT {C("sbert", "minilm")} turns each document into a 384-dimensional vector. '
     'Documents with similar meaning receive nearby vectors even when they use different words.')
item('2)', f'Dimension reduction: UMAP {C("umap")} reduces the vectors to five dimensions while keeping '
     'neighbors close, because density-based clustering performs poorly in high dimensions.')
item('3)', f'Clustering: HDBSCAN {C("hdbscan", "hdbscan_sw")} treats dense regions as topics. Documents that '
     'belong to no sufficiently dense region are labeled −1 (outliers) instead of being forced into a topic.')
item('4)', 'Topic description: class-based TF-IDF (c-TF-IDF) joins all documents of a topic into one document '
     'and ranks words that are frequent in that topic but rare in the others. This step only names topics; it '
     'does not change which documents belong to them.')
para('Because c-TF-IDF treats each topic as one document, its minimum document frequency counts topics; it was '
     'set to one so that words specific to a single topic are kept. Keywords were then read together with '
     'representative documents, and each important topic was given an interpreted name (Table III).')
table('Model Settings', ['Component', 'Setting'], [
    ['Embedding', 'all-MiniLM-L6-v2 (384 dimensions)'],
    ['UMAP', 'n_neighbors 15, n_components 5, min_dist 0.0, cosine, seed 42'],
    ['HDBSCAN', 'min_cluster_size 25, min_samples 10, euclidean, EOM selection'],
    ['Vectorizer', 'English stop words, 1–2-grams, min_df 1, top 10 words'],
    ['Topic reduction', 'none; outliers not reassigned'],
    ['Sentiment', 'twitter-roberta-base-sentiment-latest, max 512 tokens'],
], [0.85, 2.55])
full_width_figure('fig_C1_bertopic_pipeline.png',
                  'The BERTopic pipeline with the settings and outputs of this study. Steps 1–3 decide which '
                  'documents form a topic; step 4 only decides how each topic is named.')

heading('D. Sentiment Analysis', 2)
para('Each document was classified with a RoBERTa model trained on about 124 million tweets '
     f'{C("timelms")}. For each text it returns three probabilities (negative, neutral, positive) that sum to one. '
     'The most probable label was kept, together with a polarity score, P(positive) − P(negative), ranging '
     'from −1 to +1. Texts longer than 512 tokens (1.9%) were truncated.')
heading('E. Statistical Analysis', 2)
para('Chi-square tests compared topic distributions and sentiment labels between educators and students; '
     'outliers were excluded from topic tests. Cramér’s V measured effect size (about 0.1 small, 0.3 '
     f'medium, 0.5 large {C("cohen")}), and adjusted standardized residuals beyond ±2 marked the cells that '
     f'drove a difference {C("agresti")}. Polarity, which is skewed, was compared between groups with the '
     f'Kruskal–Wallis test {C("kruskal")}. H3 was tested directly: six integrity topics were compared with '
     f'six tool-use topics (Table III) using the Mann–Whitney U test {C("mannwhitney")} with the '
     f'rank-biserial correlation r as effect size {C("kerby")}.')
para('These tests assume independent observations, which does not hold here: the 7,915 comments belong to 691 '
     'threads (median 5, maximum 228 comments per thread), and documents from one subreddit share norms. The '
     'p-values are therefore too optimistic. Interpretation relies on effect sizes, which were recomputed without '
     'r/Professors, the largest community, as a robustness check.')
heading('F. Validation', 2)
para('A two-dimensional UMAP map shows whether topics occupy separate regions. A sensitivity check refitted '
     'HDBSCAN with min_cluster_size set to 15, 25, 50 and 100. Everything else was held fixed: the embeddings, the '
     'five-dimensional UMAP output (same seed as the main model), min_samples and the vectorizer. For each setting '
     'it recorded the number of topics, the outlier share and topic diversity, the share of unique words among all '
     f'topics’ top ten keywords {C("diversity")}. For sentiment, the model’s confidence was inspected, and a '
     'stratified sample of 60 documents (20 per predicted label) was labeled manually by one author from the '
     'overall tone of each text. Agreement was measured with accuracy, precision per predicted label and '
     f'Cohen’s κ {C("kappa")}. Because the sample is balanced while the corpus is not, accuracy was also '
     'reweighted by the corpus share of each predicted label.')

# ---------------------------------------------------------------- IV
heading('IV. Results')
heading('A. Corpus Profile', 2)
table('Corpus After Preparation', ['Characteristic', 'Value'], [
    ['Documents analyzed', '8,881'],
    ['Educators / students / parents', '6,214 / 2,601 / 66'],
    ['Posts / comments', '966 / 7,915'],
    ['Subreddits represented', '106'],
    ['First / last record', '3 Jan 2023 / 30 Oct 2025'],
    ['Median length (words)', '51'],
], [2.0, 1.4])
para('The corpus is unbalanced (Table II). Educator documents make up 70% of the corpus and parent documents less '
     'than 1%. One community, r/Professors, supplied 35.0% of all documents (Fig. 3). Activity is concentrated in '
     'time: 93.9% of documents date from 2025, and June and July 2025 alone account for 55.0% (Fig. 4). This more '
     'likely reflects data collection than a real surge of interest.')
figure('fig_A3_top_subreddits.png',
       'Share of documents from the twelve largest subreddits, colored by stakeholder label.')
figure('fig_B2_activity_over_time.png', 'Monthly number of documents per stakeholder group.')

heading('B. RQ1: Discussion Topics', 2)
para('BERTopic found **46 topics** and labeled **43.1%** of documents as outliers (Fig. 5). The largest topic holds '
     '8.1% of all documents. Outliers are not discarded noise: they are documents that do not sit in any region '
     'dense enough to form a topic of at least 25 documents, often because they mix several themes (median 56 '
     'words versus 47 for topic documents). Their stakeholder mix (44.3% of educator and 40.0% of student '
     'documents) and mean polarity (−0.15 versus −0.16) resemble those of topic documents, so they do not '
     'appear to be a biased subset. Topic shares, however, describe only the 57% of documents that were assigned.')
figure('fig_D1_topic_frequency.png',
       'Size of the fifteen largest topics, labeled by interpreted name. Outliers (−1) are shown in grey.')
table('Interpreted Names of Key Topics', ['ID', 'Interpreted name', 'Docs', 'H3'], [
    ('section', 'Chatbot and tool use'),
    ['0', 'Using ChatGPT (general)', '721', '–'],
    ['2', 'What LLMs can and cannot do', '461', '–'],
    ['10', 'Free AI subscriptions for students', '104', 'T'],
    ['11', 'Studying with GPT', '92', 'T'],
    ['14', 'Lesson planning with AI', '82', 'T'],
    ['17', 'AI tools for study and teaching', '78', 'T'],
    ['30, 41', 'ChatGPT with Google Docs; prompt engineering', '67', 'T'],
    ('section', 'Academic integrity'),
    ['6', 'Suspected AI plagiarism', '133', 'I'],
    ['13, 22', 'AI cheating and learning; cheating accusations', '150', 'I'],
    ['23', 'Em dashes as an AI marker', '63', 'I'],
    ['24, 45', 'AI detectors (Turnitin); exam proctoring', '86', 'I'],
    ('section', 'Writing, assessment and careers'),
    ['7, 9', 'Teaching essay writing; AI and own writing', '223', '–'],
    ['8', 'Grading policy and exams', '111', '–'],
    ['3', 'AI’s role in schooling', '388', '–'],
    ['12, 15', 'Value of a degree; academic job satisfaction', '167', '–'],
], [0.45, 2.15, 0.4, 0.4], note='H3 column: I = integrity group, T = tool-use group used in the direct test, – = not used.')
para('Academic integrity is the clearest theme (Table III). Six topics deal with plagiarism, cheating, AI '
     'detectors, exam proctoring and even punctuation: one topic discusses whether em dashes reveal AI-written text. '
     'Other themes concern tool use, writing and assessment, and careers. Some topics are general (Topic 1) or '
     'reflect forum structure (Topic 4), and Topic 26 (56 documents) is mixed English–Tagalog text that '
     'passed the language filter.')

heading('C. RQ2: Differences Between Educators and Students', 2)
para('Topic distributions differed between educators and students (χ²(45, N = 5,025) = 778.61, '
     '**V = 0.394**). Fig. 6 shows which topics drove the difference. Educators were over-represented in AI’s '
     'role in schooling (Topic 3: 9.2% of educator documents vs. 4.1% of student documents), essay writing, online '
     'classes, degrees and job satisfaction. Students were over-represented in general ChatGPT use (Topic 0: 18.9% '
     'vs. 12.3%), board exam preparation, free AI subscriptions and AI in medicine.')
para('Part of this difference reflects communities rather than roles. Several student-leaning topics come mainly '
     'from one or two subreddits, such as r/PAstudent and r/WGU for board exams or r/LawStudentsPH for Topic 26. '
     'Without r/Professors, V remained 0.388, so the result does not depend on the largest community. H1 is '
     'supported, but because labels derive from subreddits, role and community cannot be fully separated.')
figure('fig_D3_topic_residuals.png',
       'Adjusted standardized residuals for the fifteen topics that differ most between groups. Red: more '
       'documents than expected under independence; blue: fewer.')

heading('D. RQ3: Sentiment', 2)
para('The model classified 44.5% of documents as neutral, 38.2% as negative and 17.4% as positive; mean polarity '
     'was −0.16. Educators were slightly more negative than students (38.9% vs. 36.2% negative; Fig. 7), but '
     'the effect is negligible (χ²(2, N = 8,815) = 17.68, **V = 0.045**; Kruskal–Wallis H = 14.49) '
     'and fell to V = 0.019 without r/Professors. H2 is not supported in any practical sense.')
figure('fig_D4_sentiment_by_group.png', 'Sentiment mix within each stakeholder group (row percentages).')
para('Sentiment varied more across topics (V = 0.288 across all topics; Fig. 8). The direct test of H3 compared '
     '432 documents in integrity topics with 423 in tool-use topics. Integrity topics had a mean polarity of '
     '−0.39 and were negative in 52.1% of cases; tool-use topics had +0.21 and 18.7%. The difference is large '
     '(Mann–Whitney p < .001, **r = 0.60**; label distribution V = 0.46). H3 is supported, with two '
     'caveats: the topic groups were defined after the topics were known, and the model over-predicts negative '
     'labels (Section IV-E), so the size of the difference may be overstated.')
figure('fig_D5_sentiment_by_topic.png',
       'Mean polarity, P(positive) − P(negative), for the fifteen largest topics with 95% confidence '
       'intervals. Dashed line: corpus mean.')

heading('E. Validation', 2)
para('The UMAP map (Fig. 9) shows that the large topics occupy separate regions, while outliers form a diffuse '
     'cloud between them. Related topics, such as the two writing topics, lie next to each other.')
figure('fig_E1_umap_topic_map.png',
       'Two-dimensional UMAP map of all documents, colored by the ten largest topics. Grey points are outliers '
       'or smaller topics.')
para('The sensitivity check (Fig. 10) reproduced the main model at min_cluster_size 25 (46 topics, 43% outliers), '
     'and 15 gave 71 topics with 46% outliers. At 50, only five clusters remained and one held 92.4% of all '
     'documents; at 100, two remained. HDBSCAN selects the most stable clusters among those large enough: when '
     'small clusters are not allowed, the single dense region formed by a one-subject corpus becomes the most '
     'stable choice. This explains the first run, in which 98% of documents formed one topic. Larger settings '
     'therefore trade outliers for one uninformative cluster, and 25 was kept as the setting that produced '
     'distinct topics without a dominant one. min_samples was not varied, so the check covers one parameter only.')
full_width_figure('fig_E2_topic_sensitivity.png',
                  'Sensitivity of the topic model to min_cluster_size (min_topic_size) with all other settings '
                  'fixed: number of topics, outlier share and topic diversity. Dashed line: setting used.')
para('The median confidence of the sentiment model was 0.70, and 7% of predictions were below 0.5 (Fig. 11). '
     'Neutral predictions were the least certain.')
figure('fig_E3_sentiment_confidence.png',
       'Confidence of the sentiment model (probability of the predicted label) by predicted label.')
para('Against the manual labels, the model reached an accuracy of **0.70** (macro-F1 0.70, **κ = 0.55**, '
     'moderate agreement); reweighted to the corpus, accuracy was 0.69 (Table IV). Errors were not symmetric. All '
     'ten documents judged negative by the annotator were also negative for the model, but only half of the '
     'model’s negative predictions were negative for the annotator: the other half were critical yet calm '
     'arguments or advice, judged neutral. Disagreements had lower model confidence (median 0.62 vs. 0.79). The '
     'share of negative documents reported above is therefore an upper bound, while the comparison between '
     'educators and students is less affected because both groups are scored by the same model.')
table('Sentiment Model Versus Manual Labels (n = 60)', ['Manual / model', 'Negative', 'Neutral', 'Positive'], [
    ['Negative', '10', '0', '0'],
    ['Neutral', '8', '16', '4'],
    ['Positive', '2', '4', '16'],
    ['Precision', '0.50', '0.80', '0.80'],
], [1.0, 0.75, 0.75, 0.75])
table('Summary of Research Outcomes', ['Item', 'Outcome', 'Evidence'], [
    ['RQ1', 'Answered', '46 topics; integrity is the clearest theme'],
    ['H1', 'Supported', 'V = 0.394 (0.388 without r/Professors)'],
    ['H2', 'Not supported', 'V = 0.045, negligible'],
    ['H3', 'Supported', 'r = 0.60; post hoc groups; negative over-predicted'],
], [0.5, 0.95, 1.95])

# ---------------------------------------------------------------- V
heading('V. Discussion')
heading('A. Interpretation', 2)
para('Educators discuss GenAI mainly through teaching and assessment: essays, grading and online classes. Students '
     'discuss it more as a study aid and a product, asking which model or free plan to use. This is consistent '
     f'with the view that social groups give the same technology different meanings {C("scot")}, although the '
     'community confound limits this conclusion.')
para('The most negative topics concern integrity and assessment rather than the technology itself, while '
     f'discussions of specific tools are positive. This fits the Technology Acceptance Model {C("tam")}: when a tool '
     'is judged by its usefulness, sentiment is positive; when the discussion turns to what it does to assessment, '
     'it is negative. The em-dash and detector topics show how detection concerns reach even writing style, in line '
     f'with evidence that detectors are unreliable {C("detect")}. That the two groups hardly differ in sentiment '
     'suggests that negativity depends more on what is discussed than on who is speaking.')
heading('B. Methodological Lessons', 2)
para('The first run failed in three ways. No stop-word list reached c-TF-IDF, so topics were described by '
     '“the” and “and.” The model returned the labels “negative,” “neutral” '
     'and “positive,” but the code expected “LABEL_0” to “LABEL_2,” so every '
     'document became neutral. The clustering settings produced one giant cluster. In all three cases the program '
     'finished without an error. The corrected pipeline adds explicit settings, a test that more than one '
     'sentiment label exists, and the sensitivity analysis.')
heading('C. Limitations', 2)
bullet('Representation: Reddit users are not the general population, r/Professors supplies 35% of the corpus and '
       'parents are almost absent.')
bullet('Independence: documents are nested in threads and subreddits, so p-values are too optimistic; '
       'conclusions rest on effect sizes.')
bullet('Labels: stakeholder labels come from subreddits, so community and role are confounded.')
bullet('Coverage: 43.1% of documents belong to no topic.')
bullet('Sentiment: the model was trained on tweets and over-predicts negative labels; it was checked on only 60 '
       'documents labeled by one annotator.')
bullet('Preprocessing: mixed English–Tagalog text passed the language rule, and Markdown link text was '
       'removed from 3.6% of texts.')
bullet('Design: activity is concentrated in mid-2025, and all results are associations, not causes.')

# ---------------------------------------------------------------- VI
heading('VI. Conclusion')
para('This study analyzed 8,881 Reddit documents about GenAI in education with BERTopic and transformer-based '
     'sentiment analysis. It found 46 interpretable topics, with academic integrity as the clearest theme. Educators '
     'and students discussed different topics, partly because they post in different communities, but expressed '
     'nearly the same model-estimated sentiment (κ = 0.55 '
     'against manual labels). Sentiment depended mainly on the topic: integrity topics were far '
     'more negative than topics about using AI tools. On a single-subject corpus, BERTopic results depend strongly '
     'on the minimum cluster size, so this setting must be checked rather than assumed. Future work should validate '
     'sentiment on a larger sample coded by two annotators, model thread structure, and separate role from '
     'community.')

# ---------------------------------------------------------------- References
heading('References')
for key in ORDER:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.space_after = Pt(1)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(f'[{NUM[key]}]\t{REFS[key]}'); r.font.size = Pt(8)

set_columns(doc.add_section(WD_SECTION.CONTINUOUS), 1)  # balances the reference columns
doc.save(OUT)

# ================================================================ checks
body, in_refs = [], False
for p in doc.paragraphs:
    t = p.text.strip()
    if p.style.name == 'Heading 1' and t == 'References': in_refs = True
    if in_refs or not t or t.startswith('Fig. ') or t.startswith('TABLE'): continue
    body.append(t)
print('words (main text incl. abstract, excl. refs/captions/tables):', sum(len(t.split()) for t in body))
assert USED == ORDER, f'reference order != first use:\n{USED}\n{ORDER}'
print('references:', len(ORDER), 'all cited in order of first use')
print('bold runs in body:', sum(1 for p in doc.paragraphs for r in p.runs if r.bold and p.style.name == 'Normal'))
print('saved', OUT)
