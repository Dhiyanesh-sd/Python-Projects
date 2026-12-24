# NEXUS ERP – implementation and verification notes

## Verified in this package

- Python menu-driven application starts and accepts the seeded administrator login.
- SQLite schema contains the 24 requested business tables, indexes and low-stock/customer-sales views.
- Employee and customer registration; product add/list; sales order/invoice/payment; low-stock and finance reporting; payroll generation.
- Supplier registration and purchase order creation/receipt with stock-in transaction.
- Attendance entry, leave request/review, project creation, employee assignment, task tracking and project expense reporting.
- Database transaction context commits on success and rolls back on exceptions.
- Sales and purchase operations are grouped into database transactions.
- Parameterized SQL is used in service/database operations.
- Automated tests use an isolated temporary database.

## Verification performed

- `python -m compileall -q .` – passed.
- `python -m unittest discover -s tests -v` – 10 tests passed.
- CLI smoke test using `admin` / `Admin@123` and Exit – passed.

## Still recommended before production/client deployment

This is a training/demo ERP foundation, not a production-certified system. Complete and validate these items before representing the product as production-ready:

1. Implement a full role-permission matrix and enforce it on every menu operation.
2. Replace the fixed-salt password hash scheme with per-user random salts (e.g. `hashlib.scrypt` or PBKDF2 with stored salts) and provide a password-change screen; remove the default credentials on deployment.
3. Integrate approved leave with attendance and payroll policy, including configurable working days and deductions.
4. Add complete CSV/JSON import/export workflows and PDF invoices/payslips.
5. Add backup/restore screens and test restore procedures.
6. Add automated tests for every required edge case, including concurrency, corrupted imports, duplicate purchase orders, return/cancellation and budget policy.
7. Review tax, discount, accounting and profit calculations with the business owner before using financial figures operationally.
8. Add production logging, audit review, data retention, access controls and deployment-specific security checks.

The project should be described to a client as a local Python/SQLite ERP prototype/demo until these items are completed and accepted.
