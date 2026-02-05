from flask import Flask, request, jsonify
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Optional
import threading

app = Flask(__name__)

# Thread-safe in-memory storage
transactions_lock = threading.Lock()
transactions: Dict[int, dict] = {}
next_id = 1


def validate_transaction(data: dict, is_update: bool = False) -> tuple[bool, Optional[str]]:
    """Validate transaction data. Returns (is_valid, error_message)"""
    required_fields = ['product_id', 'product_name', 'customer_id', 'customer_name', 'quantity', 'price']
    
    if not is_update:
        for field in required_fields:
            if field not in data:
                return False, f"Missing required field: {field}"
    
    # Validate numeric fields if present
    if 'quantity' in data and (not isinstance(data['quantity'], (int, float)) or data['quantity'] <= 0):
        return False, "Quantity must be a positive number"
    
    if 'price' in data and (not isinstance(data['price'], (int, float)) or data['price'] < 0):
        return False, "Price must be a non-negative number"
    
    return True, None


@app.route('/transactions', methods=['POST'])
def create_transaction():
    """Create a new transaction. Time: O(1), Space: O(1)"""
    global next_id
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    is_valid, error = validate_transaction(data)
    if not is_valid:
        return jsonify({'error': error}), 400
    
    with transactions_lock:
        transaction_id = next_id
        transaction = {
            'id': transaction_id,
            'product_id': data['product_id'],
            'product_name': data['product_name'],
            'customer_id': data['customer_id'],
            'customer_name': data['customer_name'],
            'quantity': data['quantity'],
            'price': data['price'],
            'total': data['quantity'] * data['price'],
            'timestamp': data.get('timestamp', datetime.utcnow().isoformat())
        }
        transactions[transaction_id] = transaction
        next_id += 1
    
    return jsonify(transaction), 201


@app.route('/transactions', methods=['GET'])
def get_transactions():
    """Get all transactions with optional filters. Time: O(n), Space: O(n)"""
    # Extract query parameters for filtering
    product_id = request.args.get('product_id', type=int)
    customer_id = request.args.get('customer_id', type=int)
    min_total = request.args.get('min_total', type=float)
    max_total = request.args.get('max_total', type=float)
    limit = request.args.get('limit', type=int)
    
    with transactions_lock:
        result = list(transactions.values())
    
    # Apply filters - O(n) single pass
    if product_id is not None:
        result = [t for t in result if t['product_id'] == product_id]
    
    if customer_id is not None:
        result = [t for t in result if t['customer_id'] == customer_id]
    
    if min_total is not None:
        result = [t for t in result if t['total'] >= min_total]
    
    if max_total is not None:
        result = [t for t in result if t['total'] <= max_total]
    
    # Sort by timestamp (most recent first)
    result.sort(key=lambda x: x['timestamp'], reverse=True)
    
    if limit is not None and limit > 0:
        result = result[:limit]
    
    return jsonify({
        'count': len(result),
        'transactions': result
    }), 200


@app.route('/transactions/<int:transaction_id>', methods=['GET'])
def get_transaction(transaction_id: int):
    """Get a specific transaction by ID. Time: O(1), Space: O(1)"""
    with transactions_lock:
        transaction = transactions.get(transaction_id)
    
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404
    
    return jsonify(transaction), 200


@app.route('/transactions/<int:transaction_id>', methods=['PUT'])
def update_transaction(transaction_id: int):
    """Update an existing transaction. Time: O(1), Space: O(1)"""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    is_valid, error = validate_transaction(data, is_update=True)
    if not is_valid:
        return jsonify({'error': error}), 400
    
    with transactions_lock:
        if transaction_id not in transactions:
            return jsonify({'error': 'Transaction not found'}), 404
        
        transaction = transactions[transaction_id]
        
        # Update fields
        if 'product_id' in data:
            transaction['product_id'] = data['product_id']
        if 'product_name' in data:
            transaction['product_name'] = data['product_name']
        if 'customer_id' in data:
            transaction['customer_id'] = data['customer_id']
        if 'customer_name' in data:
            transaction['customer_name'] = data['customer_name']
        if 'quantity' in data:
            transaction['quantity'] = data['quantity']
        if 'price' in data:
            transaction['price'] = data['price']
        
        # Recalculate total
        transaction['total'] = transaction['quantity'] * transaction['price']
        transaction['updated_at'] = datetime.utcnow().isoformat()
    
    return jsonify(transaction), 200


