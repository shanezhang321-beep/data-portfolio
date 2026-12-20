# Email Campaign A/B Test Analysis

**Question:** did two marketing emails actually raise sales, and who should receive them?

**Data:** Kevin Hillstrom's public MineThatData e-mail experiment (2008). 64,000 past customers were randomly split into three equal groups for two weeks: a men's-merchandise email, a women's-merchandise email, and no email (control). Outcomes: site visit, purchase (conversion) and spend.

**Tools:** Python (pandas, SciPy, statsmodels, Matplotlib)

## Results

![Conversion by group](figures/conversion_by_group.png)

| vs. no email | Visit rate | Conversion | Spend per customer |
|---|---|---|---|
| Men's email | 10.62% → 18.28% | 0.57% → 1.25% (p < 0.001) | +$0.77 (p < 0.001) |
| Women's email | 10.62% → 15.14% | 0.57% → 0.88% (p < 0.001) | +$0.42 (p = 0.001) |

Because the groups were assigned at random, the differences can be attributed to the emails themselves.

### Where the women's email was wasted

![Women's email by past purchase](figures/womens_email_by_past_purchase.png)

Splitting the results by customer segment showed that the women's email had **no significant effect** on customers who had never bought women's items (+0.06 pp, p = 0.56). It only worked on past buyers.

![Targeting](figures/targeting_womens_email.png)

**Recommendation:** send the women's email only to past buyers of women's items. That keeps 71% of its added spend while sending 55% of the emails.

## Method

- Visit and conversion rates are proportions, so each email is compared with control using a **two-sample z-test**, with a 95% confidence interval for the difference.
- Spend per customer is continuous and the two groups have different variances, so it uses **Welch's t-test**.
- Segment results (past spend tier, channel, new vs. returning customer, region) only cover segments with at least 500 customers in each group.

## Run it

```bash
./get_data.sh
python analysis.py
python charts.py
```

`analysis.py` prints every test and writes the tables in `results/`; `charts.py` draws the figures.
