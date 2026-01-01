# API Specification

This document defines the core API endpoints provided by the Orders & Returns Management backend.

Base URL: `http://localhost:8000/api/`

---

## Orders

### Create a New Order
- **POST** `/orders/`
- **Body**:
  ```json
  {
    "product_id": <integer>,
    "quantity": <integer>
  }
  ```
- **Success (201):** Order object
- **Failure (400):** Validation error details

---

### Pay for an Order
- **POST** `/orders/{order_id}/pay/`
- **Path parameter:** `order_id` (integer)
- **Success (200):** Updated Order object
- **Failure (404):** `{ "detail": "Order not found." }`
- **Failure (400):** Error/validation details

---

### Cancel an Order
- **POST** `/orders/{order_id}/cancel/`
- **Path parameter:** `order_id` (integer)
- **Success (200):** Updated Order object
- **Failure (404):** Not found

---

### Advance Order State
- **POST** `/orders/{order_id}/advance/`
- **Path parameter:** `order_id` (integer)
- **Body:**
  ```json
  {
    "next_state": <string>
  }
  ```
- **Success (200):** Updated Order object
- **Failure (400/404):** Error or validation details
- **Notes:** Allowed `next_state` values are validated by current order state (see state machine).

---

## Returns

### Create Return Request
- **POST** `/returns/`
- **Body:**
  ```json
  {
    "order_id": <integer>
  }
  ```
- **Success (201):** ReturnRequest object
- **Failure (400):** Validation error details

---

### Advance Return Request State
- **POST** `/returns/{return_id}/advance/`
- **Path parameter:** `return_id` (integer)
- **Body:**
  ```json
  {
    "next_state": <string>
  }
  ```
- **Success (200):** Updated ReturnRequest object
- **Failure (400/404):** Error/validation details
- **Notes:** Allowed `next_state` values are validated by current state (see state machine).

---

## Response Objects

### `Order`
```json
{
  "id": 1,
  "product": { "id": 7, "name": "Test Product" },
  "quantity": 2,
  "state": "paid",
  "created_at": "2024-05-01T06:00:00Z",
  "updated_at": "2024-05-01T06:00:00Z"
}
```

### `ReturnRequest`
```json
{
  "id": 10,
  "order": { ... },
  "state": "initiated",
  "created_at": "2024-05-01T08:00:00Z",
  "updated_at": "2024-05-01T08:00:00Z"
}
```

---

## Error Response Example
```json
{
  "detail": "Order not found."
}
```

---

## See Also
- State machine details: [WORKFLOW_DESIGN.md](WORKFLOW_DESIGN.md)
- Models/fields: [main/models.py](main/models.py)

