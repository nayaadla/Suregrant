# Auditing a Keyword-Based Measure of Arabic Hate Speech

**Regional patterns, Bayesian modeling, and the ethics of automated detection**

**Naya Adla**¹, Noureen Khalil², Tom Vogel¹
¹ Stetson University · ² Augusta University
Stetson Undergraduate Research Experience (SURE)

📄 [Poster](docs/SURE_poster.pdf) · 📝 [Progress report](docs/SURE_progress_report.pdf) · 📓 [Bayesian model notebook](notebooks/bayesian_negative_binomial.ipynb)

> **Content warning:** this project includes offensive and sectarian terms in Arabic and English, used for analysis only.

---

## Overview

Automated tools are increasingly used to find and remove hate speech online, but most of this work is in English, and the design choices behind these tools are rarely examined. Arabic is a hard case. It is spoken across more than twenty countries in many dialects, and labeled data is scarce.

This project started as an effort to map hate speech across the Middle East and North Africa (MENA) on Twitter (now X). I used keyword lists to tag tweets in the arHateDetector corpus (34,107 Arabic tweets) by sub-region, offensiveness level, and type of hate speech, then modeled the counts with a Bayesian negative binomial regression.

While interpreting the results, it became clear that **the method itself needed as much scrutiny as the findings**. The project asks two questions:

1. How are keyword-identified offensive tweets distributed across MENA sub-regions, offensiveness levels, and hate speech types?
2. What do the design choices behind this method reveal about the ethical risks of automated hate speech measurement in Arabic?

## Methods

