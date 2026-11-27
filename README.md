# Freight Cost Analytics

**At the 30-day month-end close, 56% of freight spend has not yet been invoiced — $1.49B of $2.67B. Forecasting freight cost is hard because more than half the bill hasn't arrived.**

Analysis of 208,799 shipments across nine transportation modes, three regions and five manufacturing sites, 2022–2024.

![Freight spend visibility after shipment](charts/accrual_exposure.png)

---

## The problem

Freight invoices arrive long after the goods move. That gap is what makes transportation cost impossible to budget against: at any month-end, finance is closing the books on a number that is mostly still unknown.

| Days after shipment | Spend still uninvoiced |
|---|---|
| 15 | 73.8% ($1.97B) |
| **30** | **55.9% ($1.49B)** |
| 45 | 40.6% ($1.08B) |
| 60 | 26.0% ($0.69B) |
| 90 | 12.9% ($0.35B) |

Median lag is 12 days, but the mean is 20.6 and the 90th percentile is 53. The distribution has a long tail, and the tail is where the money is.

## Where the exposure actually sits

![Spend and invoice lag by mode](charts/spend_vs_lag_by_mode.png)

The lag is not spread evenly across the network. It is concentrated almost entirely in ocean freight.

| Mode | Spend | Share | Median lag | P90 lag |
|---|---|---|---|---|
| Less-than-container load | $1,390M | 52.1% | **60 days** | 108 days |
| Full container load | $853M | 32.0% | 31 days | 54 days |
| Truck load | $129M | 4.8% | 11 days | 19 days |
| Express air | $129M | 4.8% | 4 days | 7 days |
| Less-than-truck load | $127M | 4.8% | 18 days | 32 days |
| Standard air, parcel, other | $40M | 1.5% | 1–8 days | ≤13 days |

**Two modes carry 84% of the spend and have the two longest invoice lags.** Everything that moves by air, road or parcel invoices within three weeks and accounts for roughly a sixth of the money.

That reframes the problem. This is not a general accounts-payable issue requiring a network-wide fix — it is an ocean freight accrual problem. An accrual model covering LCL and FCL alone would account for 84% of the exposure, and LCL on its own covers half.

## Seasonality

![Monthly freight spend by year](charts/seasonality.png)

Spend climbs steadily from January to a November peak, then falls by roughly half in December — the same shape in all three years. Spend also grew substantially across the period: January went from $28.8M in 2022 to $59.0M in 2024.

The combination matters for accrual: the largest uninvoiced balance sits on the books precisely when volume peaks, and the 60-day LCL lag means November shipments are still landing as invoices well into the following year.

## Regional split

| Region | Shipments | Spend | Avg per shipment | Median lag |
|---|---|---|---|---|
| AMER | 101,886 | $1,297M | $12,725 | 12 days |
| APAC | 54,634 | $701M | $12,839 | 12 days |
| EMEA | 52,279 | $670M | $12,822 | 12 days |

Lag and average cost are effectively identical across regions. The variation is in mode mix and volume, not geography — which is further evidence that the fix belongs at mode level.

## Data quality

| Issue | Rows | Treatment |
|---|---|---|
| Missing division | 22,956 | Kept — no pattern found against cost, mode or region, and dropping 11% of records to tidy one dimension would bias the spend totals |
| Missing site | 8,250 | Kept, same reasoning |
| Missing mode | 642 | Kept; excluded only from the mode-level breakdown |
| Negative invoice lag | handful | Dropped — an invoice cannot precede its shipment |

## What's in here

- `notebooks/` — exploratory analysis: invoice lag construction, null investigation, mode and region breakdowns
- `power BI/` — interactive dashboard with full ETL and data model: overview metrics, delay analysis by mode and region, time-series with seasonality
- `video/` — walkthrough of the dashboard
- `src/charts.py` — the three charts above
- `data/` — the transportation extract

## Stack

Python · pandas · plotnine · Power BI

---

**Ghassan Al-Dmour** — M.S. Supply Chain Analytics, CSU San Marcos
[LinkedIn](https://www.linkedin.com/in/ghassan-al-dmour-97b096315) · ghassandmour@gmail.com
