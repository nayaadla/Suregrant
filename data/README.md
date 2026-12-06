# Data

## Source

Tweets come from the **arHateDetector** dataset (Arabic tweets labeled for hate speech, collected 2019–2023), shared by the University of Sharjah (Dr. Zaher Al Aghbari, Department of Computer Science). The raw tweets are not included in this repository; contact the dataset authors for access.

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
