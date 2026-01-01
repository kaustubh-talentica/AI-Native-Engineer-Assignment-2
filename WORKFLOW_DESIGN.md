# Workflow Design

This document details the implementation of state machines for Orders and Returns, and how their lifecycle/history is stored in the database.

---

## 1. State Machine Diagrams

### Order Workflow

```
[created]
    |
    |-- pay --> [paid]
    |               |
    |           ship --> [shipped]
    |               |       |
    |               |   deliver --> [delivered]
    |               |               |
    |               |           request return -->
    |               |               [return_requested]
    |               |                       |
    |               |                   return -->
    |               |                       [returned]
    |
    |-- cancel --> [cancelled]
```

- **Allowed transitions**:
    - `created` → `paid` or `cancelled`
    - `paid` → `shipped` or `cancelled`
    - `shipped` → `delivered`
    - `delivered` → `return_requested`
    - `return_requested` → `returned`

---

### Return Request Workflow

```
[initiated]
    |\
    | \__ approve --> [approved]
    |                   |
    |                pick up --> [picked_up]
    |                              |
    |                         receive --> [received]
    |                                      |
    |                                  complete --> [completed]
    |
    \__ reject --> [rejected]
```

- **Allowed transitions**:
    - `initiated` → `approved` or `rejected`
    - `approved` → `picked_up` or `rejected`
    - `picked_up` → `received`
    - `received` → `completed`

---

## 2. Database Schema

Your core tables and their relationships:

### Tables

#### `Product`
- `id` (PK)
- `name` (unique)

#### `Order`
- `id` (PK)
- `product_id` (FK → Product)
- `quantity`
- `state` (`created`, `paid`, `shipped`, `delivered`, `cancelled`, `return_requested`, `returned`)
- `created_at`
- `updated_at`

#### `ReturnRequest`
- `id` (PK)
- `order_id` (FK → Order)
- `state` (`initiated`, `approved`, `picked_up`, `received`, `completed`, `rejected`)
- `created_at`
- `updated_at`

#### `StateChangeLog`
- `id` (PK)
- `content_type` (e.g. `'order'` or `'return_request'`)
- `object_id` (int, links to either `Order` or `ReturnRequest`)
- `from_state` (str)
- `to_state` (str)
- `changed_at` (datetime)

---

### Relationships

- **Order** → **Product**: Many orders for a product (ForeignKey).
- **ReturnRequest** → **Order**: Each return is associated with one order.
- **StateChangeLog** references either an `Order` or a `ReturnRequest` and stores each state transition for audit/history.

#### ER-style diagram (text-based)

```
Product (1)---(N) Order (1)---(N) ReturnRequest
              |
              +-------+
                      |
               (1) StateChangeLog (N)
                 (content_type: 'order', object_id = Order.id)
              OR (content_type: 'return_request', object_id = ReturnRequest.id)
```

---

## 3. State History Storage

Every state change for both Orders and ReturnRequests writes an entry into `StateChangeLog` with:

- The kind of object (`content_type`)
- The object's ID (`object_id`)
- The state transition (`from_state` → `to_state`)
- The timestamp

This enables a full audit trail for all business-critical state changes.

---

For further details, see:
- `main/models.py` for implementation of the state machine and log
- `main/views.py` for how transitions are triggered and validated
- `README.md` for usage and API routes

