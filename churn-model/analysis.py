"""Customer churn model on IBM's public Telco Customer Churn dataset (7,043 customers).

Steps:
  1. Clean: TotalCharges has 11 blanks (new customers with tenure 0) -> set to 0.
  2. Split 80/20 train/test, stratified on churn, random_state=42. The test set is never used for fitting.
  3. Logistic regression (one-hot categoricals, standardized numerics), 5-fold cross-validated AUC on train.
  4. Test-set AUC, accuracy, precision/recall; compare with a "predict no churn" baseline.
  5. Odds ratios for the main churn drivers; churn rate by risk decile on the test set.
Run:  ./get_data.sh && python analysis.py && python charts.py   (needs pandas, numpy, scikit-learn, matplotlib)
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_csv("data/telco.csv")
print("Rows:", len(df))
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
print("Blank TotalCharges:", df["TotalCharges"].isna().sum(), "(all tenure 0:", (df.loc[df.TotalCharges.isna(), "tenure"] == 0).all(), ")")
df["TotalCharges"] = df["TotalCharges"].fillna(0)
y = (df.pop("Churn") == "Yes").astype(int)
df = df.drop(columns=["customerID"])
print(f"Overall churn rate: {y.mean()*100:.1f}%\n")

num = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
cat = [c for c in df.columns if c not in num]
pre = ColumnTransformer([("num", StandardScaler(), num),
                         ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), cat)])
model = Pipeline([("pre", pre), ("lr", LogisticRegression(max_iter=2000))])

X_tr, X_te, y_tr, y_te = train_test_split(df, y, test_size=0.2, stratify=y, random_state=42)
cv = cross_val_score(model, X_tr, y_tr, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring="roc_auc")
print(f"5-fold CV AUC on training set: {cv.mean():.3f} (+/- {cv.std():.3f})")

model.fit(X_tr, y_tr)
p = model.predict_proba(X_te)[:, 1]
pred = (p >= 0.5).astype(int)
print(f"\nTest set: {len(y_te):,} customers, churn rate {y_te.mean()*100:.1f}%")
print(f"  AUC       {roc_auc_score(y_te, p):.3f}")
print(f"  Accuracy  {accuracy_score(y_te, pred)*100:.1f}%  (baseline 'nobody churns': {(1-y_te.mean())*100:.1f}%)")
print(f"  Precision {precision_score(y_te, pred)*100:.1f}%   Recall {recall_score(y_te, pred)*100:.1f}%  at 0.5 threshold")
print("  Confusion matrix [[TN FP][FN TP]]:", confusion_matrix(y_te, pred).tolist())

# Odds ratios (per 1 SD for numerics, vs baseline category for categoricals)
names = model.named_steps["pre"].get_feature_names_out()
coef = model.named_steps["lr"].coef_[0]
orr = pd.DataFrame({"feature": names, "coef": coef, "odds_ratio": np.exp(coef)}).sort_values("coef")
print("\nStrongest churn drivers (odds ratio > 1 raises churn, < 1 lowers it):")
print(pd.concat([orr.head(6), orr.tail(6)]).round(2).to_string(index=False))

# Churn by risk decile on the test set
te = pd.DataFrame({"p": p, "y": y_te.values})
te["decile"] = pd.qcut(te.p.rank(method="first"), 10, labels=list(range(10, 0, -1)))  # 1 = highest risk
dec = te.groupby("decile", observed=True).agg(customers=("y", "size"), churn_rate=("y", "mean"), avg_score=("p", "mean")).sort_index()
dec["churn_rate"] *= 100
print("\nTest-set churn rate by predicted-risk decile (1 = riskiest 10%):")
print(dec.round(2).to_string())
top = te[te.decile.astype(int) <= 2]
print(f"\nTop 20% riskiest customers: churn rate {top.y.mean()*100:.1f}% vs {te.y.mean()*100:.1f}% overall; "
      f"they hold {top.y.sum()/te.y.sum()*100:.0f}% of all churners in the test set")

# Churn by contract type (plain description)
print("\nChurn rate by contract type (all data):")
print((pd.concat([df["Contract"], y], axis=1).groupby("Contract")["Churn"].mean() * 100).round(1).to_string())
print("\nChurn rate by tenure band (all data):")
print((y.groupby(pd.cut(df.tenure, [-1, 6, 12, 24, 48, 72])).mean() * 100).round(1).to_string())