@app.route('/transactions/<int:transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id: int):
    """Delete a transaction. Time: O(1), Space: O(1)"""
    with transactions_lock:
        if transaction_id not in transactions:
            return jsonify({'error': 'Transaction not found'}), 404
        
        deleted = transactions.pop(transaction_id)
    
    return jsonify({
        'message': 'Transaction deleted successfully',
        'deleted_transaction': deleted
    }), 200


@app.route('/analytics/products', methods=['GET'])
def total_sales_per_product():
    """Calculate total sales per product. Time: O(n), Space: O(p) where p is unique products"""
    limit = request.args.get('limit', type=int)
    sort_by = request.args.get('sort_by', default='total_sales')  # total_sales or quantity
    
    # Single pass aggregation - O(n)
    product_stats = defaultdict(lambda: {'total_sales': 0, 'quantity': 0, 'transactions': 0})
    
    with transactions_lock:
        for transaction in transactions.values():
            product_id = transaction['product_id']
            product_stats[product_id]['product_id'] = product_id
            product_stats[product_id]['product_name'] = transaction['product_name']
            product_stats[product_id]['total_sales'] += transaction['total']
            product_stats[product_id]['quantity'] += transaction['quantity']
            product_stats[product_id]['transactions'] += 1
    
    # Convert to list and sort
    result = list(product_stats.values())
    
    if sort_by == 'quantity':
        result.sort(key=lambda x: x['quantity'], reverse=True)
    else:
        result.sort(key=lambda x: x['total_sales'], reverse=True)
    
    if limit is not None and limit > 0:
        result = result[:limit]
    
    return jsonify({
        'count': len(result),
        'products': result
    }), 200


@app.route('/analytics/customers', methods=['GET'])
def top_customers():
    """Calculate top customers by total spending. Time: O(n + k log k), Space: O(c) where c is unique customers"""
    limit = request.args.get('limit', default=10, type=int)
    
    # Single pass aggregation - O(n)
    customer_stats = defaultdict(lambda: {'total_spent': 0, 'transactions': 0})
    
    with transactions_lock:
        for transaction in transactions.values():
            customer_id = transaction['customer_id']
            customer_stats[customer_id]['customer_id'] = customer_id
            customer_stats[customer_id]['customer_name'] = transaction['customer_name']
            customer_stats[customer_id]['total_spent'] += transaction['total']
            customer_stats[customer_id]['transactions'] += 1
    
    # Convert to list and sort by total spent - O(k log k)
    result = list(customer_stats.values())
    result.sort(key=lambda x: x['total_spent'], reverse=True)
    
    if limit > 0:
        result = result[:limit]
    
    return jsonify({
        'count': len(result),
        'customers': result
    }), 200


@app.route('/analytics/summary', methods=['GET'])
def get_summary():
    """Get overall analytics summary. Time: O(n), Space: O(1)"""
    with transactions_lock:
        if not transactions:
            return jsonify({
                'total_transactions': 0,
                'total_revenue': 0,
                'average_transaction_value': 0,
                'unique_products': 0,
                'unique_customers': 0
            }), 200
        
        total_revenue = sum(t['total'] for t in transactions.values())
        unique_products = len(set(t['product_id'] for t in transactions.values()))
        unique_customers = len(set(t['customer_id'] for t in transactions.values()))
        transaction_count = len(transactions)
    
    return jsonify({
        'total_transactions': transaction_count,
        'total_revenue': round(total_revenue, 2),
        'average_transaction_value': round(total_revenue / transaction_count, 2),
        'unique_products': unique_products,
        'unique_customers': unique_customers
    }), 200


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5100)
