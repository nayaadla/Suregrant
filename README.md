# Hate Speech on Arabic Twitter Across the MENA Region: A Bayesian Approach

**Naya Adla**¹, Noureen Khalil², Tom Vogel¹
¹ Stetson University · ² Augusta University

Stetson Undergraduate Research Experience (SURE)

---

## Overview

Arabic speakers are the fourth-largest language group on social media, yet very little hate speech research covers Arabic. The language's many dialects make standard NLP tools less reliable, and labeled data is scarce.

This project looks at how offensive content on X (Twitter) differs across seven sub-regions of the Middle East and North Africa (MENA). Using the arHateDetector dataset, we identified 1,218 offensive tweets with region- and severity-specific Arabic keywords, then fit a **Bayesian Negative Binomial regression** to model tweet counts by sub-region and offensiveness level.

📄 [Poster](docs/SURE_poster.pdf) · 📝 [Progress report](docs/SURE_progress_report.pdf) · 📓 [Notebook](notebooks/bayesian_negative_binomial.ipynb)

## Methods

**Data.** [arHateDetector](https://github.com/ramzi-kh/arHateDetector) (Khezzar, Moursi & Al Aghbari, 2023; University of Sharjah), Arabic tweets from 2019–2023. Tweets were tagged with:
- **Sub-region** (7 groups based on cultural and linguistic similarity): Egypt & Sudan, Kuwait & Iraq, Palestine & Jordan, Qatar & Bahrain, Syria & Lebanon, Tunisia/Morocco/Algeria/Libya, and Yemen/UAE/Saudi Arabia/Oman
- **Offensiveness level** (3): Least, Moderately, and Most Offensive
- **Hate speech type** (for a subset of 401 tweets): social, political, religious

**Step 1 – Keyword categorization and 3D visualization** ([`src/keyword_categorization_3d.py`](src/keyword_categorization_3d.py)). Emojis are stripped, then each tweet is matched against Arabic keyword lists for region, offensiveness level (e.g. يلعن, خنزير for most offensive; حيوان, لقيط for moderately; تيس, نعل for least), and hate speech type. The counts are shown in a 3D bar chart by region, offensiveness, and type.

**Step 2 – Bayesian model** ([`notebooks/bayesian_negative_binomial.ipynb`](notebooks/bayesian_negative_binomial.ipynb)). Tweet counts were overdispersed (variance much larger than the mean), so a Negative Binomial likelihood was used instead of Poisson:

```
log(λ) = β₀ + β_subregion + β_offensiveness
TweetCount ~ NegativeBinomial(λ, α)

β ~ Normal(0, 5)     α ~ Gamma(2, 1)
```

The model was fit in PyMC with MCMC (2 chains × 2,000 draws, target_accept = 0.95). A first version included sub-region × offensiveness interaction terms; with only 21 cells, none of them were credibly different from zero and they made the estimates much noisier, so the final model uses main effects only.

**Validation.** Convergence was checked with R-hat (≈ 1.0), effective sample size, and trace plots. Posterior predictive checks compared simulated counts to the observed counts.

## Results

<p align="center">
  <img src="figures/predicted_counts_heatmap.png" width="80%">
</p>

- **Tunisia, Morocco, Algeria, and Libya** had the highest predicted offensive tweet counts; **Qatar and Bahrain** had the fewest.
- Across every sub-region, the least offensive category was the most common, and predicted counts fell as severity increased.
- Political hate speech was most common in North Africa, while religious hate speech was most common in the Gulf.
- The posterior predictive check shows the model reproduces the observed counts well.

| Posterior predictive check | Total predicted counts by sub-region |
|---|---|
| ![](figures/posterior_predictive_check.png) | ![](figures/predicted_counts_by_subregion.png) |

Full predictions are in [`results/predicted_tweet_counts_all_scenarios.csv`](results/predicted_tweet_counts_all_scenarios.csv).

## Limitations and next steps

- **Time period.** The data covers 2019–2023 and is heavily shaped by COVID-19 discussion.
- **Keyword filtering** misses many offensive tweets and can't read context. Transformer models trained on Arabic (e.g., AraBERT, MARBERT) would be a natural next step.
- **Hierarchical model.** Pooling information across neighboring sub-regions could give more stable estimates for regions with few tweets.

## Repository structure

```
├── data/
│   └── README.md                 # dataset source and expected input format
├── docs/
│   ├── SURE_poster.pdf
│   └── SURE_progress_report.pdf
├── figures/                      # figures produced by the model
├── notebooks/
│   └── bayesian_negative_binomial.ipynb   # full analysis with outputs
├── results/
│   └── predicted_tweet_counts_all_scenarios.csv
├── src/
│   ├── keyword_categorization_3d.py   # step 1: keyword tagging + 3D bar chart
│   └── bayesian_nb_model.py           # step 2: the notebook's model as a script
└── requirements.txt
```

## Running it

```bash
pip install -r requirements.txt
# Step 1: download the dataset from https://github.com/ramzi-kh/arHateDetector
# and save it as data/raw/arHateDataset.csv
python src/keyword_categorization_3d.py
# Step 2 needs data/offensiveness_frequency_table.csv (see data/README.md)
python src/bayesian_nb_model.py
```

## Acknowledgements

Stetson Undergraduate Research Experience (SURE) · Department of Mathematics and Computer Science, Stetson University · University of Sharjah, for the arHateDetector dataset.

## References

- Khezzar, R., Moursi, A., & Al Aghbari, Z. (2023). arHateDetector: Detection of hate speech from standard and dialectal Arabic tweets. *Discover Internet of Things, 3*, 1. https://doi.org/10.1007/s43926-023-00030-9
- Abdelminaam, D. S., Neggaz, N., Gomaa, I. A., Ismail, F. H., & Elsawy, A. A. (2021). ArabicDialects: An efficient framework for Arabic dialects opinion mining on Twitter using optimized deep neural networks. *IEEE Access, 9*, 97079–97099.
- Everson, M., Gundlach, E., & Miller, J. (2013). Social media and the introductory statistics course. *Computers in Human Behavior, 29*(5).
- Mulki, H., Haddad, H., Bechikh Ali, C., & Alshabani, H. (2019). L-HSAB: A Levantine Twitter dataset for hate speech and abusive language. *Proceedings of the Third Workshop on Abusive Language Online.*
