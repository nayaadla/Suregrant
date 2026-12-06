# Data

## Source

Tweets come from the **arHateDetector** dataset (Arabic tweets labeled for hate speech, collected 2019–2023), shared by Dr. Zaher Al Aghbari's group at the University of Sharjah.

**Download it from the authors' repository: https://github.com/ramzi-kh/arHateDetector** (see its `Datasets/` folder). The tweets themselves are not copied here. To run step 1, save the dataset as `data/raw/arHateDataset.csv`.

If you use the dataset, please cite:

> Khezzar, R., Moursi, A., & Al Aghbari, Z. (2023). arHateDetector: Detection of hate speech from standard and dialectal Arabic tweets. *Discover Internet of Things, 3*, 1. https://doi.org/10.1007/s43926-023-00030-9

## How the counts were built

1. Offensive tweets were identified with region-specific and offensiveness-specific Arabic keyword lists.
2. Each tweet was assigned to one of seven sub-regions, grouped by cultural and linguistic similarity:
   Egypt and Sudan · Kuwait and Iraq · Palestine and Jordan · Qatar and Bahrain · Syria and Lebanon · Tunisia, Morocco, Algeria, and Libya · Yemen, UAE, Saudi Arabia, Oman
3. Each tweet was given one of three offensiveness levels: Least, Moderately, or Most Offensive.
4. Tweets were then counted for each sub-region × offensiveness level pair (1,218 offensive tweets in total).

## Expected file

The model reads `offensiveness_frequency_table.csv` from this folder, with 21 rows and these columns:

| Sub-Region | Offensiveness Level | Tweet Count |
|---|---|---|
| Egypt and Sudan | Least Offensive | … |
| … | … | … |
