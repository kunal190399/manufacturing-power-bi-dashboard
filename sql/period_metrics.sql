-- Both parameters are inclusive YYYYMMDD integer date keys.
WITH invoices AS (
    SELECT sum(SalesGBP) AS sales, sum(CostGBP) AS cost
    FROM FactInvoice WHERE DateKey BETWEEN :start AND :end
), opportunities AS (
    SELECT *, row_number() OVER (PARTITION BY Deal ORDER BY DateKey DESC) AS recency
    FROM FactOpportunity WHERE DateKey <= :end
), daily_stock AS (
    SELECT DateKey, sum(ClosingCostGBP) AS closing_cost
    FROM FactStock WHERE DateKey BETWEEN :start AND :end GROUP BY DateKey
), shifts AS (
    SELECT sum(1.0 * FirstPassM / nullif(IdealMetresPerMin, 0)) AS ideal_good_minutes,
           sum(PlannedMin) AS planned_minutes, sum(FirstPassM) AS good, sum(InputM) AS input
    FROM FactShift WHERE DateKey BETWEEN :start AND :end
)
SELECT 100.0 * (sales - cost) / nullif(sales, 0) AS gross_margin_pct,
       (SELECT coalesce(sum(ValueGBP * Probability), 0)
        FROM opportunities WHERE recency = 1 AND Status = 'open') AS pipeline_gbp,
       1.0 * cost / nullif((SELECT avg(closing_cost) FROM daily_stock), 0) AS inventory_turns,
       100.0 * ideal_good_minutes / nullif(planned_minutes, 0) AS oee_pct,
       100.0 * good / nullif(input, 0) AS yield_pct
FROM invoices CROSS JOIN shifts;
