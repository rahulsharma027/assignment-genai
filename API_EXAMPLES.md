# 📚 Flask Sales Transaction API - Postman Collection

This document provides comprehensive examples for all API endpoints formatted for Postman.

## 🔧 Prerequisites

1. Start the Flask server:
```bash
python app.py
```

2. Server runs on: `http://localhost:5100`

## 📦 Import to Postman

You can import these requests directly into Postman by:
1. Create a new Collection named "Flask Sales API"
2. Add requests using the examples below
3. Set base URL variable: `{{base_url}}` = `http://localhost:5100`

---

## 📌 Table of Contents

1. [Health Check](#1-health-check)
2. [Create Transaction (POST)](#2-create-transaction-post)
3. [Get All Transactions (GET)](#3-get-all-transactions-get)
4. [Get Single Transaction (GET)](#4-get-single-transaction-get)
5. [Update Transaction (PUT)](#5-update-transaction-put)
6. [Delete Transaction (DELETE)](#6-delete-transaction-delete)
7. [Filtered Queries](#7-filtered-queries)
8. [Analytics - Sales Per Product](#8-analytics---sales-per-product)
9. [Analytics - Top Customers](#9-analytics---top-customers)
10. [Analytics - Summary](#10-analytics---summary)
11. [Error Handling](#11-error-handling)

---

## 1. Health Check

Check if API is running.

**Method:** `GET`  
**URL:** `http://localhost:5100/health`  
**Headers:** None required

### Postman Setup
- Request Type: **GET**
- URL: `{{base_url}}/health`
- Body: None

### Response (200 OK)
```json
{
  "status": "healthy",
  "timestamp": "2026-02-05T10:30:00.000000"
}
```

---

**Method:** `POST`  
**URL:** `http://localhost:5100/transactions`  
**Headers:** `Content-Type: application/json`

### Postman Setup
- Request Type: **POST**
- URL: `{{base_url}}/transactions`
- Headers:
  - Key: `Content-Type`, Value: `application/json`
- Body: **raw (JSON)**

### Request Body
```json
{
  "product_id": 1,
  "product_name": "MacBook Pro",
  "customer_id": 101,
  "customer_name": "John Doe",
  "quantity": 2,
  "price": 2500.00
}
    "price": 2500.00
}
response = requests.post("http://localhost:5000/transactions", json=data)
print(response.json())
```

### Response (201 Created)
```json
{
  "id": 1,
  "product_id": 1,
  "product_name": "MacBook Pro",
  "customer_id": 101,
  "customer_name": "John Doe",
  "quantity": 2,
  "price": 2500.0,
  "total": 5000.0,
  "timestamp": "2026-02-05T10:30:00.000000"
}
```

---

## 3. Get All Transactions (GET)

Retrieve all transactions.

### Endpoint
`GET /transactions`

### Request
```bash
curl -X GET http://localhost:5000/transactions
```

### Python Example
```python
**Method:** `GET`  
**URL:** `http://localhost:5100/transactions`  
**Headers:** None required

### Postman Setup
- Request Type: **GET**
- URL: `{{base_url}}/transactions`
- Body: None   "product_name": "MacBook Pro",
      "customer_id": 101,
      "customer_name": "John Doe",
      "quantity": 2,
      "price": 2500.0,
      "total": 5000.0,
      "timestamp": "2026-02-05T10:30:00.000000"
    },
    // ... more transactions
  ]
}
```

---

## 4. Get Single Transaction (GET)

Retrieve a specific transaction by ID.

### Endpoint
`GET /transactions/<id>`

### Request
```bash
**Method:** `GET`  
**URL:** `http://localhost:5100/transactions/1`  
**Headers:** None required

### Postman Setup
- Request Type: **GET**
- URL: `{{base_url}}/transactions/1`
- Body: None
- **Note:** Replace `1` with actual transaction IDid": 1,
  "product_id": 1,
  "product_name": "MacBook Pro",
  "customer_id": 101,
  "customer_name": "John Doe",
  "quantity": 2,
  "price": 2500.0,
  "total": 5000.0,
  "timestamp": "2026-02-05T10:30:00.000000"
}
```

---

## 5. Update Transaction (PUT)

Update an existing transaction.

### Endpoint
`PUT /transactions/<id>`

### Request
**Method:** `PUT`  
**URL:** `http://localhost:5100/transactions/1`  
**Headers:** `Content-Type: application/json`

### Postman Setup
- Request Type: **PUT**
- URL: `{{base_url}}/transactions/1`
- Headers:
  - Key: `Content-Type`, Value: `application/json`
- Body: **raw (JSON)**
- **Note:** Replace `1` with actual transaction ID

### Request Body
```json
{
  "quantity": 3,
  "price": 2400.00
}
{
  "id": 1,
  "product_id": 1,
  "product_name": "MacBook Pro",
  "customer_id": 101,
  "customer_name": "John Doe",
  "quantity": 3,
  "price": 2400.0,
  "total": 7200.0,
  "timestamp": "2026-02-05T10:30:00.000000",
  "updated_at": "2026-02-05T10:35:00.000000"
}
```

---

## 6. Delete Transaction (DELETE)

Delete a transaction.

### Endpoint
`DELETE /transactions/<id>`

### Request
```bash
curl -X DELETE http://localhost:5000/transactions/1
```
**Method:** `DELETE`  
**URL:** `http://localhost:5100/transactions/1`  
**Headers:** None required

### Postman Setup
- Request Type: **DELETE**
- URL: `{{base_url}}/transactions/1`
- Body: None
- **Note:** Replace `1` with actual transaction ID "id": 1,
    "product_id": 1,
    "product_name": "MacBook Pro",
    "customer_id": 101,
    "customer_name": "John Doe",
    "quantity": 3,
    "price": 2400.0,
    "total": 7200.0
  }
}
```

---

## 7. Filtered Queries

Filter transactions using query parameters.

### Available Filters
- `product_id` - Filter by product ID
- `customer_id` - Filter by customer ID
- `min_total` - Minimum transaction total
- `max_total` - Maximum transaction total
- `limit` - Limit number of results

**Method:** `GET`  
**URL:** `http://localhost:5100/transactions`  
**Headers:** None required

### Available Filters (Query Parameters)
- `product_id` - Filter by product ID
- `customer_id` - Filter by customer ID
- `min_total` - Minimum transaction total
- `max_total` - Maximum transaction total
- `limit` - Limit number of results

### Postman Examples

#### Filter by Product ID
- URL: `{{base_url}}/transactions?product_id=1`
- Params Tab:
  - Key: `product_id`, Value: `1`

#### Filter by Customer ID
- URL: `{{base_url}}/transactions?customer_id=101`
- Params Tab:
  - Key: `customer_id`, Value: `101`

#### Filter by Minimum Total
- URL: `{{base_url}}/transactions?min_total=1000`
- Params Tab:
  - Key: `min_total`, Value: `1000`

#### Filter by Maximum Total
- URL: `{{base_url}}/transactions?max_total=500`
- Params Tab:
  - Key: `max_total`, Value: `500`

#### Combined Filters
- URL: `{{base_url}}/transactions?product_id=1&min_total=5000`
- Params Tab:
  - Key: `product_id`, Value: `1`
  - Key: `min_total`, Value: `5000`

#### Limit Results
- URL: `{{base_url}}/transactions?limit=5`
- Params Tab:
  - Key: `limit`, Value: `5
### Endpoint
`GET /analytics/products`

### Query Parameters
- `limit` - Limit number of products (optional)
- `sort_by` - Sort by `total_sales` (default) or `quantity`

### Request - All Products
```bash
curl -X GET http://localhost:5000/analytics/products
**Method:** `GET`  
**URL:** `http://localhost:5100/analytics/products`  
**Headers:** None required

### Query Parameters
- `limit` - Limit number of products (optional)
- `sort_by` - Sort by `total_sales` (default) or `quantity`

### Postman Setup

#### All Products
- Request Type: **GET**
- URL: `{{base_url}}/analytics/products`
- Body: None

#### Top 3 Products
- URL: `{{base_url}}/analytics/products?limit=3`
- Params Tab:
  - Key: `limit`, Value: `3`

#### Sort by Quantity
- URL: `{{base_url}}/analytics/products?sort_by=quantity`
- Params Tab:
  - Key: `sort_by`, Value: `quantity    "total_sales": 7500.0,
      "quantity": 3,
      "transactions": 2
    },
    {
      "product_id": 3,
      "product_name": "iPhone 15 Pro",
      "total_sales": 1199.0,
      "quantity": 1,
      "transactions": 1
    }
  ]
}
```

---

## 9. Analytics - Top Customers

Calculate top customers by total spending.

### Endpoint
`GET /analytics/customers`

### Query Parameters
- `limit` - Number of top customers (default: 10)

### Request - Top 10 Customers
```bash
curl -X GET http://localhost:5000/analytics/customers
```

### Request - Top 5 Customers
```bash
**Method:** `GET`  
**URL:** `http://localhost:5100/analytics/customers`  
**Headers:** None required

### Query Parameters
- `limit` - Number of top customers (default: 10)

### Postman Setup

#### Top 10 Customers (Default)
- Request Type: **GET**
- URL: `{{base_url}}/analytics/customers`
- Body: None

#### Top 5 Customers
- URL: `{{base_url}}/analytics/customers?limit=5`
- Params Tab:
  - Key: `limit`, Value: `5  {
      "customer_id": 102,
      "customer_name": "Jane Smith",
      "total_spent": 1146.95,
      "transactions": 2
    }
  ]
}
```

---

## 10. Analytics - Summary

Get overall analytics summary.

### Endpoint
`GET /analytics/summary`

### Request
```bash
curl -X GET http://localhost:5000/analytics/summary
```

### Python Example
```python
response = requests.get("http://localhost:5000/analytics/summary")
print(response.json())
**Method:** `GET`  
**URL:** `http://localhost:5100/analytics/summary`  
**Headers:** None required

### Postman Setup
- Request Type: **GET**
- URL: `{{base_url}}/analytics/summary`
- Body: None
---

## 11. Error Handling

### Missing Required Fields (400)
```bash
curl -X POST http://localhost:5000/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```
 Examples

### Missing Required Fields (400)

**Method:** `POST`  
**URL:** `http://localhost:5100/transactions`

#### Postman Setup
- Request Type: **POST**
- URL: `{{base_url}}/transactions`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "product_id": 1,
  "quantity": 2
}
```

**Response:**
```json
{
  "error": "Missing required field: product_name"
}
```

### Invalid Quantity (400)

**Method:** `POST`  
**URL:** `http://localhost:5100/transactions`

#### Postman Setup
- Request Type: **POST**
- URL: `{{base_url}}/transactions`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "product_id": 1,
  "product_name": "Test",
  "customer_id": 101,
  "customer_name": "Test",
  "quantity": -5,
  "price": 100
}
```

**Response:**
```json
{
  "error": "Quantity must be a positive number"
}
```

### Transaction Not Found (404)

**Method:** `GET`  
**URL:** `http://localhost:5100/transactions/99999`

#### Postman Setup
- Request Type: **GET**
- URL: `{{base_url}}/transactions/99999`

**RespSetting Up Postman

### Step 1: Create Environment Variable
1. In Postman, click **Environments** (left sidebar)
2. Click **+** to create new environment
3. Name it: "Flask Sales API - Local"
4. Add variable:
   - Variable: `base_url`
   - Initial Value: `http://localhost:5100`
   - Current Value: `http://localhost:5100`
5. Click **Save**
6. Select this environment from the dropdown (top-right)

### Step 2: Create Collection
1. Click **Collections** (left sidebar)
2. Click **+** to create new collection
3. Name it: "Flask Sales Transaction API"
4. Add folders for organization:
   - CRUD Operations
   - Analytics
   - Error Handling

### Step 3: Add Requests
For each endpoint above:
1. Click **Add request** in your collection
2. Set the HTTP method (GET, POST, PUT, DELETE)
3. Enter the URL using `{{base_url}}/endpoint`
4. Add headers if needed (Content-Type: application/json for POST/PUT)
5. Add request body for POST/PUT requests (select **raw** and **JSON**)
6. Add query parameters in the **Params** tab
7. Click **Save**

---

## 📊 Complete Workflow in Postman

### Recommended Testing Order:

1. **Health Check** → Verify API is running
2. **Create Transaction** → Create 5-10 sample transactions
3. **Get All Transactions** → Verify creation
4. **Get Single Transaction** → Test specific retrieval
5. **Update Transaction** → Modify one transaction
6. **Filter Transactions** → Test various filters
7. **Analytics - Products** → View product statistics
8. **Analytics - Customers** → View customer statistics
9. **Analytics - Summary** → View overall summary
10. **Delete Transaction** → Remove one transaction
11. **Error Tests** → Test validation and error handling

---

## 💡 Postman Tips

1. **Save responses**: Click **Save Response** to create examples
2. **Use Tests tab**: Add assertions to validate responses automatically
3. **Environment switching**: Create separate environments for dev/prod
4. **Variables**: Use `{{transaction_id}}` after capturing from response
5. **Pre-request Scripts**: Auto-generate dynamic data
6. **Collections Runner**: Run all requests in sequence
7. **Export Collection**: Share with team members

### Sample Test Script (Add to Tests tab):
```javascript
// Validate status code
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

// Validate response structure
pm.test("Response has required fields", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('id');
    pm.expect(jsonData).to.have.property('total');
});

// Save transaction ID for next request
if (pm.response.code === 201) {
    pm.environment.set("transaction_id", pm.response.json().id);
}
```

---

## 📥 Quick Import JSON (Copy & Import to Postman)

Create a file `postman_collection.json` with sample requests and import directly into Postman using **Import** button.

---

✅ **Ready to test in Postman!** Start with the health check endpoint and work through each one

---

## 💡 Tips

1. **Use jq for pretty JSON**: `curl ... | jq '.'`
2. **Save to file**: `curl ... > response.json`
3. **View headers**: `curl -i ...`
4. **Verbose mode**: `curl -v ...`
5. **Time complexity**: All CRUD operations are O(1), analytics are O(n)

---

✅ **Ready to test!** Start with the health check and work through each endpoint.
