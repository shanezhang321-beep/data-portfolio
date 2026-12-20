# Mingxian Zhang · Data & Finance Portfolio

Business Analytics and Information Technology student (finance concentration) at Rutgers Business School, graduating May 2027.

[LinkedIn](https://www.linkedin.com/in/mingxianzhang123) · [intrinsicgap.com](https://intrinsicgap.com)

| Project | Question | Tools | Result |
|---|---|---|---|
| [Intrinsic Gap](intrinsic-gap/) | Which S&P 500 stocks trade below their usual valuation range? | Python, SQL, SEC XBRL | Live bilingual site, 53K+ page views; found 1–14% errors in third-party data at ~100 companies |
| [Email A/B test](email-ab-test/) | Did two marketing emails raise sales, and who should get them? | Python, SciPy, statsmodels | Men's email doubled conversion; targeting the women's email keeps 71% of its added spend with 55% of the emails |
| [Churn model](churn-model/) | Which telecom customers are about to cancel? | Python, scikit-learn | AUC 0.84; the riskiest 20% churned at 66% vs. 26.5% overall |

<p>
  <a href="email-ab-test/"><img src="email-ab-test/figures/womens_email_by_past_purchase.png" width="48%"></a>
  <a href="churn-model/"><img src="churn-model/figures/churn_by_risk_decile.png" width="48%"></a>
</p>

## Run the analyses

```bash
pip install -r requirements.txt
cd email-ab-test && ./get_data.sh && python analysis.py && python charts.py
cd ../churn-model && ./get_data.sh && python analysis.py && python charts.py
```

Both datasets are public and download from their original sources.
