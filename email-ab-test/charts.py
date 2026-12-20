"""Charts for the email A/B test. Run after analysis.py:  python charts.py  (writes figures/*.png)"""
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 13})
BLUE, ORANGE, GREY = "#2f6db5", "#e07b39", "#9aa3ad"

df = pd.read_csv("data/hillstrom.csv")

# 1. Conversion rate by group, with 95% confidence intervals
groups = ["No E-Mail", "Womens E-Mail", "Mens E-Mail"]
rates, lo, hi = [], [], []
for g in groups:
    s = df[df.segment == g].conversion
    l, h = proportion_confint(s.sum(), len(s), method="wilson")
    rates.append(s.mean() * 100)
    lo.append(s.mean() * 100 - l * 100)
    hi.append(h * 100 - s.mean() * 100)
fig, ax = plt.subplots(figsize=(7, 4.2))
bars = ax.bar(["No email\n(control)", "Women's email", "Men's email"], rates, yerr=[lo, hi], capsize=6,
              color=[GREY, ORANGE, BLUE], width=0.6)
for b, r, h in zip(bars, rates, hi):
    ax.text(b.get_x() + b.get_width() / 2, r + h + 0.04, f"{r:.2f}%", ha="center", fontweight="bold")
ax.set_ylabel("Conversion rate (2 weeks)")
ax.set_ylim(0, max(rates) * 1.35)
ax.set_title("The men's email more than doubled conversion")
ax.text(0, -0.2, "64,000 customers randomly split into three groups. Bars show 95% confidence intervals.",
        transform=ax.transAxes, fontsize=9, color="#555")
fig.tight_layout()
fig.savefig("figures/conversion_by_group.png", dpi=180)

# 2. Women's email: lift for past buyers of women's items vs. everyone else
w = pd.read_csv("results/results_targeting_womens.csv")
w["label"] = w["value"].map({0: "Never bought\nwomen's items", 1: "Past buyers of\nwomen's items"})
fig, ax = plt.subplots(figsize=(7, 4.2))
x = np.arange(len(w))
ax.bar(x - 0.18, w["conv_ctrl_%"], 0.36, label="No email", color=GREY)
ax.bar(x + 0.18, w["conv_treat_%"], 0.36, label="Women's email", color=ORANGE)
for i, r in w.iterrows():
    sig = "significant" if r.conv_p < 0.05 else "not significant"
    ax.text(i, max(r["conv_ctrl_%"], r["conv_treat_%"]) + 0.08, f"+{r.conv_lift_pp:.2f} pp ({sig})",
            ha="center", fontsize=10)
ax.set_xticks(x, w["label"])
ax.set_ylabel("Conversion rate (2 weeks)")
ax.set_ylim(0, w["conv_treat_%"].max() * 1.45)
ax.legend(frameon=False, loc="upper left")
ax.set_title("The women's email only worked on past buyers")
fig.tight_layout()
fig.savefig("figures/womens_email_by_past_purchase.png", dpi=180)

# 3. Targeting: share of added spend kept vs. share of emails sent
share_sent = w.loc[w.value == 1, "emails_share_%"].item()
share_kept = w.loc[w.value == 1, "incr_spend_share_%"].item()
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.barh(["Emails sent", "Added spend kept"], [share_sent, share_kept], color=[GREY, ORANGE], height=0.5)
ax.barh(["Emails sent", "Added spend kept"], [100, 100], color="none", edgecolor="#ccc", height=0.5)
for y, v in enumerate([share_sent, share_kept]):
    ax.text(v + 1.5, y, f"{v:.0f}%", va="center", fontweight="bold")
ax.set_xlim(0, 110)
ax.set_xlabel("% of sending the women's email to everyone")
fig.suptitle(f"Past buyers only: {share_kept:.0f}% of the added spend for {share_sent:.0f}% of the emails",
             fontweight="bold", fontsize=13)
fig.tight_layout()
fig.savefig("figures/targeting_womens_email.png", dpi=180)
print("Saved figures/conversion_by_group.png, womens_email_by_past_purchase.png, targeting_womens_email.png")
