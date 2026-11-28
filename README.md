# Manufacturing performance dashboard

Which coated-fabric orders protect gross margin, and how efficiently does the coating line run? This Power BI portfolio uses a small, synthetic ERP and CRM dataset with an invoice, credit note, shift, daily stock balances and changing sales opportunities. The short window makes each result reproducible by hand.

![Reconciled manufacturing KPI figures for 1–2 April 2026](docs/kpi-preview.png)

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
