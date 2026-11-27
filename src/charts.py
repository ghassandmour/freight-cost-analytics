import sys, os
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, os.path.dirname(__file__))
from viz_style import apply, finish, SEQ, CAT, GRAY_RULE, GRAY_NOTE, INK

apply()
d = pd.read_csv("data/tr_data_22_24.csv")
d["shipping_date"] = pd.to_datetime(d.shipping_date)
d["invoice_date"] = pd.to_datetime(d.invoice_date)
d["lag"] = (d.invoice_date - d.shipping_date).dt.days
d = d[d.lag >= 0]
total = d.usda_invoice_amount.sum()

# ── chart 1: the accrual exposure curve ─────────────────────────────────────
days = np.arange(0, 121)
pct = [100 * d.loc[d.lag > n, "usda_invoice_amount"].sum() / total for n in days]

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(days, pct, color=SEQ[1], lw=2.4, zorder=3)
ax.fill_between(days, pct, color=SEQ[1], alpha=.12, zorder=2)

at30 = 100 * d.loc[d.lag > 30, "usda_invoice_amount"].sum() / total
ax.axvline(30, color=GRAY_RULE, lw=1.6, ls="--", zorder=4)
ax.scatter([30], [at30], color=CAT[1], s=70, zorder=5)
ax.annotate(f"At the 30-day close,\n{at30:.0f}% of spend is still uninvoiced",
            xy=(31, at30), xytext=(45, 74), color=INK, fontsize=12,
            arrowprops=dict(arrowstyle="-", color=GRAY_NOTE, lw=1))

ax.set_xlim(0, 120)
ax.set_ylim(0, 102)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0f}%"))
ax.set_ylabel("Share of Freight Spend Not Yet Invoiced")
ax.set_xlabel("Days Since Shipment")
finish(fig, ax,
       "Freight Spend Visibility After Shipment",
       "More Than Half the Month's Cost Is Invisible at Close",
       source="Data : tr_data_22_24.csv · 208,799 shipments · $2.67B total spend")
fig.savefig("charts/accrual_exposure.png", dpi=170)
plt.close(fig)

# ── chart 2: where the exposure sits ────────────────────────────────────────
m = (d.groupby("mode")
       .agg(spend=("usda_invoice_amount", "sum"), median_lag=("lag", "median"))
       .assign(spend_m=lambda x: x.spend / 1e6)
       .sort_values("spend_m", ascending=False))

fig, ax = plt.subplots(figsize=(10, 5.8))
ocean = m.index.isin(["less_container_load", "full_container_load"])
ax.scatter(m.median_lag[ocean], m.spend_m[ocean], s=190,
           color=CAT[1], zorder=4, edgecolors="white", linewidths=.8,
           label="Ocean freight")
ax.scatter(m.median_lag[~ocean], m.spend_m[~ocean], s=130,
           color=SEQ[1], zorder=3, edgecolors="white", linewidths=.8,
           label="Air, road and parcel")

# label only the modes that carry real spend; the rest cluster and collide
offsets = {
    "less_container_load": (11, -4),
    "full_container_load": (11, -4),
    "less_truck_load":     (11, -2),
    "truck_load":          (11, 8),
    "exp_air":             (11, -16),
}
for name, (dx, dy) in offsets.items():
    r = m.loc[name]
    ax.annotate(name.replace("_", " "), xy=(r.median_lag, r.spend_m),
                xytext=(dx, dy), textcoords="offset points",
                color=INK, fontsize=11,
                ha="left" if dx > 0 else "right")

ax.annotate("std air, parcel and other:\nunder $30M each, invoiced within 8 days",
            xy=(4, 15), xytext=(14, 300), color=INK, fontsize=11,
            arrowprops=dict(arrowstyle="-", color=GRAY_NOTE, lw=1))

ax.set_xlim(-4, 72)
ax.set_ylim(-70, 1600)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"${v:,.0f}M"))
ax.set_ylabel("Total Spend, 2022-2024")
ax.set_xlabel("Median Days From Shipment to Invoice")
finish(fig, ax,
       "Spend and Invoice Lag by Transportation Mode",
       "The Two Slowest-Invoicing Modes Carry 84% of the Spend",
       source="Data : tr_data_22_24.csv · 208,799 shipments")
fig.savefig("charts/spend_vs_lag_by_mode.png", dpi=170)
plt.close(fig)

# ── chart 3: seasonality, in the original three-year form ───────────────────
d["year"] = d.shipping_date.dt.year
d["month"] = d.shipping_date.dt.month
pv = d.pivot_table(index="month", columns="year",
                   values="usda_invoice_amount", aggfunc="sum") / 1e6

fig, ax = plt.subplots(figsize=(10, 5.8))
for colour, year in zip(SEQ, sorted(pv.columns)):
    ax.plot(pv.index, pv[year], color=colour, lw=2.2, label=str(year), zorder=3)

ax.axvline(11, color=GRAY_RULE, lw=1.4, ls="--", zorder=2)
ax.annotate("Spend collapses in December\nacross all three years",
            xy=(11.5, 60), xytext=(6.6, 118), color=INK, fontsize=11.5,
            arrowprops=dict(arrowstyle="-", color=GRAY_NOTE, lw=1))

ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"])
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"${v:,.0f}M"))
ax.set_ylabel("Freight Spend")
ax.set_xlabel("Month Shipped")
finish(fig, ax,
       "Monthly Freight Spend by Year",
       "Spend Builds to a November Peak, Then Drops by Half",
       source="Data : tr_data_22_24.csv",
       legend_title="Year")
fig.savefig("charts/seasonality.png", dpi=170)
plt.close(fig)

print("3 charts written")
