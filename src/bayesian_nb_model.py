"""
Bayesian Negative Binomial model of offensive Arabic tweet counts
across seven MENA sub-regions and three offensiveness levels.

Usage (from the repository root):
    python src/bayesian_nb_model.py

Reads:  data/offensiveness_frequency_table.csv
Writes: results/posterior_summary.csv
        results/predicted_tweet_counts_all_scenarios.csv
        figures/*.png
"""

from pathlib import Path

import arviz as az
import matplotlib.pyplot as plt
import pandas as pd
import pymc as pm
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "offensiveness_frequency_table.csv"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"


def load_data(path=DATA):
    df = pd.read_csv(path)
    df["Sub-Region_Code"] = df["Sub-Region"].astype("category").cat.codes
    df["Offensiveness_Code"] = df["Offensiveness Level"].astype("category").cat.codes
    sub_regions = dict(enumerate(df["Sub-Region"].astype("category").cat.categories))
    levels = dict(enumerate(df["Offensiveness Level"].astype("category").cat.categories))
    return df, sub_regions, levels


def build_model(df, n_sub_regions, n_levels):
    with pm.Model() as model:
        sub_region_data = pm.Data("Sub-Region_Code", df["Sub-Region_Code"])
        offensiveness_data = pm.Data("Offensiveness_Code", df["Offensiveness_Code"])

        intercept = pm.Normal("Intercept", mu=0, sigma=5)
        sub_region_coeff = pm.Normal("SubRegion_Coeff", mu=0, sigma=5, shape=n_sub_regions)
        offensiveness_coeff = pm.Normal("Offensiveness_Coeff", mu=0, sigma=5, shape=n_levels)

        lambda_ = pm.math.exp(
            intercept
            + sub_region_coeff[sub_region_data]
            + offensiveness_coeff[offensiveness_data]
        )

        alpha = pm.Gamma("alpha", alpha=2, beta=1)
        pm.NegativeBinomial(
            "Tweet_Count", mu=lambda_, alpha=alpha,
            observed=df["Tweet Count"], shape=sub_region_data.shape,
        )
    return model


def posterior_predictive_plot(model, trace, df):
    with model:
        ppc = pm.sample_posterior_predictive(trace, random_seed=42)
    predicted = ppc.posterior_predictive["Tweet_Count"].mean(dim=["chain", "draw"]).values
    observed = df["Tweet Count"].values

    plt.figure(figsize=(8, 6))
    plt.scatter(observed, predicted, alpha=0.5, label="Predicted vs Observed")
    lims = [observed.min(), observed.max()]
    plt.plot(lims, lims, color="red", linestyle="--", label="Ideal Prediction (y=x)")
    plt.xlabel("Observed Tweet Counts")
    plt.ylabel("Predicted Tweet Counts")
    plt.title("Observed vs Predicted Tweet Counts")
    plt.legend()
    plt.grid(True)
    plt.savefig(FIGURES / "posterior_predictive_check.png", dpi=150, bbox_inches="tight")
    plt.close()


def predict_all(model, trace, sub_regions, levels):
    rows = []
    for s, s_name in sub_regions.items():
        for o, o_name in levels.items():
            with model:
                pm.set_data({"Sub-Region_Code": [s], "Offensiveness_Code": [o]})
                pred = pm.sample_posterior_predictive(
                    trace, var_names=["Tweet_Count"], random_seed=42, progressbar=False
                )
            rows.append({
                "Sub-Region": s_name,
                "Offensiveness Level": o_name,
                "Predicted_Mean_Tweet_Count": float(pred.posterior_predictive["Tweet_Count"].mean()),
            })
    return pd.DataFrame(rows)


def plot_predictions(results):
    heatmap = results.pivot(index="Offensiveness Level", columns="Sub-Region",
                            values="Predicted_Mean_Tweet_Count")
    plt.figure(figsize=(12, 8))
    sns.heatmap(heatmap, annot=True, fmt=".1f", cmap="coolwarm",
                cbar_kws={"label": "Predicted Tweet Count"})
    plt.title("Predicted Tweet Counts by Sub-Region and Offensiveness Level")
    plt.savefig(FIGURES / "predicted_counts_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close()

    totals = results.groupby("Sub-Region")["Predicted_Mean_Tweet_Count"].sum().reset_index()
    plt.figure(figsize=(12, 6))
    sns.barplot(data=totals, x="Sub-Region", y="Predicted_Mean_Tweet_Count",
                hue="Sub-Region", palette="viridis", legend=False)
    plt.title("Total Predicted Tweet Counts by Sub-Region")
    plt.ylabel("Total Predicted Tweet Count")
    plt.xticks(rotation=45, ha="right")
    plt.savefig(FIGURES / "predicted_counts_by_subregion.png", dpi=150, bbox_inches="tight")
    plt.close()


def main():
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)

    df, sub_regions, levels = load_data()
    model = build_model(df, len(sub_regions), len(levels))
    with model:
        trace = pm.sample(2000, target_accept=0.95, random_seed=42)

    summary = az.summary(trace)
    summary.to_csv(RESULTS / "posterior_summary.csv")
    print(summary)

    posterior_predictive_plot(model, trace, df)
    results = predict_all(model, trace, sub_regions, levels)
    results.to_csv(RESULTS / "predicted_tweet_counts_all_scenarios.csv", index=False)
    plot_predictions(results)
    print(results)


if __name__ == "__main__":
    main()
