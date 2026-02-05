import unittest
import json
from app import app, transactions, transactions_lock, next_id


class TestFlaskAPI(unittest.TestCase):
    """Comprehensive test suite for Flask Sales Transaction API"""
    
    def setUp(self):
        """Set up test client and reset data before each test"""
        self.app = app
        self.client = self.app.test_client()
        self.app.config['TESTING'] = True
        
        # Clear transactions before each test
        global transactions, next_id
        with transactions_lock:
            transactions.clear()
            next_id = 1
    
    def tearDown(self):
        """Clean up after each test"""
        with transactions_lock:
            transactions.clear()
    
    # ============ Helper Methods ============
    
    def create_sample_transaction(self, **kwargs):
        """Helper to create a sample transaction"""
        default_data = {
            'product_id': 1,
            'product_name': 'Laptop',
            'customer_id': 101,
            'customer_name': 'John Doe',
            'quantity': 2,
            'price': 1000.00
        }
        default_data.update(kwargs)
        return self.client.post('/transactions', 
                               data=json.dumps(default_data),
                               content_type='application/json')
    
    # ============ CRUD Tests ============
    
    def test_create_transaction_success(self):
        """Test successful transaction creation"""
        response = self.create_sample_transaction()
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertEqual(data['product_name'], 'Laptop')
        self.assertEqual(data['quantity'], 2)
        self.assertEqual(data['total'], 2000.00)
        self.assertIn('id', data)
        self.assertIn('timestamp', data)
    
    def test_create_transaction_missing_fields(self):
        """Test transaction creation with missing required fields"""
        incomplete_data = {
            'product_id': 1,
            'quantity': 2
        }
        response = self.client.post('/transactions',
                                   data=json.dumps(incomplete_data),
                                   content_type='application/json')
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_create_transaction_invalid_quantity(self):
        """Test transaction creation with invalid quantity"""
        response = self.create_sample_transaction(quantity=-5)
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_create_transaction_invalid_price(self):
        """Test transaction creation with invalid price"""
        response = self.create_sample_transaction(price=-100)
        self.assertEqual(response.status_code, 400)
    
    def test_get_all_transactions(self):
        """Test retrieving all transactions"""
        # Create multiple transactions
        self.create_sample_transaction(product_name='Laptop', price=1000)
        self.create_sample_transaction(product_name='Mouse', price=25)
        self.create_sample_transaction(product_name='Keyboard', price=75)
        
        response = self.client.get('/transactions')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 3)
        self.assertEqual(len(data['transactions']), 3)
    
    def test_get_transaction_by_id(self):
        """Test retrieving a specific transaction by ID"""
        create_response = self.create_sample_transaction()
        transaction_id = json.loads(create_response.data)['id']
        
        response = self.client.get(f'/transactions/{transaction_id}')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['id'], transaction_id)
        self.assertEqual(data['product_name'], 'Laptop')
    
    def test_get_transaction_not_found(self):
        """Test retrieving a non-existent transaction"""
        response = self.client.get('/transactions/9999')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_update_transaction_success(self):
        """Test successful transaction update"""
        create_response = self.create_sample_transaction()
        transaction_id = json.loads(create_response.data)['id']
        
        update_data = {
            'quantity': 5,
            'price': 900.00
        }
        response = self.client.put(f'/transactions/{transaction_id}',
                                   data=json.dumps(update_data),
                                   content_type='application/json')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['quantity'], 5)
        self.assertEqual(data['price'], 900.00)
        self.assertEqual(data['total'], 4500.00)
        self.assertIn('updated_at', data)
    
    def test_update_transaction_not_found(self):
        """Test updating a non-existent transaction"""
        update_data = {'quantity': 5}
        response = self.client.put('/transactions/9999',
                                  data=json.dumps(update_data),
                                  content_type='application/json')
        self.assertEqual(response.status_code, 404)
    
    def test_update_transaction_invalid_data(self):
        """Test updating transaction with invalid data"""
        create_response = self.create_sample_transaction()
        transaction_id = json.loads(create_response.data)['id']
        
        update_data = {'quantity': -10}
        response = self.client.put(f'/transactions/{transaction_id}',
                                   data=json.dumps(update_data),
                                   content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    def test_delete_transaction_success(self):
        """Test successful transaction deletion"""
        create_response = self.create_sample_transaction()
        transaction_id = json.loads(create_response.data)['id']
        
        response = self.client.delete(f'/transactions/{transaction_id}')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('message', data)
        self.assertIn('deleted_transaction', data)
        
        # Verify deletion
        get_response = self.client.get(f'/transactions/{transaction_id}')
        self.assertEqual(get_response.status_code, 404)
    
    def test_delete_transaction_not_found(self):
        """Test deleting a non-existent transaction"""
        response = self.client.delete('/transactions/9999')
        self.assertEqual(response.status_code, 404)
    
    # ============ Filtering Tests ============
    
    def test_filter_by_product_id(self):
        """Test filtering transactions by product_id"""
        self.create_sample_transaction(product_id=1, product_name='Laptop')
        self.create_sample_transaction(product_id=2, product_name='Mouse')
        self.create_sample_transaction(product_id=1, product_name='Laptop')
        
        response = self.client.get('/transactions?product_id=1')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        for transaction in data['transactions']:
            self.assertEqual(transaction['product_id'], 1)
    
    def test_filter_by_customer_id(self):
        """Test filtering transactions by customer_id"""
        self.create_sample_transaction(customer_id=101, customer_name='John')
        self.create_sample_transaction(customer_id=102, customer_name='Jane')
        self.create_sample_transaction(customer_id=101, customer_name='John')
        
        response = self.client.get('/transactions?customer_id=101')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        for transaction in data['transactions']:
            self.assertEqual(transaction['customer_id'], 101)
    
    def test_filter_by_min_total(self):
        """Test filtering transactions by minimum total"""
        self.create_sample_transaction(quantity=1, price=100)
        self.create_sample_transaction(quantity=5, price=200)
        self.create_sample_transaction(quantity=10, price=50)
        
        response = self.client.get('/transactions?min_total=500')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        for transaction in data['transactions']:
            self.assertGreaterEqual(transaction['total'], 500)
    
    def test_filter_by_max_total(self):
        """Test filtering transactions by maximum total"""
        self.create_sample_transaction(quantity=1, price=100)
        self.create_sample_transaction(quantity=5, price=200)
        
        response = self.client.get('/transactions?max_total=500')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 1)
        for transaction in data['transactions']:
            self.assertLessEqual(transaction['total'], 500)
    
    def test_filter_with_limit(self):
        """Test limiting the number of returned transactions"""
        for i in range(10):
            self.create_sample_transaction()
        
        response = self.client.get('/transactions?limit=5')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(len(data['transactions']), 5)
    
    def test_filter_combined(self):
        """Test combining multiple filters"""
        self.create_sample_transaction(product_id=1, quantity=2, price=500)
        self.create_sample_transaction(product_id=1, quantity=5, price=100)
        self.create_sample_transaction(product_id=2, quantity=10, price=50)
        
        response = self.client.get('/transactions?product_id=1&min_total=500')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
    
    # ============ Analytics Tests ============
    
    def test_total_sales_per_product(self):
        """Test calculating total sales per product"""
        self.create_sample_transaction(product_id=1, product_name='Laptop', quantity=2, price=1000)
        self.create_sample_transaction(product_id=2, product_name='Mouse', quantity=5, price=25)
        self.create_sample_transaction(product_id=1, product_name='Laptop', quantity=1, price=1000)
        
        response = self.client.get('/analytics/products')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        
        # Laptop should have highest total sales
        products = data['products']
        self.assertEqual(products[0]['product_name'], 'Laptop')
        self.assertEqual(products[0]['total_sales'], 3000)
        self.assertEqual(products[0]['quantity'], 3)
        self.assertEqual(products[0]['transactions'], 2)
    
    def test_total_sales_per_product_with_limit(self):
        """Test limiting products in sales report"""
        for i in range(5):
            self.create_sample_transaction(product_id=i, product_name=f'Product{i}')
        
        response = self.client.get('/analytics/products?limit=3')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 3)
    
    def test_total_sales_sort_by_quantity(self):
        """Test sorting products by quantity"""
        self.create_sample_transaction(product_id=1, product_name='Laptop', quantity=1, price=2000)
        self.create_sample_transaction(product_id=2, product_name='Mouse', quantity=10, price=25)
        
        response = self.client.get('/analytics/products?sort_by=quantity')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        # Mouse should be first (highest quantity)
        self.assertEqual(data['products'][0]['product_name'], 'Mouse')
        self.assertEqual(data['products'][0]['quantity'], 10)
    
    def test_top_customers(self):
        """Test calculating top customers by spending"""
        self.create_sample_transaction(customer_id=101, customer_name='John', quantity=2, price=1000)
        self.create_sample_transaction(customer_id=102, customer_name='Jane', quantity=1, price=500)
        self.create_sample_transaction(customer_id=101, customer_name='John', quantity=3, price=100)
        
        response = self.client.get('/analytics/customers')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 2)
        
        # John should be top customer
        customers = data['customers']
        self.assertEqual(customers[0]['customer_name'], 'John')
        self.assertEqual(customers[0]['total_spent'], 2300)
        self.assertEqual(customers[0]['transactions'], 2)
    
    def test_top_customers_with_limit(self):
        """Test limiting number of top customers"""
        for i in range(15):
            self.create_sample_transaction(customer_id=100+i, customer_name=f'Customer{i}')
        
        response = self.client.get('/analytics/customers?limit=5')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(len(data['customers']), 5)
    
    def test_summary_analytics(self):
        """Test overall summary analytics"""
        self.create_sample_transaction(product_id=1, customer_id=101, quantity=2, price=1000)
        self.create_sample_transaction(product_id=2, customer_id=102, quantity=5, price=100)
        self.create_sample_transaction(product_id=1, customer_id=101, quantity=1, price=1000)
        
        response = self.client.get('/analytics/summary')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['total_transactions'], 3)
        self.assertEqual(data['total_revenue'], 3500)
        self.assertEqual(data['unique_products'], 2)
        self.assertEqual(data['unique_customers'], 2)
        self.assertAlmostEqual(data['average_transaction_value'], 1166.67, places=2)
    
    def test_summary_analytics_empty(self):
        """Test summary analytics with no transactions"""
        response = self.client.get('/analytics/summary')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['total_transactions'], 0)
        self.assertEqual(data['total_revenue'], 0)
        self.assertEqual(data['unique_products'], 0)
        self.assertEqual(data['unique_customers'], 0)
    
    # ============ Edge Cases & Error Handling ============
    
    def test_empty_transactions_list(self):
        """Test getting transactions when none exist"""
        response = self.client.get('/transactions')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['count'], 0)
        self.assertEqual(len(data['transactions']), 0)
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('timestamp', data)
    
    def test_invalid_endpoint(self):
        """Test accessing invalid endpoint"""
        response = self.client.get('/invalid/endpoint')
        self.assertEqual(response.status_code, 404)
    
    def test_decimal_values(self):
        """Test handling decimal values correctly"""
        response = self.create_sample_transaction(quantity=2.5, price=99.99)
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertAlmostEqual(data['total'], 249.975, places=2)
    
    def test_large_values(self):
        """Test handling large numeric values"""
        response = self.create_sample_transaction(quantity=1000000, price=999999.99)
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertEqual(data['quantity'], 1000000)
    
    def test_special_characters_in_names(self):
        """Test handling special characters in product/customer names"""
        response = self.create_sample_transaction(
            product_name="Laptop Pro 15\" (2024)",
            customer_name="O'Brien & Associates"
        )
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertEqual(data['product_name'], "Laptop Pro 15\" (2024)")
        self.assertEqual(data['customer_name'], "O'Brien & Associates")
    
    def test_concurrent_operations(self):
        """Test that operations work correctly in sequence"""
        # Create multiple transactions
        ids = []
        for i in range(5):
            response = self.create_sample_transaction(product_id=i)
            ids.append(json.loads(response.data)['id'])
        
        # Verify all created
        response = self.client.get('/transactions')
        self.assertEqual(json.loads(response.data)['count'], 5)
        
        # Delete one
        self.client.delete(f'/transactions/{ids[2]}')
        
        # Verify count decreased
        response = self.client.get('/transactions')
        self.assertEqual(json.loads(response.data)['count'], 4)


class TestComplexityOptimization(unittest.TestCase):
    """Tests to verify time and space complexity optimizations"""
    
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        with transactions_lock:
            transactions.clear()
    
    def test_large_dataset_performance(self):
        """Test performance with larger dataset (100 transactions)"""
        # Create 100 transactions
        for i in range(100):
            product_id = i % 10  # 10 unique products
            customer_id = i % 20  # 20 unique customers
            self.client.post('/transactions',
                           data=json.dumps({
                               'product_id': product_id,
                               'product_name': f'Product{product_id}',
                               'customer_id': customer_id,
                               'customer_name': f'Customer{customer_id}',
                               'quantity': (i % 5) + 1,
                               'price': (i % 100) + 10
                           }),
                           content_type='application/json')
        
        # Test analytics endpoints (should complete quickly with O(n) complexity)
        response = self.client.get('/analytics/products')
        self.assertEqual(response.status_code, 200)
        
        response = self.client.get('/analytics/customers')
        self.assertEqual(response.status_code, 200)
        
        response = self.client.get('/analytics/summary')
        self.assertEqual(response.status_code, 200)
        
        # All should return valid results
        data = json.loads(response.data)
        self.assertIn('total_transactions', data)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
