CREATE TABLE IF NOT EXISTS roles(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS permissions(id INTEGER PRIMARY KEY, role_id INT REFERENCES roles, action TEXT NOT NULL, UNIQUE(role_id,action));
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role_id INT NOT NULL REFERENCES roles);
CREATE TABLE IF NOT EXISTS departments(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY, user_id INT UNIQUE REFERENCES users, dept_id INT REFERENCES departments, name TEXT NOT NULL, salary REAL CHECK(salary>=0), available INT DEFAULT 1);
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT UNIQUE NOT NULL, type TEXT DEFAULT 'General');
CREATE TABLE IF NOT EXISTS service_requests(id INTEGER PRIMARY KEY, customer_id INT NOT NULL REFERENCES customers, employee_id INT REFERENCES employees,
  description TEXT NOT NULL, priority TEXT CHECK(priority IN ('Low','Medium','High','Critical')),
  status TEXT DEFAULT 'Open' CHECK(status IN ('Open','Assigned','In Progress','Resolved','Closed')),
  created TEXT DEFAULT CURRENT_TIMESTAMP, deadline TEXT, resolved TEXT, resolution TEXT);
CREATE TABLE IF NOT EXISTS ticket_history(id INTEGER PRIMARY KEY, ticket_id INT REFERENCES service_requests, status TEXT, note TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS task_assignments(id INTEGER PRIMARY KEY, ticket_id INT REFERENCES service_requests, employee_id INT REFERENCES employees, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, price REAL CHECK(price>=0), stock INT DEFAULT 0 CHECK(stock>=0), min_stock INT DEFAULT 5);
CREATE TABLE IF NOT EXISTS inventory_transactions(id INTEGER PRIMARY KEY, product_id INT REFERENCES products, ticket_id INT REFERENCES service_requests, qty INT NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY, name TEXT NOT NULL, status TEXT DEFAULT 'Available', employee_id INT REFERENCES employees);
CREATE TABLE IF NOT EXISTS maintenance_records(id INTEGER PRIMARY KEY, asset_id INT REFERENCES assets, note TEXT, cost REAL CHECK(cost>=0), at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS invoices(id INTEGER PRIMARY KEY, ticket_id INT UNIQUE REFERENCES service_requests, total REAL NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS invoice_items(id INTEGER PRIMARY KEY, invoice_id INT REFERENCES invoices, label TEXT, qty INT, price REAL);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, invoice_id INT REFERENCES invoices, amount REAL CHECK(amount>0), at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS attendance(employee_id INT REFERENCES employees, day TEXT DEFAULT CURRENT_DATE, UNIQUE(employee_id,day));
CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY, user_id INT REFERENCES users, message TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS activity_logs(id INTEGER PRIMARY KEY, user_id INT REFERENCES users, action TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS customer_feedback(id INTEGER PRIMARY KEY, ticket_id INT UNIQUE REFERENCES service_requests, rating INT CHECK(rating BETWEEN 1 AND 5), comment TEXT);
CREATE INDEX IF NOT EXISTS idx_ticket_status ON service_requests(status);
CREATE VIEW IF NOT EXISTS balances AS SELECT i.id, i.ticket_id, i.total,
  ROUND(i.total - IFNULL(SUM(p.amount),0), 2) AS due FROM invoices i LEFT JOIN payments p ON p.invoice_id=i.id GROUP BY i.id;
