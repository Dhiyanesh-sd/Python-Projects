-- Table, view and index definitions
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS roles (
    role_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS permissions (
    permission_id INTEGER PRIMARY KEY AUTOINCREMENT,
    permission_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role_id INTEGER NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(role_id) REFERENCES roles(role_id)
);

CREATE TABLE IF NOT EXISTS departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_code TEXT UNIQUE NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    department_id INTEGER,
    designation TEXT,
    salary REAL NOT NULL CHECK(salary >= 0),
    joining_date TEXT,
    performance REAL DEFAULT 0,
    FOREIGN KEY(department_id)
        REFERENCES departments(department_id)
);

CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT CHECK(status IN
        ('Present','Absent','Late','Leave')),
    UNIQUE(employee_id, attendance_date),
    FOREIGN KEY(employee_id)
        REFERENCES employees(employee_id)
);

CREATE TABLE IF NOT EXISTS leave_requests (
    leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY(employee_id)
        REFERENCES employees(employee_id)
);

CREATE TABLE IF NOT EXISTS payroll (
    payroll_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    payroll_month TEXT NOT NULL,
    basic_salary REAL NOT NULL,
    payable_days INTEGER NOT NULL,
    deductions REAL DEFAULT 0,
    net_salary REAL NOT NULL,
    UNIQUE(employee_id, payroll_month),
    FOREIGN KEY(employee_id)
        REFERENCES employees(employee_id)
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    address TEXT,
    category TEXT DEFAULT 'Regular',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    address TEXT
);

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    category_id INTEGER,
    supplier_id INTEGER,
    purchase_price REAL NOT NULL CHECK(purchase_price >= 0),
    selling_price REAL NOT NULL CHECK(selling_price >= 0),
    stock_quantity INTEGER DEFAULT 0 CHECK(stock_quantity >= 0),
    minimum_stock INTEGER DEFAULT 5,
    FOREIGN KEY(category_id)
        REFERENCES categories(category_id),
    FOREIGN KEY(supplier_id)
        REFERENCES suppliers(supplier_id)
);

CREATE TABLE IF NOT EXISTS inventory_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    reference TEXT,
    transaction_date TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(product_id)
        REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS purchase_orders (
    purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER NOT NULL,
    order_number TEXT UNIQUE NOT NULL,
    total_amount REAL DEFAULT 0,
    status TEXT DEFAULT 'Pending',
    order_date TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(supplier_id)
        REFERENCES suppliers(supplier_id)
);

CREATE TABLE IF NOT EXISTS purchase_items (
    purchase_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    purchase_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    unit_price REAL NOT NULL,
    FOREIGN KEY(purchase_id)
        REFERENCES purchase_orders(purchase_id),
    FOREIGN KEY(product_id)
        REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS sales_orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    order_number TEXT UNIQUE NOT NULL,
    subtotal REAL NOT NULL,
    discount REAL DEFAULT 0,
    tax REAL DEFAULT 0,
    total_amount REAL NOT NULL,
    status TEXT DEFAULT 'Completed',
    order_date TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id)
        REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS sales_items (
    sales_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    total REAL NOT NULL,
    FOREIGN KEY(order_id)
        REFERENCES sales_orders(order_id),
    FOREIGN KEY(product_id)
        REFERENCES products(product_id)
);

CREATE TABLE IF NOT EXISTS invoices (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT UNIQUE NOT NULL,
    order_id INTEGER NOT NULL,
    invoice_amount REAL NOT NULL,
    invoice_date TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(order_id)
        REFERENCES sales_orders(order_id)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER,
    payment_type TEXT NOT NULL,
    amount REAL NOT NULL CHECK(amount > 0),
    payment_method TEXT DEFAULT 'Cash',
    payment_date TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(invoice_id)
        REFERENCES invoices(invoice_id)
);

CREATE TABLE IF NOT EXISTS projects (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL,
    budget REAL NOT NULL CHECK(budget >= 0),
    start_date TEXT,
    end_date TEXT,
    status TEXT DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS project_assignments (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    FOREIGN KEY(project_id)
        REFERENCES projects(project_id),
    FOREIGN KEY(employee_id)
        REFERENCES employees(employee_id)
);

CREATE TABLE IF NOT EXISTS tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    employee_id INTEGER,
    task_name TEXT NOT NULL,
    deadline TEXT,
    priority TEXT DEFAULT 'Medium',
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY(project_id)
        REFERENCES projects(project_id),
    FOREIGN KEY(employee_id)
        REFERENCES employees(employee_id)
);

CREATE TABLE IF NOT EXISTS expenses (
    expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER,
    description TEXT NOT NULL,
    amount REAL NOT NULL CHECK(amount >= 0),
    expense_date TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(project_id)
        REFERENCES projects(project_id)
);

CREATE TABLE IF NOT EXISTS activity_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id)
        REFERENCES users(user_id)
);

CREATE INDEX IF NOT EXISTS idx_employee_department
ON employees(department_id);

CREATE INDEX IF NOT EXISTS idx_product_category
ON products(category_id);

CREATE INDEX IF NOT EXISTS idx_sales_customer
ON sales_orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_attendance_date
ON attendance(attendance_date);

CREATE INDEX IF NOT EXISTS idx_payment_invoice
ON payments(invoice_id);

CREATE VIEW IF NOT EXISTS low_stock_products AS
SELECT product_id, product_name,
       stock_quantity, minimum_stock
FROM products
WHERE stock_quantity < minimum_stock;

CREATE VIEW IF NOT EXISTS customer_sales_summary AS
SELECT
    c.customer_id,
    c.customer_name,
    COUNT(s.order_id) AS total_orders,
    COALESCE(SUM(s.total_amount), 0) AS total_spending
FROM customers c
LEFT JOIN sales_orders s
ON c.customer_id = s.customer_id
GROUP BY c.customer_id;