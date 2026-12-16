"""Exercise 3, Challenge B: Hofstede national-culture gaps, Israel vs. six comparison markets.

Data: Hofstede Dimension Data Matrix, version 2015-12-08 (0-100 scale), real, external, national averages.
Source: https://geerthofstede.com/research-and-vsm/dimension-data-matrix/
Run: python notebooks/q4_hofstede.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams.update({"font.size": 6.5, "axes.titlesize": 7, "axes.labelsize": 6.5})  # sized for a 8 cm wide figure in Word
ROOT = Path(__file__).resolve().parents[1]
DIMS = {"pdi": "Power distance", "idv": "Individualism", "mas": "Masculinity",
        "uai": "Uncertainty avoidance", "ltowvs": "Long-term orientation"}
MARKETS = {"ISR": "Israel", "USA": "USA", "GBR": "UK", "FRA": "France",
           "SPA": "Spain", "POR": "Portugal", "NET": "Netherlands"}

df = pd.read_csv(ROOT / "data/hofstede_6dimensions_2015-12-08_0-100.csv", sep=";",
                 na_values=["#NULL!"])
sub = df[df.ctr.isin(MARKETS)].set_index("ctr").loc[list(MARKETS)]
sub.index = [MARKETS[c] for c in sub.index]
scores = sub[list(DIMS)].rename(columns=DIMS)

# Table: gap = market minus Israel, and distance to Israel over the five dimensions with no missing values
gaps = scores.drop(index="Israel") - scores.loc["Israel"]
out = scores.copy()
out["Distance to Israel"] = np.sqrt(((scores - scores.loc["Israel"]) ** 2).sum(axis=1)).round(1)
out.to_csv(ROOT / "figures/q4_hofstede_table.csv")
print(out.to_string())
print("\nGaps (market - Israel):\n", gaps.to_string())

# Figure 3: grouped bars on three dimensions (uncertainty avoidance and individualism are the focus of H3), Israel highlighted
h3 = ["Uncertainty avoidance", "Long-term orientation", "Individualism"]
x = np.arange(len(h3))
w = 0.11
fig, ax = plt.subplots(figsize=(3.3, 2.1))
colors = ["#d95f02"] + ["#7f8fa6"] * 6
for i, (name, row) in enumerate(scores[h3].iterrows()):
    ax.bar(x + (i - 3) * w, row.values, w, label=name, color=colors[i] if i == 0 else None,
           edgecolor="black" if i == 0 else None, linewidth=0.8)
ax.set_xticks(x, [d.replace(" ", "\n") for d in h3])  # two-line labels so they do not overlap
ax.set_ylabel("Hofstede score (0-100)")
ax.set_ylim(0, 105)
ax.set_title("Israel vs. comparison markets (Hofstede, 0-100)")
ax.legend(ncol=4, fontsize=5.5, loc="upper center", bbox_to_anchor=(0.5, -0.27), frameon=False)
fig.tight_layout()
fig.savefig(ROOT / "figures/q4_fig3_hofstede.png", dpi=300, bbox_inches="tight")
