from database import connection as db

def show_dashboard():
    import matplotlib.pyplot as plt
    one = lambda q: db.run(q).fetchone()[0]
    text = "   ".join(f"{k}: {one(q)}" for k, q in {
        "Customers": "SELECT COUNT(*) FROM customers",
        "Employees": "SELECT COUNT(*) FROM employees",
        "Active": "SELECT COUNT(*) FROM service_requests WHERE resolved IS NULL",
        "Completed": "SELECT COUNT(*) FROM service_requests WHERE resolved IS NOT NULL",
        "Stock value": "SELECT IFNULL(SUM(price*stock),0) FROM products",
        "Outstanding": "SELECT IFNULL(SUM(due),0) FROM balances"}.items())
    charts = {
        "Revenue by month": "SELECT strftime('%Y-%m',at),SUM(amount) FROM payments GROUP BY 1",
        "Tickets by department": """SELECT d.name,COUNT(*) FROM service_requests s
            JOIN employees e ON e.id=s.employee_id JOIN departments d ON d.id=e.dept_id GROUP BY d.id"""}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, (title, sql) in zip(axes, charts.items()):
        rows = db.run(sql).fetchall()
        ax.bar([r[0] for r in rows], [r[1] for r in rows])
        ax.set_title(title)
    fig.suptitle(text, fontsize=9)
    plt.show()
