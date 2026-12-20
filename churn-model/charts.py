"""Charts for the churn model. Same split and model as analysis.py:  python charts.py  (writes figures/*.png)"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 13})
BLUE, RED, GREY = "#2f6db5", "#c8463d", "#9aa3ad"

df = pd.read_csv("data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
y = (df.pop("Churn") == "Yes").astype(int)
contract = df["Contract"].copy()
df = df.drop(columns=["customerID"])
num = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
cat = [c for c in df.columns if c not in num]
pre = ColumnTransformer([("num", StandardScaler(), num),
                         ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), cat)])
model = Pipeline([("pre", pre), ("lr", LogisticRegression(max_iter=2000))])
X_tr, X_te, y_tr, y_te = train_test_split(df, y, test_size=0.2, stratify=y, random_state=42)
model.fit(X_tr, y_tr)
p = model.predict_proba(X_te)[:, 1]
auc = roc_auc_score(y_te, p)

# 1. ROC curve on the held-out test set
fpr, tpr, _ = roc_curve(y_te, p)
fig, ax = plt.subplots(figsize=(5.2, 5))
ax.plot(fpr, tpr, color=BLUE, lw=2.2, label=f"Logistic regression (AUC {auc:.2f})")
ax.plot([0, 1], [0, 1], "--", color=GREY, label="Random guess (AUC 0.50)")
ax.set_xlabel("False positive rate")
ax.set_ylabel("True positive rate")
ax.set_title("Held-out test set (20%, 1,409 customers)")
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig("figures/roc_curve.png", dpi=180)

# 2. Churn rate by predicted-risk decile
te = pd.DataFrame({"p": p, "y": y_te.values})
te["decile"] = pd.qcut(te.p.rank(method="first"), 10, labels=list(range(10, 0, -1))).astype(int)
dec = te.groupby("decile").y.mean().sort_index() * 100
fig, ax = plt.subplots(figsize=(7.5, 4.2))
colors = [RED if d <= 2 else GREY for d in dec.index]
ax.bar(dec.index.astype(str), dec.values, color=colors)
ax.axhline(te.y.mean() * 100, color="#333", lw=1, ls="--")
ax.text(9.5, te.y.mean() * 100 + 1.5, f"overall {te.y.mean()*100:.1f}%", ha="right", fontsize=9)
for i, v in enumerate(dec.values):
    ax.text(i, v + 1.2, f"{v:.0f}%", ha="center", fontsize=9)
ax.set_xlabel("Predicted risk decile (1 = riskiest 10% of customers)")
ax.set_ylabel("Actual churn rate")
top = te[te.decile <= 2]
ax.set_title(f"The riskiest 20% churned at {top.y.mean()*100:.0f}% vs. {te.y.mean()*100:.1f}% overall")
fig.tight_layout()
fig.savefig("figures/churn_by_risk_decile.png", dpi=180)

# 3. Churn rate by contract type (all customers)
by_c = (pd.concat([contract, y], axis=1).groupby("Contract")["Churn"].mean() * 100).reindex(
    ["Month-to-month", "One year", "Two year"])
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.bar(by_c.index, by_c.values, color=[RED, GREY, GREY], width=0.55)
for i, v in enumerate(by_c.values):
    ax.text(i, v + 1, f"{v:.1f}%", ha="center", fontweight="bold")
ax.set_ylabel("Churn rate")
ax.set_ylim(0, by_c.max() * 1.25)
ax.set_title("Month-to-month customers churn the most")
fig.tight_layout()
fig.savefig("figures/churn_by_contract.png", dpi=180)
print(f"AUC {auc:.3f}. Saved figures/roc_curve.png, churn_by_risk_decile.png, churn_by_contract.png")
