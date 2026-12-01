# Charts for the README. Same code and the same style as the notebook, so the two agree.
# Run from the repo root:  py -3.13 src/charts.py

import pandas as pd
import numpy as np
from plotnine import *

df = pd.read_csv("data/tr_data_22_24.csv")

df["shipping_date"] = pd.to_datetime(df["shipping_date"])
df["invoice_date"] = pd.to_datetime(df["invoice_date"])
df["delay_days"] = (df["invoice_date"] - df["shipping_date"]).dt.days


# Grouping the nine modes into ocean, road and air
family_map = {
    "less_container_load": "Ocean",
    "full_container_load": "Ocean",
    "truck_load": "Road",
    "less_truck_load": "Road",
    "parcel_grund": "Road",
    "other": "Road",
    "exp_air": "Air",
    "std_air": "Air",
    "parcel_air": "Air",
}

df["family"] = df["mode"].map(family_map)
fam_df = df.dropna(subset=["family"])


# Chart 1 - volume against money, as a share of the total
share = fam_df.groupby("family", as_index=False).agg(
    shipments=("usda_invoice_amount", "size"),
    spend=("usda_invoice_amount", "sum"),
)

share["Share of all shipments"] = share["shipments"] / share["shipments"].sum() * 100
share["Share of all freight spend"] = share["spend"] / share["spend"].sum() * 100

composition = share.melt(
    id_vars="family",
    value_vars=["Share of all shipments", "Share of all freight spend"],
    var_name="measure",
    value_name="pct",
)
composition["label"] = (
    composition["family"] + "\n" + composition["pct"].round(0).astype(int).astype(str) + "%"
)

p1 = (
    ggplot(composition, aes(x="measure", y="pct", fill="family"))
    + geom_bar(stat="identity", width=0.45)
    + geom_text(aes(label="label"), position=position_stack(vjust=0.5), color="white", size=10)
    + coord_flip()
    + theme_tufte()
    + labs(
        title="Each Transport Family as a Share of the Total \nRoad Does the Volume, Ocean Does the Money",
        x="",
        y="Share of Total",
        fill="",
        caption="Data :tr_data_22_24.csv ",
    )
    + scale_y_continuous(labels=lambda l: [f"{x:.0f}%" for x in l])
    + scale_fill_manual(values=["#6AAFE0", "#081468", "#4b4de6"])
    + theme(legend_position="top")
    + theme(figure_size=(12, 5))
)

ggsave(p1, filename="charts/mode_share.png", height=5, width=12, units="in", dpi=200)


# Chart 2 - delay and cost on the same picture, one dot per mode
mode_profile = fam_df.groupby("mode", as_index=False).agg(
    median_lag=("delay_days", "median"),
    avg_invoice=("usda_invoice_amount", "mean"),
)

nudge = {
    "less_container_load": (-3, -4200),
    "full_container_load": (-2, -4000),
    "exp_air": (0, 3000),
    "truck_load": (0, 2600),
    "less_truck_load": (3.5, 0),
    "std_air": (0, -2600),
    "parcel_air": (-4, 1600),
    "parcel_grund": (-5, -1600),
    "other": (0, -2600),
}

mode_profile["label_x"] = mode_profile.apply(lambda r: r["median_lag"] + nudge[r["mode"]][0], axis=1)
mode_profile["label_y"] = mode_profile.apply(lambda r: r["avg_invoice"] + nudge[r["mode"]][1], axis=1)

p2 = (
    ggplot(mode_profile, aes(x="median_lag", y="avg_invoice"))
    + geom_point(color="#4b4de6", size=6)
    + geom_text(aes(x="label_x", y="label_y", label="mode"), size=10, color="#333333")
    + theme_tufte()
    + labs(
        title="Slow Modes Are Expensive Modes \nOne Dot per Transportation Mode",
        x="Median Days to Invoice",
        y="Average Invoice Amount",
        caption="Data :tr_data_22_24.csv ",
    )
    + scale_y_continuous(labels=lambda l: [f"${x:,.0f}" for x in l])
    + theme(figure_size=(12, 7))
)

ggsave(p2, filename="charts/mode_profile.png", height=7, width=12, units="in", dpi=200)

print("wrote charts/mode_share.png")
print("wrote charts/mode_profile.png")
print(composition.pivot(index="family", columns="measure", values="pct").round(1).to_string())
