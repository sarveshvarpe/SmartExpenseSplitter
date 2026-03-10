# Database Schema Design

This document details the PostgreSQL schema for the Smart Expense Splitter. The ORM mechanism is SQLAlchemy.

## Tables & Architecture

### 1. `users`
- `id` (PK) - UUID/Integer
- `name` - String
- `email` - String(Unique, Indexed)
- `password_hash` - String
- `created_at` - DateTime
- `updated_at` - DateTime

### 2. `friends`
- `id` (PK) - Integer
- `user_id1` (FK -> users.id, Indexed)
- `user_id2` (FK -> users.id, Indexed)
- `status` - String (e.g., 'pending', 'accepted')
- `created_at` - DateTime

### 3. `groups`
- `id` (PK) - Integer
- `name` - String
- `description` - Text
- `created_by` (FK -> users.id)
- `created_at` - DateTime

### 4. `group_members`
- `id` (PK) - Integer
- `group_id` (FK -> groups.id, Indexed)
- `user_id` (FK -> users.id, Indexed)
- `joined_at` - DateTime

### 5. `categories`
- `id` (PK) - Integer
- `name` - String (Unique) (e.g., Food, Travel)

### 6. `expenses`
- `id` (PK) - Integer
- `group_id` (FK -> groups.id, Nullable, Indexed)
- `payer_id` (FK -> users.id, Indexed)
- `category_id` (FK -> categories.id)
- `description` - String
- `amount` - Numeric(10,2)
- `currency` - String (Default: 'INR')
- `date` - DateTime
- `receipt_img_url` - String (Nullable)
- `split_type` - String (e.g., 'EQUAL', 'EXACT', 'PERCENTAGE', 'SHARES')
- `created_at` - DateTime

### 7. `expense_splits`
- `id` (PK) - Integer
- `expense_id` (FK -> expenses.id, Indexed)
- `user_id` (FK -> users.id, Indexed)
- `amount_owed` - Numeric(10,2)
- `percentage` - Numeric(5,2) (Nullable)
- `shares` - Integer (Nullable)

### 8. `balances`
- `id` (PK) - Integer
- `user_id_from` (FK -> users.id, Indexed)
- `user_id_to` (FK -> users.id, Indexed)
- `group_id` (FK -> groups.id, Nullable, Indexed)
- `amount` - Numeric(10,2) (Positive if user_from owes user_to)
- `updated_at` - DateTime
- **Constraint**: `user_id_from` != `user_id_to` (Ensured at logic level, plus DB constraints if available).

### 9. `payments` / `transactions`
- `id` (PK) - Integer
- `payer_id` (FK -> users.id, Indexed)
- `payee_id` (FK -> users.id, Indexed)
- `group_id` (FK -> groups.id, Nullable)
- `amount` - Numeric(10,2)
- `status` - String (e.g., 'PENDING', 'COMPLETED', 'FAILED')
- `razorpay_order_id` - String (Nullable)
- `razorpay_payment_id` - String (Nullable)
- `created_at` - DateTime
- `updated_at` - DateTime

### 10. `receipts` (Optional dedicated table for OCR results)
- `id` (PK) - Integer
- `expense_id` (FK -> expenses.id)
- `extracted_text` - Text
- `vendor_name` - String
- `tax_amount` - Numeric(10,2)
- `tip_amount` - Numeric(10,2)

### 11. `activity_logs`
- `id` (PK) - Integer
- `user_id` (FK -> users.id, Indexed)
- `action` - String (e.g., 'CREATED_GROUP', 'ADDED_EXPENSE')
- `details` - JSONB / Text
- `created_at` - DateTime

---

## Entity-Relationship (ER) Description

1. **User centric**: The standard pivot is the `User`. A user can have many friends, belong to many groups, pay for many expenses, owe money in many variables, and handle settlements.
2. **Groups**: A Group acts as a boundary context for expenses. Expenses tied to a `group_id` only apply balances inside that group. The `group_members` acts as a many-to-many relationship mapping between `users` and `groups`.
3. **Expenses**: The core transactional entity. Created by one payer, mapping to multiple `expense_splits`.
4. **Expense Splits**: Normalizes the ownership of a bill. For an expense of total amount X paid by P, there are multiple splits for U1, U2, P indicating how much exactly each is fundamentally responsible for.
5. **Balances (The Ledger)**: An aggregated materialized view or table that is updated constantly as expenses/settlements occur, tracking the net position `user_id_from` owes `user_id_to`. This is what the Balance Minimization engine optimizes globally or per-group.
6. **Payments**: Represents the real-world settlement transactions, directly acting against `balances` upon Razorpay webhook success.
