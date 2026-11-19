# Personalized TED Talks Recommendation System Using Machine Learning

## Milestone 1: Data Collection, Exploratory Data Analysis and Preprocessing

### 1. Dataset Overview

The project uses the Idiap TED Dataset (10 September 2012 version).

- Total TED talks: 1,203
- Total users: 12,605
- Talk dataset fields: 14
- User dataset fields: 2
- Unique speakers: 1,006
- Unique TED events: 132

### 2. Data Exploration

The TED talk dataset was examined to understand its structure, fields, missing values and duplicate records.

Key findings:

- No missing values were reported in the original talk dataset.
- No duplicate talk IDs were identified.
- No duplicate talk titles were identified.
- The dataset contains titles, descriptions, transcripts, tags, speakers, event information and view counts.

### 3. User Data Analysis

The user dataset contains 12,605 users.

- Total favourite records: 134,533
- Users with favourites: 12,403
- Users without favourites: 202
- Average favourites per user: approximately 10.67
- Median favourites per user: 4
- Maximum favourites for one user: 575

### 4. User-Item Interaction Matrix

A user-item interaction matrix was created using user favourites.

| Metric | Result |
|---|---:|
| Matrix shape | 12,605 × 1,203 |
| Recorded interactions | 129,633 |
| Data type | int8 |
| Sparsity | 99.15% |

A value of 1 represents a recorded favourite. A value of 0 means no favourite was recorded; it does not necessarily indicate dislike.

Generated files:

- `data/processed/user_talk_interactions.csv`
- `data/processed/user_item_matrix.npz`
- `data/processed/user_index_mapping.csv`
- `data/processed/talk_index_mapping.csv`

### 5. Text Preprocessing

The following text preprocessing operations were performed:

1. Converted text into lowercase.
2. Removed URLs.
3. Removed punctuation and special characters.
4. Tokenized the text.
5. Removed English stopwords.
6. Removed single-character tokens.
7. Processed titles, descriptions, tags and transcripts.
8. Replaced missing cleaned tags with empty strings.

Validation results:

| Column | Missing values |
|---|---:|
| Clean title | 0 |
| Clean description | 0 |
| Clean tags | 0 |
| Clean transcript | 0 |

There are 12 talks with empty cleaned tags. These records were retained.

Output: `data/processed/ted_talks_cleaned.csv`

### 6. Transcript Length Analysis

Word counts were calculated from cleaned transcripts.

| Statistic | Result |
|---|---:|
| Number of talks | 1,203 |
| Mean word count | 1,020.75 |
| Median word count | 1,088 |
| Minimum | 3 |
| Maximum | 2,864 |

The transcript length distribution shows variation in the amount of textual content available across TED talks.

### 7. Speaker and Event Analysis

The dataset contains:

- 1,006 unique speakers.
- 132 unique TED events.

Most frequently represented speakers:

- Hans Rosling: 9 talks
- Jacqueline Novogratz: 5 talks
- Rives: 5 talks

TED2009 is the most frequently represented event, with 80 talks.

### 8. Views Analysis

The views field was converted from its original string-list representation into numeric values.

| Statistic | Result |
|---|---:|
| Count | 1,203 |
| Mean | 589,213 |
| Median | 379,674 |
| Minimum | 21,025 |
| Maximum | 12,056,700 |

These are historical view counts from the September 2012 dataset snapshot, not current TED view counts.

### 9. Date Analysis

Publication dates range from June 2006 to September 2012.

Film dates range from February 1984 to July 2012.

Key findings:

- Highest publication count: 2011, with 238 talks.
- Highest film-year count: 2010, with 251 talks.
- Two records have unavailable film dates represented by a bullet placeholder in the original data.
- Both records were retained; their film dates were treated as missing.

### 10. Generated Visualizations

The following visualizations were generated and saved in the `reports/` directory:

1. `top_15_ted_tags.png`
2. `top_10_viewed_talks.png`
3. `talk_length_distribution.png`
4. `top_10_speakers.png`
5. `top_10_ted_events.png`
6. `talks_by_publication_year.png`
7. `talks_by_film_year.png`

### 11. Conclusion

The initial data collection, exploratory data analysis and text preprocessing activities were completed on the 1,203-talk dataset.

The user-item interaction matrix was also prepared using the available favourite records. The cleaned dataset and visualizations provide a foundation for the next development phase.

### 12. Next Phase

Milestone 2 will focus on:

- Text feature extraction using TF-IDF or embeddings.
- Feature engineering.
- Recommendation engine development.
- Using available user-item interactions where appropriate.

**Licensing checkpoint:** Confirm the required authorization for machine-learning use of TED content before training models on that content.