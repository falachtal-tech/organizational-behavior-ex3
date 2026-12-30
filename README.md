# Organizational Behavior (83367-01), Exercise 3: TechSee

Code and data for Exercise 3 (analysis of two challenges at TechSee). Written for the course submission; every script has English comments.

## Challenges and datasets

| Challenge | Dataset | Real or synthetic | Script |
| --- | --- | --- | --- |
| A. Product-to-Sales knowledge transfer (readiness for a feature launch) | Maven Analytics "CRM Sales Opportunities" (source: data.world, public domain) | **Synthetic**: B2B pipeline of a fictitious computer-hardware company | `notebooks/q4_crm.py` |
| B. Cultural gaps in selling (Israel vs. six comparison markets) | Hofstede Dimension Data Matrix, version 2015-12-08 (0-100 scale) | **Real**, external, national averages (not individual buyers) | `notebooks/q4_hofstede.py` |

Neither dataset comes from TechSee; TechSee does not release internal data.

## Hypotheses

- H1: sales agent -> win rate, within the same product (chi-square per product).
- H2: product (price tier) -> win rate and sales-cycle days (chi-square; Kruskal-Wallis).
- H3: Israel differs from the comparison markets (US, UK, France, Spain, Portugal, Netherlands) on Hofstede's dimensions, mainly uncertainty avoidance and individualism (descriptive: gap per dimension and Euclidean distance on five dimensions; no significance test is possible on country averages).

## How to run

```
pip install -r requirements.txt
python notebooks/q4_hofstede.py            # writes figures/q4_fig3_hofstede.png and the table
python notebooks/q4_crm.py                 # reads data/crm/, writes figures 1 and 2 and the test results
```

## Outputs (figures/)

| File | Content |
| --- | --- |
| `q4_fig1_agent_product_heatmap.png` | Figure 1: win rate by agent and product |
| `q4_fig2_product_winrate_cycle.png` | Figure 2: win rate and sales-cycle days by product |
| `q4_fig3_hofstede.png` | Figure 3: Israel vs. six comparison markets on uncertainty avoidance, long-term orientation and individualism |
| `q4_hofstede_table.csv` | Scores on five dimensions and Euclidean distance to Israel |

## Limitations

- The CRM data is synthetic, so results show what the method can find, not what is true at TechSee.
- Hofstede scores are national averages from the 2015 matrix; Israel has no IVR score, so comparisons use the other five dimensions.

## Results at a glance (CRM, 6,711 closed deals, overall win rate 63.2%)

- H1: the agent effect is significant at 5% for one product only (GTXPro, p = 0.031); after a Bonferroni correction for seven tests it is not (p = 0.22). Details: `figures/q4_h1_results.csv`.
- H2: win rate does not differ by product (chi-square p = 0.37); sales-cycle length differs only weakly (Kruskal-Wallis p = 0.087, not significant at 5%). Details: `figures/q4_h2_results.csv`.
- Product GTK 500 has only 25 closed deals, so its numbers are unstable.
- Product names differ between files ("GTXPro" in the pipeline, "GTX Pro" in the price list); the script joins on a normalised key.

## Final project: three additional figures

`python notebooks/final_figures.py` uses the same two datasets and writes:

| File | Content |
| --- | --- |
| `final_fig3_winrate_by_manager.png` | Win rate by sales manager with 95% intervals (synthetic CRM data; chi-square p = 0.79) |
| `final_fig5_distance_ranking.png` | Cultural distance of each market from Israel |
| `final_fig6_gap_heatmap.png` | Gap per Hofstede dimension, market minus Israel |
