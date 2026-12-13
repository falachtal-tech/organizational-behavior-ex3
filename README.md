# Organizational Behavior (83367-01), Exercise 3: TechSee

Code and data for Exercise 3 (analysis of two challenges at TechSee). Written for the course submission; every script has English comments.

## Challenges and datasets

| Challenge | Dataset | Real or synthetic | Script |
| --- | --- | --- | --- |
| A. Product-to-Sales knowledge transfer (readiness for a feature launch) | Maven Analytics "CRM Sales Opportunities" (source: data.world, public domain) | **Synthetic**: B2B pipeline of a fictitious computer-hardware company | `notebooks/q4_crm.py` |
| B. Cultural gaps in selling (Israel vs. US and European markets) | Hofstede Dimension Data Matrix, version 2015-12-08 (0-100 scale) | **Real**, external, national averages (not individual buyers) | `notebooks/q4_hofstede.py` |

Neither dataset comes from TechSee; TechSee does not release internal data.

## Hypotheses

- H1: sales agent -> win rate, within the same product (chi-square per product).
- H2: product (price tier) -> win rate and sales-cycle days (chi-square; Kruskal-Wallis).
- H3: Israel differs from the US and the European markets on uncertainty avoidance, long-term orientation and individualism (descriptive gaps and a distance measure; no significance test is possible on country averages).

## How to run

```
pip install -r requirements.txt
python notebooks/q4_hofstede.py            # writes figures/q4_fig3_hofstede.png and the table
# download the CRM files from https://mavenanalytics.io/data-playground/crm-sales-opportunities
# and put sales_pipeline.csv and products.csv in data/crm/
python notebooks/q4_crm.py                 # writes figures 1 and 2 and the test results
```

## Outputs (figures/)

| File | Content |
| --- | --- |
| `q4_fig1_agent_product_heatmap.png` | Figure 1: win rate by agent and product (after running the CRM script) |
| `q4_fig2_product_winrate_cycle.png` | Figure 2: win rate and sales-cycle days by product (after running the CRM script) |
| `q4_fig3_hofstede.png` | Figure 3: Israel vs. seven markets on the three H3 dimensions |

## Limitations

- The CRM data is synthetic, so results show what the method can find, not what is true at TechSee.
- Hofstede scores are national averages from the 2015 matrix; Israel has no IVR score, so comparisons use the other five dimensions.