**Data.** [arHateDetector](https://github.com/ramzi-kh/arHateDetector) (Khezzar, Moursi & Al Aghbari, 2023), which combines seven public Arabic hate speech datasets covering Levantine, Gulf, Saudi, and Algerian dialects. See [`data/README.md`](data/README.md).

**Keyword tagging** ([`src/keyword_categorization_3d.py`](src/keyword_categorization_3d.py)). After removing emojis, each tweet was checked against Arabic keyword lists for:
- **7 sub-regions**, grouped into Gulf, Levant, and North Africa by dialect and culture (city names, landmarks, and cultural terms)
- **3 offensiveness levels**: Least, Moderately, and Most Offensive
- **3 hate speech types**: social, political, and religious

A tweet was counted when it contained both a region keyword and an offensiveness (or type) keyword. This gave 1,218 matches by sub-region × offensiveness and 401 by region × type. These are counts of keyword matches, not individual tweets.

**Bayesian model** ([notebook](notebooks/bayesian_negative_binomial.ipynb) · [script](src/bayesian_nb_model.py)). The counts were overdispersed (variance much larger than the mean), so I used a negative binomial model instead of Poisson:

```
Y_ij ~ NegativeBinomial(μ_ij, α)
log(μ_ij) = β₀ + β_subregion(i) + γ_offensiveness(j)

β₀, β, γ ~ Normal(0, 5)      α ~ Gamma(2, 1)
```

It was fit in PyMC with MCMC (2 chains × 2,000 draws, target acceptance 0.95) and checked with R-hat, effective sample size, trace plots, and a posterior predictive check. With only 21 cells, an interaction model would have had more parameters than data points, so the model is additive. As a cross-check, I also fit a standard (frequentist) negative binomial GLM.

## Results

### Keyword matches

| By sub-region and offensiveness level (1,218 matches) | By region and hate speech type (401 matches) |
|---|---|
| ![](figures/matches_by_subregion_3d.png) | ![](figures/type_by_region_3d.png) |

- **Least Offensive matches outnumbered the other levels in every sub-region.** The largest single count was Least Offensive in Tunisia, Morocco, Algeria, and Libya (268).
- **Hate speech type by region:** political terms made up most Gulf matches (71%), religious terms most Levant matches (57%), and religious terms the largest share in North Africa (49%). Social terms were a small share everywhere (14–18%). Counts: [`data/hate_speech_type_by_region.csv`](data/hate_speech_type_by_region.csv).

### Bayesian model

| Posterior predictive check | Predicted matches by sub-region and level |
|---|---|
| ![](figures/posterior_predictive_check.png) | ![](figures/predicted_counts_heatmap.png) |

- The model reproduced the observed counts reasonably well. The biggest gap was at the top: the largest count (268) was predicted at about 202.
- It estimated the most matches for Tunisia, Morocco, Algeria, and Libya (≈340 total) and the fewest for Qatar and Bahrain (≈17).
- Because the model has no interaction term, the mix of offensiveness levels is the same in every sub-region (about 3.5 Least Offensive matches per Most Offensive match). So it shows differences in **volume**, not in intensity.

### Cross-check

The frequentist model ([`results/frequentist_nb_glm.csv`](results/frequentist_nb_glm.csv)) agreed on three points: Kuwait and Iraq had more matches than Egypt and Sudan (β = 1.26, p = .014), Qatar and Bahrain had fewer (β = −1.59, p = .004), and Most Offensive matches were less frequent than Least Offensive (β = −1.34, p = .015). It did **not** find North Africa different from the reference group (p = .860).

**The most robust finding is that less offensive language was consistently more common than more offensive language. The regional ranking was not robust across models.**

## What the method actually measures

Looking closely at the keyword lists showed that many of the patterns above come from the tool, not from the people writing the tweets:

1. **Identity words treated as offensive.** The Least Offensive list included سوري (Syrian), لاجئ (refugee), and عرب (Arabs). Because matching used substrings, سوري also matched سوريا (Syria) and عرب matched العربية (Arabic). A tweet that simply mentioned Syria or refugees could be counted as offensive.
2. **Place names that are automatically offensive.** الخليج العربي (the Arabian Gulf) contains عرب, الشعبي (popular, folk) contains شعب, and الأشرفية (Achrafieh, in Beirut) contains شرف. Every tweet mentioning these places was counted as offensive.
3. **Unequal treatment of religious groups.** The religious list flagged شيعي (Shia) and نصراني (Christian) but not the matching terms for Sunni Muslims or Jews, so neutral mentions of minority groups counted as hate speech.
4. **Political speech treated as hate speech.** Words like المقاومة (resistance), الاحتلال (occupation), and معارضة (opposition) are central to ordinary political debate in the region. The 71% political share in the Gulf may reflect political discussion, not political hatred.
5. **"Region" means topic, not location.** Keywords show what a tweet is about, not where its author lives. Some are ambiguous: عمان can mean Amman or Oman, and طرابلس is a city in both Libya and Lebanon.

These are not minor technical errors. A tool built this way would flag speech about refugees, religious minorities, and political opposition, which are the people hate speech moderation is supposed to protect. Better practice would be to use human-labeled data, match whole words, separate identity terms from slurs, try context-aware Arabic models (e.g., AraBERT, MARBERT), and measure whether errors fall more heavily on particular groups.

## Limitations

- The dataset's human hate/normal labels were not used, so many matches may come from tweets annotators judged normal.
- Counts are keyword matches; one tweet can be counted more than once.
- With 21 observations and no interaction term, model estimates are uncertain.
- The North African data comes almost entirely from an Algerian COVID-19 dataset (about 27% of the corpus).

## Repository structure

```
├── data/
│   ├── README.md                          # dataset source, citation, how counts were built
│   ├── offensiveness_frequency_table.csv  # 21 counts used by the Bayesian model
│   └── hate_speech_type_by_region.csv     # region × type counts
├── docs/
│   ├── SURE_poster.pdf
│   └── SURE_progress_report.pdf
├── figures/                               # 3D count charts and model figures
├── notebooks/
│   └── bayesian_negative_binomial.ipynb   # full Bayesian analysis with outputs
├── results/
│   ├── predicted_tweet_counts_all_scenarios.csv
│   └── frequentist_nb_glm.csv
├── src/
│   ├── keyword_categorization_3d.py       # keyword tagging + 3D bar chart
│   └── bayesian_nb_model.py               # Bayesian model as a script
└── requirements.txt
```

## Running it

```bash
pip install -r requirements.txt

# Bayesian model (uses data/offensiveness_frequency_table.csv)
python src/bayesian_nb_model.py

# Keyword tagging: download the dataset from https://github.com/ramzi-kh/arHateDetector
# and save it as data/raw/arHateDataset.csv
python src/keyword_categorization_3d.py
```

## Acknowledgements

Stetson Undergraduate Research Experience (SURE) · Department of Mathematics and Computer Science, Stetson University · Dr. Zaher Al Aghbari and the University of Sharjah, for the arHateDetector dataset.

## References

- Khezzar, R., Moursi, A., & Al Aghbari, Z. (2023). arHateDetector: Detection of hate speech from standard and dialectal Arabic tweets. *Discover Internet of Things, 3*, 1. https://doi.org/10.1007/s43926-023-00030-9
- Abril-Pla, O., et al. (2023). PyMC: A modern, and comprehensive probabilistic programming framework in Python. *PeerJ Computer Science, 9*, e1516.
- BSR. (2022). *Human rights due diligence of Meta's impacts in Israel and Palestine in May 2021.* Business for Social Responsibility.
- Davidson, T., Bhattacharya, D., & Weber, I. (2019). Racial bias in hate speech and abusive language detection datasets. *Proceedings of the Third Workshop on Abusive Language Online.*
- Dixon, L., Li, J., Sorensen, J., Thain, N., & Vasserman, L. (2018). Measuring and mitigating unintended bias in text classification. *Proceedings of the 2018 AAAI/ACM Conference on AI, Ethics, and Society.*
- Mulki, H., Haddad, H., Bechikh Ali, C., & Alshabani, H. (2019). L-HSAB: A Levantine Twitter dataset for hate speech and abusive language. *Proceedings of the Third Workshop on Abusive Language Online.*
- Sap, M., Card, D., Gabriel, S., Choi, Y., & Smith, N. A. (2019). The risk of racial bias in hate speech detection. *Proceedings of the 57th Annual Meeting of the ACL.*
