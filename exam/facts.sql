-- Step 2. From raw shop lines to the true numbers.
-- Every number in the exam comes from this file, so this is the part to trust and to check.

-- 1) Clean lines. One row = one product on one invoice.
CREATE OR REPLACE TABLE lines AS
SELECT DISTINCT                                   -- the raw file repeats some rows exactly
    InvoiceNo                                AS invoice,
    StockCode                                AS product_code,
    Country                                  AS country,
    CAST(Quantity AS INTEGER)                AS quantity,
    CAST(UnitPrice AS DOUBLE)                AS unit_price,
    strptime(InvoiceDate, '%m/%d/%Y %H:%M')  AS invoice_time,
    Description                              AS description,
    CustomerID                               AS customer_id,
    InvoiceNo LIKE 'C%'                      AS is_cancelled   -- the shop marks cancellations with a C
FROM raw
WHERE CAST(UnitPrice AS DOUBLE) > 0                -- free samples and bad-debt corrections
  AND regexp_full_match(InvoiceNo, 'C?[0-9]+')     -- 3 odd invoices start with the letter A
  AND ((InvoiceNo LIKE 'C%') = (CAST(Quantity AS INTEGER) < 0));  -- cancelled <=> negative

-- 2) One row = one order. This is where double counting is avoided.
CREATE OR REPLACE TABLE orders AS
SELECT
    t.territory,
    l.country,
    'Q' || quarter(invoice_time) || ' ' || year(invoice_time) AS quarter,
    invoice,
    is_cancelled,
    COUNT(*)                         AS line_count,
    SUM(ABS(quantity))               AS units,
    SUM(ABS(quantity) * unit_price)  AS value
FROM lines l
JOIN territories t USING (country)
GROUP BY ALL;

-- 3) One row = one territory in one quarter.
-- Why ROUND(..., 2)? Computers add decimals with tiny errors, and the error can change from run to run.
-- France in Q2 2011 is exactly 39484.50, so it was sometimes written 39,484 and sometimes 39,485.
CREATE OR REPLACE TABLE territory_facts AS
SELECT
    territory,
    quarter,
    ROUND(SUM(value) FILTER (NOT is_cancelled), 2)                  AS revenue,
    COUNT(*)        FILTER (NOT is_cancelled)                       AS orders,
    SUM(units)      FILTER (NOT is_cancelled)                       AS units,
    ROUND(SUM(value) FILTER (NOT is_cancelled), 2)
        / COUNT(*)  FILTER (NOT is_cancelled)                       AS avg_order_value,
    COUNT(*)        FILTER (is_cancelled)                           AS cancelled_orders,
    100.0 * COUNT(*) FILTER (is_cancelled) / COUNT(*)               AS cancel_rate_pct,
    SUM(line_count) FILTER (NOT is_cancelled)                       AS invoice_lines  -- only used to plant double counting
FROM orders
GROUP BY ALL;

-- 4) One row = one country in one quarter.
CREATE OR REPLACE TABLE country_facts AS
SELECT territory, country, quarter,
       ROUND(SUM(value) FILTER (NOT is_cancelled), 2) AS revenue
FROM orders
GROUP BY ALL;
