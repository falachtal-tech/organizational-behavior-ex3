"""Final project: three additional figures on the Exercise 3 datasets.

Fig 3 (Challenge A): win rate by sales manager, with 95% Wilson intervals (synthetic CRM data).
Fig 5 (Challenge B): cultural distance of each market from Israel (Hofstede, five dimensions).
Fig 6 (Challenge B): gap per dimension, market minus Israel (Hofstede points).
Run: python notebooks/final_figures.py [output folder]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "figures"
BLUE, GREY, INK, MUTED = "#2a78d6", "#a9a8a2", "#1f1f1d", "#6b6a65"
plt.rcParams.update({"font.size": 6.5, "axes.titlesize": 7, "axes.titleweight": "bold", "axes.edgecolor": MUTED,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False})

# ---- Figure 3: win rate by sales manager ----
pipe = pd.read_csv(ROOT / "data/crm/sales_pipeline.csv")
teams = pd.read_csv(ROOT / "data/crm/sales_teams.csv")
closed = pipe[pipe.deal_stage.isin(["Won", "Lost"])].merge(teams, on="sales_agent", how="left")
assert closed.manager.notna().all()
closed["won"] = (closed.deal_stage == "Won").astype(int)
m = closed.groupby("manager").won.agg(["mean", "sum", "size"]).sort_values("mean")
chi2, p, dof, _ = stats.chi2_contingency(pd.crosstab(closed.manager, closed.won))
ci = [stats.binomtest(int(r["sum"]), int(r["size"])).proportion_ci(method="wilson") for _, r in m.iterrows()]
m["lo"], m["hi"] = [c.low for c in ci], [c.high for c in ci]
print(m, f"\noverall {closed.won.mean():.4f}, chi2={chi2:.2f}, dof={dof}, p={p:.3f}")
fig, ax = plt.subplots(figsize=(3.3, 2.0))
y = np.arange(len(m))
ax.axvline(closed.won.mean() * 100, color=GREY, lw=1, ls="--", zorder=1)
ax.hlines(y, m.lo * 100, m.hi * 100, color=BLUE, lw=1.4, zorder=2)
ax.plot(m["mean"] * 100, y, "o", color=BLUE, ms=5, mec="white", mew=0.8, zorder=3)
for i, r in enumerate(m.itertuples()):
    ax.text(r.hi * 100 + 0.6, i, f"{m['mean'].iloc[i] * 100:.1f}%", va="center", fontsize=6)
ax.set_yticks(y, [f"{n} (n={int(s):,})" for n, s in zip(m.index, m["size"])])
ax.set_xlim(50, 75); ax.set_ylim(-0.6, len(m) - 0.4)
ax.set_xlabel("Win rate, % (95% interval; dashed: overall)")
ax.set_title("Win rate by sales manager", loc="left")
ax.tick_params(length=0)
fig.tight_layout(); fig.savefig(OUT / "final_fig3_winrate_by_manager.png", dpi=300); plt.close(fig)

# ---- Hofstede ----
DIMS = {"pdi": "Power\ndistance", "idv": "Individu-\nalism", "mas": "Mascu-\nlinity",
        "uai": "Uncertainty\navoidance", "ltowvs": "Long-term\norientation"}
MARKETS = {"ISR": "Israel", "USA": "USA", "GBR": "UK", "FRA": "France", "SPA": "Spain", "POR": "Portugal", "NET": "Netherlands"}
h = pd.read_csv(ROOT / "data/hofstede_6dimensions_2015-12-08_0-100.csv", sep=";", na_values=["#NULL!"])
s = h[h.ctr.isin(MARKETS)].set_index("ctr").loc[list(MARKETS), list(DIMS)].astype(float)
s.index = [MARKETS[c] for c in s.index]
gap = s.drop(index="Israel") - s.loc["Israel"]
dist = np.sqrt((gap ** 2).sum(axis=1)).sort_values()
print(dist.round(1), "\n", gap)

# ---- Figure 5: distance ranking ----
fig, ax = plt.subplots(figsize=(3.3, 1.8))
d = dist[::-1]
ax.barh(d.index, d.values, height=0.6, color=[BLUE if c == "USA" else GREY for c in d.index])
for i, v in enumerate(d.values):
    ax.text(v + 1, i, f"{v:.1f}", va="center", fontsize=6)
ax.set_xlim(0, 75); ax.tick_params(length=0)
ax.set_xlabel("Euclidean distance from Israel, five dimensions")
ax.set_title("Cultural distance of each market from Israel", loc="left")
fig.tight_layout(); fig.savefig(OUT / "final_fig5_distance_ranking.png", dpi=300); plt.close(fig)

# ---- Figure 6: gap heatmap ----
g = gap.loc[dist.index]
cmap = LinearSegmentedColormap.from_list("div", ["#c43d3d", "#f0efec", "#2a78d6"])
fig, ax = plt.subplots(figsize=(3.3, 2.1))
ax.imshow(g.values, cmap=cmap, vmin=-60, vmax=60, aspect="auto")
for i in range(g.shape[0]):
    for j in range(g.shape[1]):
        v = g.values[i, j]
        ax.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=6.5, color="white" if abs(v) > 38 else INK)
ax.set_xticks(range(5), DIMS.values(), fontsize=5.8); ax.set_yticks(range(len(g)), g.index)
ax.set_xticks(np.arange(-.5, 5), minor=True); ax.set_yticks(np.arange(-.5, len(g)), minor=True)
ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="both", length=0)
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_title("Gap from Israel (market minus Israel, points)", loc="left")
fig.tight_layout(); fig.savefig(OUT / "final_fig6_gap_heatmap.png", dpi=300); plt.close(fig)
