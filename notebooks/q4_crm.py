"""Exercise 3, Challenge A: CRM Sales Opportunities (Maven Analytics), win rate and sales cycle.

Data: Maven Analytics "CRM Sales Opportunities" (source: data.world, public domain).
It is SYNTHETIC: B2B sales pipeline of a fictitious computer-hardware company.
The CSV files (public domain) are in data/crm/; original download:
https://mavenanalytics.io/data-playground/crm-sales-opportunities (free sign-up).

Hypotheses (IV -> DV):
  H1: sales agent -> win rate, within the same product (chi-square per product)
  H2: product (price tier) -> win rate and sales-cycle days (chi-square, Kruskal-Wallis)

Run: python notebooks/q4_crm.py [path/to/crm_folder]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # no display needed; figures are saved to files
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

plt.rcParams.update({"font.size": 6.5, "axes.titlesize": 7, "axes.labelsize": 6.5})  # sized for a 8 cm wide figure in Word
ROOT = Path(__file__).resolve().parents[1]
CRM_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "crm"
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(exist_ok=True)

# Expected columns; the script stops early with a clear message if the file differs.
PIPELINE_COLS = {"sales_agent", "product", "deal_stage", "engage_date", "close_date"}
MIN_DEALS = 5  # ignore agent-product cells with fewer closed deals (too noisy for a rate)


def load():
    """Read the pipeline and the product price list, and keep closed deals only."""
    pipe = pd.read_csv(CRM_DIR / "sales_pipeline.csv", parse_dates=["engage_date", "close_date"])
    missing = PIPELINE_COLS - set(pipe.columns)
    if missing:
        sys.exit(f"sales_pipeline.csv is missing columns: {sorted(missing)}; found {list(pipe.columns)}")
    closed = pipe[pipe["deal_stage"].isin(["Won", "Lost"])].copy()
    closed["won"] = (closed["deal_stage"] == "Won").astype(int)
    # Sales-cycle length in days: from first engagement to close
    closed["cycle_days"] = (closed["close_date"] - closed["engage_date"]).dt.days
    prod = pd.read_csv(CRM_DIR / "products.csv")
    price_col = next(c for c in prod.columns if "price" in c.lower())
    name_col = next(c for c in prod.columns if "product" in c.lower())
    # Product names differ between files ("GTXPro" vs "GTX Pro"), so join on a normalised key
    key = lambda s: s.str.replace(" ", "", regex=False).str.lower()
    closed["pkey"] = key(closed["product"])
    prod["pkey"] = key(prod[name_col])
    closed = closed.merge(prod[["pkey", price_col]].rename(columns={price_col: "price"}),
                          on="pkey", how="left")
    assert closed["price"].notna().all(), "some products have no price after the join"
    return closed


def h1_agent_effect(closed):
    """H1: does win rate differ between agents selling the same product? Chi-square per product."""
    rows = []
    for product, g in closed.groupby("product"):
        table = pd.crosstab(g["sales_agent"], g["won"])
        if table.shape[1] < 2 or table.shape[0] < 2:
            continue  # need both outcomes and at least two agents
        chi2, p, dof, _ = stats.chi2_contingency(table)
        rows.append({"product": product, "agents": table.shape[0], "deals": len(g),
                     "win_rate": g["won"].mean(), "chi2": chi2, "p_value": p})
    out = pd.DataFrame(rows).sort_values("p_value")
    # Seven products = seven tests, so also report a Bonferroni-adjusted p-value (capped at 1)
    out["p_bonferroni"] = (out["p_value"] * len(out)).clip(upper=1.0)
    return out


def h2_product_effect(closed):
    """H2: does win rate and sales-cycle length differ by product (ordered by price)?"""
    by_prod = closed.groupby("product").agg(price=("price", "first"), deals=("won", "size"),
                                            win_rate=("won", "mean"),
                                            median_cycle_days=("cycle_days", "median")).sort_values("price")
    # Win rate: chi-square on the product x outcome table
    chi2, p_win, _, _ = stats.chi2_contingency(pd.crosstab(closed["product"], closed["won"]))
    # Cycle length: Kruskal-Wallis (non-parametric; cycle days are skewed)
    groups = [g["cycle_days"].dropna().values for _, g in closed.groupby("product")]
    h, p_cycle = stats.kruskal(*groups)
    return by_prod, {"chi2_win_rate": chi2, "p_win_rate": p_win, "kruskal_h_cycle": h, "p_cycle": p_cycle}


def fig1_heatmap(closed):
    """Figure 1: win rate by sales agent x product (cells with few deals are left blank)."""
    cell = closed.groupby(["sales_agent", "product"])["won"].agg(["mean", "size"]).reset_index()
    cell.loc[cell["size"] < MIN_DEALS, "mean"] = np.nan
    pivot = cell.pivot(index="sales_agent", columns="product", values="mean")
    fig, ax = plt.subplots(figsize=(3.3, 3.7))
    im = ax.imshow(pivot.values, cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(pivot.shape[1]), pivot.columns, rotation=45, ha="right", fontsize=5)
    ax.set_yticks(range(pivot.shape[0]), pivot.index, fontsize=4.5)
    fig.colorbar(im, ax=ax, label="Win rate", shrink=0.8).ax.tick_params(labelsize=5)
    ax.set_title(f"Win rate by agent and product (blank: < {MIN_DEALS} deals)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "q4_fig1_agent_product_heatmap.png", dpi=300)
    plt.close(fig)
    pivot.round(3).to_csv(FIG_DIR / "q4_fig1_agent_product_table.csv")


def fig2_product(closed, by_prod):
    """Figure 2: win rate per product (bars, ordered by price) and sales-cycle days (box plot)."""
    order = list(by_prod.index)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.3, 1.7))
    a1.bar(order, by_prod["win_rate"], color="#4c72b0")
    a1.set_ylabel("Win rate")
    a1.set_title("Win rate (products by price)")
    a1.tick_params(axis="x", rotation=60, labelsize=4.5)
    a2.boxplot([closed.loc[closed["product"] == p, "cycle_days"].dropna() for p in order])
    a2.set_xticks(range(1, len(order) + 1), order)  # set labels separately: works across matplotlib versions
    a2.set_ylabel("Days, engage to close")
    a2.set_title("Sales cycle (days)")
    a2.tick_params(axis="x", rotation=60, labelsize=4.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "q4_fig2_product_winrate_cycle.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    closed = load()
    print(f"Closed deals: {len(closed)}, overall win rate {closed['won'].mean():.1%}")
    h1 = h1_agent_effect(closed)
    print("\nH1 (agent -> win rate, per product):\n", h1.to_string(index=False))
    h1.to_csv(FIG_DIR / "q4_h1_results.csv", index=False)
    by_prod, h2 = h2_product_effect(closed)
    print("\nH2 (product -> win rate / cycle):\n", by_prod.to_string())
    print(h2)
    by_prod.to_csv(FIG_DIR / "q4_h2_results.csv")
    fig1_heatmap(closed)
    fig2_product(closed, by_prod)
    print("\nFigures and tables saved to", FIG_DIR)
