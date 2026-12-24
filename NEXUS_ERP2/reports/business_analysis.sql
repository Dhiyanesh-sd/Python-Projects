-- 1. Top five customers

SELECT c.customer_name,
       SUM(s.total_amount) AS total_purchase
FROM customers c
JOIN sales_orders s
ON c.customer_id = s.customer_id
GROUP BY c.customer_id
ORDER BY total_purchase DESC
LIMIT 5;


-- 2. Highest revenue product category

SELECT c.category_name,
       SUM(si.total) AS revenue
FROM categories c
JOIN products p ON c.category_id = p.category_id
JOIN sales_items si ON p.product_id = si.product_id
GROUP BY c.category_id
ORDER BY revenue DESC
LIMIT 1;


-- 3. Monthly sales growth

WITH monthly AS (
    SELECT
        strftime('%Y-%m', order_date) AS month,
        SUM(total_amount) AS revenue
    FROM sales_orders
    WHERE status != 'Cancelled'
    GROUP BY month
)
SELECT
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS previous_revenue,
    ROUND(
        100.0 * (
            revenue - LAG(revenue) OVER (ORDER BY month)
        ) / NULLIF(
            LAG(revenue) OVER (ORDER BY month), 0
        ), 2
    ) AS growth_percentage
FROM monthly;


-- 4. Products below minimum stock

SELECT *
FROM products
WHERE stock_quantity < minimum_stock;


-- 5. Employees performing above department average

SELECT e.first_name,
       e.last_name,
       e.performance,
       d.department_name
FROM employees e
JOIN departments d
ON e.department_id = d.department_id
WHERE e.performance > (
    SELECT AVG(e2.performance)
    FROM employees e2
    WHERE e2.department_id = e.department_id
);


-- 6. Departments with highest payroll expenditure

SELECT d.department_name,
       SUM(p.net_salary) AS payroll_expense
FROM departments d
JOIN employees e
ON d.department_id = e.department_id
JOIN payroll p
ON e.employee_id = p.employee_id
GROUP BY d.department_id
ORDER BY payroll_expense DESC;


-- 7. Project budget utilization

SELECT
    p.project_name,
    p.budget,
    COALESCE(SUM(ex.amount), 0) AS expenditure,
    ROUND(
        100.0 * COALESCE(SUM(ex.amount), 0)
        / NULLIF(p.budget, 0), 2
    ) AS utilization_percentage
FROM projects p
LEFT JOIN expenses ex
ON p.project_id = ex.project_id
GROUP BY p.project_id;


-- 8. Suppliers with highest purchase volume

SELECT
    s.supplier_name,
    SUM(po.total_amount) AS purchase_volume
FROM suppliers s
JOIN purchase_orders po
ON s.supplier_id = po.supplier_id
WHERE po.status = 'Received'
GROUP BY s.supplier_id
ORDER BY purchase_volume DESC;


-- 9. Customers who have not purchased recently

SELECT
    c.customer_name,
    MAX(s.order_date) AS last_purchase
FROM customers c
LEFT JOIN sales_orders s
ON c.customer_id = s.customer_id
GROUP BY c.customer_id
HAVING last_purchase IS NULL
    OR last_purchase < date('now', '-90 days');


-- 10. Consolidated employee, department,
-- project and task report

SELECT
    e.employee_code,
    e.first_name,
    d.department_name,
    p.project_name,
    t.task_name,
    t.status
FROM employees e
LEFT JOIN departments d
ON e.department_id = d.department_id
LEFT JOIN project_assignments pa
ON e.employee_id = pa.employee_id
LEFT JOIN projects p
ON pa.project_id = p.project_id
LEFT JOIN tasks t
ON e.employee_id = t.employee_id
AND p.project_id = t.project_id;


-- 11. Outstanding customer payments

SELECT
    i.invoice_number,
    c.customer_name,
    i.invoice_amount -
    COALESCE(SUM(pay.amount), 0) AS outstanding
FROM invoices i
JOIN sales_orders so
ON i.order_id = so.order_id
JOIN customers c
ON so.customer_id = c.customer_id
LEFT JOIN payments pay
ON i.invoice_id = pay.invoice_id
GROUP BY i.invoice_id
HAVING outstanding > 0;


-- 12. Monthly simplified profit and loss

SELECT
    strftime('%Y-%m', s.order_date) AS month,
    SUM(s.total_amount) AS revenue
FROM sales_orders s
WHERE s.status != 'Cancelled'
GROUP BY month
ORDER BY month;


-- 13. Products with high sales and low stock

SELECT
    p.product_name,
    p.stock_quantity,
    SUM(si.quantity) AS units_sold
FROM products p
JOIN sales_items si
ON p.product_id = si.product_id
GROUP BY p.product_id
HAVING SUM(si.quantity) > 10
AND p.stock_quantity < p.minimum_stock;


-- 14. Projects exceeding budget

SELECT
    p.project_name,
    p.budget,
    SUM(e.amount) AS expenditure
FROM projects p
JOIN expenses e
ON p.project_id = e.project_id
GROUP BY p.project_id
HAVING expenditure > p.budget;


-- 15. Department expenditure percentage

WITH department_expense AS (
    SELECT
        d.department_id,
        d.department_name,
        COALESCE(SUM(pay.net_salary), 0) AS expense
    FROM departments d
    LEFT JOIN employees e
    ON d.department_id = e.department_id
    LEFT JOIN payroll pay
    ON e.employee_id = pay.employee_id
    GROUP BY d.department_id
)
SELECT
    department_name,
    expense,
    ROUND(
        100.0 * expense /
        NULLIF(SUM(expense) OVER (), 0),
        2
    ) AS percentage
FROM department_expense;