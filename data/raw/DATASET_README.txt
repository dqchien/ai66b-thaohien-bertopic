Dataset Title: Reddit discussions on generative AI in education dataset
DOI: 10.17632/z6794ft3fs.1


Dataset Description
This repository contains datasets supporting the article “Stakeholder perspectives on generative AI in education: A dataset of Reddit posts and comments (2022–2025).” The data consist of Reddit posts and comments discussing generative artificial intelligence (GenAI) in educational settings, collected from 320 education-related subreddits between 01 September 2022 and 31 October 2025. All entries include metadata and have been anonymized in accordance with Reddit’s Terms of Service. The dataset is suitable for research on public discourse, stakeholder perspectives, sentiment, and topic trends relating to generative AI in education.



File List and Description

1. Unfiltered dataset (Data 1.xlsx)
Contains all posts and comments retrieved based on GenAI-related keywords from the 320 education-related subreddits. This version has not been manually filtered or labeled.
Corresponds to Tables 1 in the article
A machine-friendly CSV version (Data 1.csv) is also provided. The CSV file is a direct export of the XLSX file and contains identical data; the XLSX file is the authoritative version.

2. Filtered and labeled dataset (Data 2.xlsx)
Contains a manually validated subset of the unfiltered dataset, including only items referencing both GenAI and educational contexts. Each item is labeled with a stakeholder group (students, educators, or parents).
Corresponds to Tables 1 and 2 in the article
A machine-friendly CSV version (Data 2.csv) is also provided. The CSV file is a direct export of the XLSX file and contains identical data; the XLSX file is the authoritative version.

3. Supplementary file (Subreddits.csv)
Lists all education-related subreddits used for data collection with stakeholder categorization.



Data Structure
Each row represents a single Reddit item (post or comment). Variables include unique identifiers, content type, subreddit name, text content, creation timestamp (UTC), engagement metrics, and stakeholder group labels (Data 2 only). Example records are included directly in the spreadsheet files.

Column structure and ordering: While Data 1 (Unfiltered and Unlabeled) and Data 2 (Filtered and Labeled) contain largely overlapping variables, the column order in Data 2 has been reorganized to improve logical grouping and ease of use. The variable definitions and structure presented in Table 1 of the associated article reflect the column order of Data 2. Aside from this reordering and the addition of the stakeholder_group variable, no variables were modified or removed.



Data Collection and Processing
Data were collected using the Reddit API and Python Reddit API Wrapper (PRAW). Duplicate entries were removed. Manual screening was applied to retain only GenAI-related educational content in Data 2. Usernames and other personal identifiers were removed. All timestamps are stored in UTC format.

Data preprocessing and manual validation were conducted using a multi-stage workflow designed to ensure relevance to GenAI in educational contexts while preserving user privacy. Automated steps included keyword-based retrieval using the Reddit API, duplicate removal, and basic text cleaning (e.g., removal of usernames).

Manual validation involved reviewing each retrieved post and comment to confirm that it explicitly referenced a GenAI technology and was situated within an educational context (e.g., teaching, learning, assessment, or educational policy). Items that referenced AI in non-GenAI contexts or lacked a clear educational focus were excluded.

Stakeholder labeling was primarily based on subreddit categorization (students, educators, or parents), supplemented by manual reassignment in rare cases where the content clearly indicated a different stakeholder perspective. These procedures were applied consistently across the dataset to support transparency and replicability.



Data Dictionary (Codebook)
This section provides a structured description of all variables included in the dataset to support transparency and facilitate reuse by secondary users. The variables listed below apply to both datasets unless otherwise specified.

Variables in Data 1 (Unfiltered and Unlabeled Dataset)

Variable name: id
Dataset: Data 1, Data 2
Description: Unique identifier of the Reddit post or comment assigned during data extraction
Data type: String
Permissible values: Alphanumeric string
Example value: k3j9x2

Variable name: post_id
Dataset: Data 1, Data 2
Description: Unique identifier of the parent post to which a comment belongs; identical to id for top-level posts
Data type: String
Permissible values: Alphanumeric string
Example value: ab7f91

Variable name: type
Dataset: Data 1, Data 2
Description: Indicates whether the entry is a Reddit post or a comment
Data type: Categorical
Permissible values: post, comment
Example value: comment

Variable name: specific_subreddit
Dataset: Data 1, Data 2
Description: Name of the subreddit where the post or comment was published
Data type: String
Permissible values: Subreddit names (e.g., r/Teachers, r/Students)
Example value: Teachers

Variable name: title
Dataset: Data 1, Data 2
Description: Title of the Reddit post; empty for comments
Data type: String
Permissible values: Free text or null
Example value: Can ChatGPT be used for grading?

Variable name: text
Dataset: Data 1, Data 2
Description: Main textual content of the Reddit post or comment
Data type: String
Permissible values: Free text
Example value: I’ve started using ChatGPT to draft lesson plans…

Variable name: created_utc
Dataset: Data 1, Data 2
Description: UTC timestamp indicating when the post or comment was created
Data type: Date-time
Permissible values: ISO 8601–compatible UTC timestamp
Example value: 2024-03-15 18:42:10

Variable name: score
Dataset: Data 1, Data 2
Description: Net upvote score of the post or comment at the time of data retrieval
Data type: Integer
Permissible values: Integer (positive, zero, or negative)
Example value: 42

Variable name: num_comments
Dataset: Data 1, Data 2
Description: Total number of comments associated with a post; set to zero for comments
Data type: Integer
Permissible values: Integer ≥ 0
Example value: 128

Additional Variable in Data 2 (Filtered and Labeled Dataset)

Variable name: stakeholder_group
Dataset: Data 2 only
Description: Stakeholder category assigned to each post or comment based on subreddit classification and manual validation
Data type: Categorical
Permissible values: students, educators, parents
Example value: educators



Suggested Uses Examples
This dataset supports:
Analyses of stakeholder perspectives on GenAI in education
Temporal trend analyses across key GenAI developments
Sentiment analysis, emotion classification, topic modeling
Comparative research across stakeholder groups
Benchmarking and explainability work in NLP applied to social media



Ethics Statement
The dataset contains only publicly available social media content. No private data were accessed and no interaction with users occurred. The data do not constitute human subjects research.



Dataset Versioning and Updates
The dataset is released via Mendeley Data under version v1.0 (DOI: 10.17632/z6794ft3fs.1). This version corresponds to the data described in the associated article and is considered stable at the time of publication. If future revisions or extensions of the dataset are made, they will be released as new versions under the same repository with updated version numbers and DOIs, in accordance with Mendeley Data versioning practices. Earlier versions will remain accessible to support reproducibility.



Citation
When using this dataset, please cite the Mendeley Data DOI 10.17632/z6794ft3fs.1 and the associated article.



Contact
For questions regarding the dataset, please contact the corresponding author as listed in the associated article.