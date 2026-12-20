# Telecom Customer Churn Model

**Question:** which customers are most likely to cancel, so a retention team knows whom to call first?

**Data:** IBM's public Telco Customer Churn sample data: 7,043 customers, 26.5% of whom left.

**Tools:** Python (pandas, scikit-learn, Matplotlib)

## Results

![Churn by risk decile](figures/churn_by_risk_decile.png)

- On a held-out 20% test set the model reached an **AUC of 0.84** (5-fold cross-validated AUC on the training set: 0.85).
- The **riskiest 20%** of customers by predicted score churned at **66%**, against 26.5% overall, and held half of all churners in the test set. A retention team calling only that group would reach half of the customers who leave.

![ROC curve](figures/roc_curve.png)

### What drives churn

![Churn by contract](figures/churn_by_contract.png)

The strongest signals in the model: **month-to-month contracts**, **short tenure** (customers in their first six months churned at 53%) and **fiber-optic internet** raise the odds of leaving; two-year contracts lower them.

## Method

1. **Cleaning:** `TotalCharges` had 11 blanks, all for brand-new customers with zero tenure, so they were set to 0.
2. **Split:** 80% train / 20% test, stratified on churn. The test set was never used for fitting.
3. **Model:** logistic regression with one-hot encoded categories and standardized numeric fields, checked with 5-fold cross-validation.
4. **Evaluation:** AUC, accuracy against a "nobody churns" baseline (80.6% vs. 73.5%), precision and recall, and churn rate by predicted-risk decile.

## Run it

```bash
./get_data.sh
python analysis.py
python charts.py
```
