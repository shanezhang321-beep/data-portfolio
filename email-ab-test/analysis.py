"""Email campaign A/B test on the MineThatData (Kevin Hillstrom, 2008) dataset.

64,000 past customers were randomly split into three groups for two weeks:
  - Mens E-Mail   (received a men's merchandise email)
  - Womens E-Mail (received a women's merchandise email)
  - No E-Mail     (control)
Outcomes over the following two weeks: visit (0/1), conversion (0/1), spend ($).

Questions:
  1. Did each email raise visits, conversions and spend versus control, and is it significant?
  2. Which customer segments respond most, so the campaign can be targeted?
Run:  ./get_data.sh && python analysis.py && python charts.py   (needs pandas, numpy, scipy, statsmodels, matplotlib)
"""
import os

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep

df = pd.read_csv("data/hillstrom.csv")
os.makedirs("results", exist_ok=True)
print("Rows:", len(df))
print(df["segment"].value_counts(), "\n")

CTRL = "No E-Mail"


def compare(a, b, label):
    """Compare group a (treatment) with group b (control) on visit, conversion and spend."""
    out = {"comparison": label, "n_treat": len(a), "n_ctrl": len(b)}
    for m in ["visit", "conversion"]:
        x = np.array([a[m].sum(), b[m].sum()])
        n = np.array([len(a), len(b)])
        z, p = proportions_ztest(x, n)
        lo, hi = confint_proportions_2indep(x[0], n[0], x[1], n[1], method="wald")
        out[f"{m}_treat"] = a[m].mean()
        out[f"{m}_ctrl"] = b[m].mean()
        out[f"{m}_lift_pp"] = (a[m].mean() - b[m].mean()) * 100
        out[f"{m}_rel_lift_%"] = (a[m].mean() / b[m].mean() - 1) * 100
        out[f"{m}_ci_pp"] = (lo * 100, hi * 100)
        out[f"{m}_p"] = p
    t, p = stats.ttest_ind(a["spend"], b["spend"], equal_var=False)  # Welch t-test, spend per customer
    out["spend_treat"] = a["spend"].mean()
    out["spend_ctrl"] = b["spend"].mean()
    out["spend_lift_$"] = a["spend"].mean() - b["spend"].mean()
    out["spend_p"] = p
    return out


ctrl = df[df.segment == CTRL]
rows = [compare(df[df.segment == s], ctrl, f"{s} vs {CTRL}") for s in ["Mens E-Mail", "Womens E-Mail"]]
both = df[df.segment != CTRL]
rows.append(compare(both, ctrl, f"Any e-mail vs {CTRL}"))
res = pd.DataFrame(rows)
pd.set_option("display.width", 200, "display.max_columns", 50)
print("=== 1. Overall effect ===")
for r in rows:
    print(f"\n{r['comparison']}  (n={r['n_treat']:,} vs {r['n_ctrl']:,})")
    for m in ["visit", "conversion"]:
        print(f"  {m:<10} {r[m+'_ctrl']*100:6.2f}% -> {r[m+'_treat']*100:6.2f}%  "
              f"(+{r[m+'_lift_pp']:.2f} pp, +{r[m+'_rel_lift_%']:.0f}% relative, 95% CI {r[m+'_ci_pp'][0]:.2f} to {r[m+'_ci_pp'][1]:.2f} pp, p={r[m+'_p']:.2g})")
    print(f"  spend/cust ${r['spend_ctrl']:.3f} -> ${r['spend_treat']:.3f}  (+${r['spend_lift_$']:.3f}, Welch p={r['spend_p']:.2g})")

# ---------- 2. Who responds? Uplift by segment ----------
print("\n=== 2. Uplift by customer segment (each e-mail vs control) ===")
seg_cols = ["history_segment", "mens", "womens", "newbie", "channel", "zip_code"]
seg_rows = []
for email in ["Mens E-Mail", "Womens E-Mail"]:
    for col in seg_cols:
        for val, g in df.groupby(col):
            t = g[g.segment == email]
            c = g[g.segment == CTRL]
            if len(t) < 500 or len(c) < 500:
                continue
            x = np.array([t.conversion.sum(), c.conversion.sum()])
            n = np.array([len(t), len(c)])
            _, p = proportions_ztest(x, n) if x.sum() > 0 else (0, 1)
            seg_rows.append({"email": email, "feature": col, "value": val, "n_treat": len(t), "n_ctrl": len(c),
                             "conv_treat_%": t.conversion.mean() * 100, "conv_ctrl_%": c.conversion.mean() * 100,
                             "conv_lift_pp": (t.conversion.mean() - c.conversion.mean()) * 100, "conv_p": p,
                             "spend_lift_$": t.spend.mean() - c.spend.mean()})
seg = pd.DataFrame(seg_rows)
print(seg.sort_values(["email", "feature", "value"]).round(3).to_string(index=False))

# ---------- 3. Targeting: who should get the Mens e-mail? ----------
# Rank the 7 past-spend tiers by measured spend uplift per e-mail; send only to tiers with positive,
# significant conversion lift. Compare incremental spend captured vs e-mails sent.
print("\n=== 3. Targeting the Mens e-mail by past-spend tier ===")
m = seg[(seg.email == "Mens E-Mail") & (seg.feature == "history_segment")].copy()
m["emails_share_%"] = m.n_treat / m.n_treat.sum() * 100
m["incr_spend_total_$"] = m["spend_lift_$"] * m.n_treat
total_incr = m["incr_spend_total_$"].sum()
m = m.sort_values("spend_lift_$", ascending=False)
m["cum_emails_%"] = m["emails_share_%"].cumsum()
m["cum_incr_spend_%"] = m["incr_spend_total_$"].cumsum() / total_incr * 100
print(m[["value", "n_treat", "conv_ctrl_%", "conv_treat_%", "conv_lift_pp", "conv_p", "spend_lift_$",
         "emails_share_%", "cum_emails_%", "cum_incr_spend_%"]].round(3).to_string(index=False))

res.to_csv("results/results_overall.csv", index=False)
seg.to_csv("results/results_by_segment.csv", index=False)
m.to_csv("results/results_targeting_mens.csv", index=False)
print("\nSaved results_overall.csv, results_by_segment.csv, results_targeting_mens.csv")

# ---------- 4. Targeting the Womens e-mail by past women's purchases ----------
print("\n=== 4. Womens e-mail: send only to past women's-merchandise buyers? ===")
w = seg[(seg.email == "Womens E-Mail") & (seg.feature == "womens")].copy()
w["incr_spend_total_$"] = w["spend_lift_$"] * w.n_treat
w["emails_share_%"] = w.n_treat / w.n_treat.sum() * 100
w["incr_spend_share_%"] = w["incr_spend_total_$"] / w["incr_spend_total_$"].sum() * 100
print(w[["value", "n_treat", "conv_ctrl_%", "conv_treat_%", "conv_lift_pp", "conv_p", "spend_lift_$",
         "emails_share_%", "incr_spend_share_%"]].round(3).to_string(index=False))
w.to_csv("results/results_targeting_womens.csv", index=False)
