# NEXUS ERP – ER relationship overview

```mermaid
erDiagram
    ROLES ||--o{ USERS : assigns
    DEPARTMENTS ||--o{ EMPLOYEES : contains
    EMPLOYEES ||--o{ ATTENDANCE : records
    EMPLOYEES ||--o{ LEAVE_REQUESTS : submits
    EMPLOYEES ||--o{ PAYROLL : receives
    CUSTOMERS ||--o{ SALES_ORDERS : places
    SALES_ORDERS ||--|{ SALES_ITEMS : contains
    PRODUCTS ||--o{ SALES_ITEMS : sold_as
    SALES_ORDERS ||--o| INVOICES : generates
    INVOICES ||--o{ PAYMENTS : receives
    CATEGORIES ||--o{ PRODUCTS : classifies
    SUPPLIERS ||--o{ PRODUCTS : supplies
    SUPPLIERS ||--o{ PURCHASE_ORDERS : receives
    PURCHASE_ORDERS ||--|{ PURCHASE_ITEMS : contains
    PRODUCTS ||--o{ PURCHASE_ITEMS : purchased_as
    PRODUCTS ||--o{ INVENTORY_TRANSACTIONS : tracks
    PROJECTS ||--o{ PROJECT_ASSIGNMENTS : has
    EMPLOYEES ||--o{ PROJECT_ASSIGNMENTS : assigned
    PROJECTS ||--o{ TASKS : contains
    EMPLOYEES ||--o{ TASKS : performs
    PROJECTS ||--o{ EXPENSES : incurs
    USERS ||--o{ ACTIVITY_LOGS : creates
```

The diagram summarizes the primary foreign-key relationships. The authoritative definitions and constraints are in `database/schema.sql`.
```
