# Data

## Source

Tweets come from the **arHateDetector** dataset (Arabic tweets labeled for hate speech, collected 2019–2023), shared by Dr. Zaher Al Aghbari's group at the University of Sharjah.

**Download it from the authors' repository: https://github.com/ramzi-kh/arHateDetector** (see its `Datasets/` folder). The tweets themselves are not copied here. To run step 1, save the dataset as `data/raw/arHateDataset.csv`.

If you use the dataset, please cite:

> Khezzar, R., Moursi, A., & Al Aghbari, Z. (2023). arHateDetector: Detection of hate speech from standard and dialectal Arabic tweets. *Discover Internet of Things, 3*, 1. https://doi.org/10.1007/s43926-023-00030-9

## How the counts were built

1. Emojis were removed from each tweet.
2. Each tweet was checked against Arabic keyword lists for 7 sub-regions (city names, landmarks, cultural terms), 3 offensiveness levels (Least, Moderately, Most Offensive), and 3 hate speech types (social, political, religious).
3. A match was counted when a tweet contained both a region keyword and an offensiveness (or type) keyword. Matching used substrings, and one tweet can be counted more than once, so these are counts of **keyword matches**, not tweets. The dataset's own hate/normal labels were not used.

See the main README for how these choices shape the results.

## Files

| File | What it is |
|---|---|
| `offensiveness_frequency_table.csv` | Matches for each of the 7 sub-regions × 3 offensiveness levels (21 rows). This is the input to the Bayesian model. |
| `hate_speech_type_by_region.csv` | Matches for 3 regions (Gulf, Levant, North Africa) × 3 hate speech types. |

The sub-region counts sum to 1,207 (the poster reports 1,218).
