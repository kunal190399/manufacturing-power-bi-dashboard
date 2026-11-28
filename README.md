# Manufacturing performance dashboard

Which coated-fabric orders protect gross margin, and how efficiently does the coating line run? This Power BI portfolio uses a small, synthetic ERP and CRM dataset with an invoice, credit note, shift, daily stock balances and changing sales opportunities. The short window makes each result reproducible by hand.

## Dashboard gallery

These three previews use the page layouts in the published PBIX files and the reconciled data for **1–2 April 2026**. The combined **Manufacturing Dashboard** contains all three pages. The standalone commercial and operations reports use the same detail pages.

### Executive overview · Manufacturing Dashboard

![Executive overview showing five KPIs, invoice sales and cost by product, line utilisation and daily stock value](docs/dashboards/executive-overview.png)

Read the cards together: gross margin is **40%** after the credit note, while **£4,000** remains in the weighted sales pipeline at the cutoff. The two stock balances, £500 and £580, explain the **1.0 inventory turn**: £540 in invoiced cost divided by £540 in average stock.

### Sales and margin · Commercial Performance

![Sales and margin page showing the invoice, credit note and opportunity snapshots behind the margin and pipeline cards](docs/dashboards/sales-and-margin.png)

The £100 credit reduces the £1,000 invoice to **£900 net sales** and reverses £60 of the original £600 cost. The resulting £360 gross profit gives the 40% margin. In the CRM table, deal A’s latest open snapshot contributes £8,000 × 50% = **£4,000**. Move the end date to 3 April in Power BI to see pipeline drop to **£0** when the deal closes.

### Line performance · Manufacturing Operations

![Line performance page showing OEE, production yield, inventory turns, coating output and shift detail](docs/dashboards/line-performance.png)

The line produced **720 first-pass good metres** from 800 input metres, giving **90% yield**. At its ideal speed of two metres per minute, that good output represents 360 minutes of the 480 planned, giving **75% OEE**. The shift table records another 12 metres recovered through rework.

<details>
<summary>Power BI Desktop screenshot from the four-KPI build</summary>

![Earlier Power BI Desktop canvas with gross margin, production yield, OEE and inventory turns](docs/dashboards/desktop-checkpoint.png)

This native capture shows the report during development, before the weighted pipeline card and the two detail pages were added. The three finished-page images above are rendered previews.

</details>

## Open a report

Download the raw PBIX from the file page and open it in Power BI Desktop. The reports include imported data.

| Report | Contents |
|---|---|
| [Manufacturing Dashboard](reports/Manufacturing_Dashboard.pbix) | Three pages covering the executive overview, sales and margin, and line performance. |
| [Commercial Performance](reports/Commercial_Performance.pbix) | Invoice and credit detail, product margin, and CRM history. |
| [Manufacturing Operations](reports/Manufacturing_Operations.pbix) | Line output, first-pass yield, OEE, inventory turns and shift reconciliation. |

On the executive page, right-click a product in the invoice chart and select **Drill through → Sales and margin** to investigate the invoice lines. Product selection here filters invoices. Opportunities use their own product field in this sample model. Each page has a local reporting-period slicer.

## Reconcile the management decision

Use **1–2 April 2026**. The invoice and credit net to £900 sales and £540 cost, leaving 40% gross margin. Deal A contributes £8,000 × 50% to weighted pipeline. Extend the executive slicer through **3 April** and pipeline falls to zero because the last open opportunity closes. A sales manager should move that deal out of the open forecast. Its won status alone does not establish invoiced revenue.

The coating shift processed 800 input metres and achieved 720 first-pass good metres, giving 90% yield. At the ideal speed of two metres per minute, the good output represents 360 of the 480 planned minutes, giving 75% OEE. The 12 recovered metres are tracked separately. Stock closes at £500 and £580 on the two days. Period inventory turns are £540 cost divided by £540 average stock, or 1.0. Stock coverage ends on 2 April.

## Refresh and handover

1. Extract or clone the whole repository. Keep the eight source files together under `data/`.
2. For Power BI refresh, open **Transform data → Data source settings → Data sources in current file** and change each original CSV path to its matching file in your copy of `data/`. If a query has an explicit file path in its Source step, edit that step. Apply and refresh. Repeat this path setup for each standalone PBIX you use.
3. The embedded model carries DimDate, FactInvoice, FactOpportunity, FactShift and FactStock. The SQLite build uses all eight extracts, including product, customer and line lookups. Run these commands from the repository root with Python 3.12:

```sh
python scripts/check_model.py
python scripts/refresh.py manufacturing.db
python scripts/check_release.py
```

The refresh loads typed SQLite tables, checks primary and foreign keys, and replaces the output database after a successful load. The checker verifies repeated refreshes, as-of pipeline selection, all five reference KPIs and PBIX report structure. A Desktop visual and interaction check is still required on the target Windows installation.

[Read the build walkthrough](POWER-BI-WALKTHROUGH.md) · [Review the SQL measures](sql/period_metrics.sql) · [View the original roadmap](ROADMAP.md)
