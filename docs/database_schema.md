# Database Schema Documentation

## 1. Overview

The project uses an SQLite database named `sales.db`, created from the UCI Online Retail dataset.

The database contains five tables:
- regions
- customers
- products
- orders
- order_items

## 2. Table Structure

### regions
Stores geographical regions.

| Column | Data Type | Description |
|---|---|---|
| region_id | INTEGER (PK) | Unique region identifier |
| region_name | TEXT | Name of the region |

### customers
Stores unique customer information.

| Column | Data Type | Description |
|---|---|---|
| customer_id | INTEGER (PK) | Unique customer identifier |
| country | TEXT | Customer's country |
| region_id | INTEGER (FK) | References regions |

### products
Stores unique products.

| Column | Data Type | Description |
|---|---|---|
| product_id | TEXT (PK) | Unique product/stock code |
| product_name | TEXT | Product description |

### orders
Stores invoice-level information.

| Column | Data Type | Description |
|---|---|---|
| order_id | TEXT (PK) | Unique invoice number |
| customer_id | INTEGER (FK) | References customers; can be NULL |
| country | TEXT | Country associated with the order |
| region_id | INTEGER (FK) | References regions |
| order_date | TEXT | Invoice date and time |
| is_cancelled | INTEGER | 1 = Cancelled, 0 = Not cancelled |

### order_items
Stores individual product lines within invoices.

| Column | Data Type | Description |
|---|---|---|
| item_id | INTEGER (PK) | Auto-generated item identifier |
| order_id | TEXT (FK) | References orders |
| product_id | TEXT (FK) | References products |
| quantity | INTEGER | Quantity purchased |
| unit_price | REAL | Price per unit |

## 3. Table Relationships

- One region can have multiple customers.
- One region can have multiple orders.
- One customer can place multiple orders.
- One order can contain multiple order items.
- One product can appear in multiple order items.

## 4. Business Rules

1. Duplicate transaction rows are removed.
2. Transactions with zero or negative unit prices are excluded.
3. Non-product stock codes are excluded.
4. Cancelled invoices are identified using invoice numbers beginning with 'C'.
5. Cancelled invoices are retained but excluded from revenue calculations.
6. Missing CustomerID values are retained in the orders table as NULL.
7. Customer country is determined using the most common country associated with that customer.
8. Revenue is calculated as:

   `Revenue = Quantity × Unit Price`

9. Revenue calculations exclude cancelled invoices.

## 5. Database Summary

| Table | Row Count |
|---|---:|
| regions | 6 |
| customers | 4,362 |
| products | 3,922 |
| orders | 23,195 |
| order_items | 531,208 |

## 6. Database Validation

- SQLite integrity check: Passed
- Foreign key violations: 0
- Order items without matching orders: 0
- Order items without matching products: 0
- Pandas and SQLite revenue calculations match.

**Total Revenue (excluding cancellations): 10,247,219.32**