# Olist | Sales and customer experience

Do late deliveries coincide with lower reviews, and which buyers should a retention pilot target?

**[Explore dashboard](https://shubhansh-daga-analytics.evenpier513.chatgpt.site/olist.html) · [Download full project](https://shubhansh-daga-analytics.evenpier513.chatgpt.site/olist.zip) · [Kaggle source](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)**

SQLite · Python · pandas · SciPy · Excel · Power Query · Power BI

[![Monthly sales, order counts and late deliveries](https://shubhansh-daga-analytics.evenpier513.chatgpt.site/olist.jpg)](https://shubhansh-daga-analytics.evenpier513.chatgpt.site/olist.html)

## Findings

- **96,478 delivered orders** generated R$13.22 million in merchandise value excluding freight.
- Among 95,824 reviewed and dated orders, late deliveries averaged **2.27 stars** compared with **4.29 stars** for on-time deliveries.
- **2,801 buyers** returned within the sample, about 3% of 93,358 unique buyers.
- Health and beauty led category sales at **R$1.23 million**.

<details>
<summary>Buyer segments and review scores by delivery status</summary>

![Buyer segments and review scores by delivery status](https://shubhansh-daga-analytics.evenpier513.chatgpt.site/olist-ratings.jpg)

</details>

![Two-page visual briefing from the analysis](https://shubhansh-daga-analytics.evenpier513.chatgpt.site/olist.gif)

## Reproduce the results

Extract the Kaggle archive into a local data/ folder. Use Python 3.11 or 3.12 from the repository root.

```sh
python -m pip install pandas numpy scipy
python analyse.py data
python dashboard/build.py
```

[SQL views](sql/analysis.sql) · [Analysis notebook](notebooks/analysis.ipynb) · [Offline dashboard](dashboard/index.html) · [Recommendations](insights.md)

The download includes results, a PDF briefing, chart images and an editable two-page Power BI project. Open the .pbip inside dashboard/PowerBI and refresh the embedded Power Query tables. The project definitions were structurally checked. Rendering in Power BI Desktop is unverified. The web dashboard and visual briefing are separate snapshots of the same analysis.

The workbook contains a native PivotTable over the monthly extract. The separate Power Query file merges raw orders and basket totals. Set its folder path in the Excel Advanced Editor. The workbook is a snapshot. The M query requires Excel for execution.

The Python pipeline assigns repeat buyers first, then single-order buyers active within 90 days, then inactive single-order buyers in the top quartile of spend. The remaining buyers form the final group. Cohorts use the first delivered purchase month.

Data credit goes to Olist. Derived Olist material is shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
