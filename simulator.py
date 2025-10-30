import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from faker import Faker

class CustomerBehaviorSimulator:
    def __init__(self, fraud_db):
        self.db = fraud_db
        self.fake = Faker()
    
    def simulate_normal_behavior(self, customer_id, num_transactions=10, time_span_days=7):
        """Simulate normal customer behavior"""
        transactions = []
        
        # Get customer info
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
        customer = cursor.fetchone()
        conn.close()
        
        if not customer:
            return []
        
        # Generate normal transaction patterns
        for i in range(num_transactions):
            # Normal amounts (mostly small purchases)
            amount = np.random.choice(
                [
                    round(random.uniform(5, 100), 2),    # 70% small purchases
                    round(random.uniform(100, 500), 2),  # 25% medium purchases  
                    round(random.uniform(500, 1500), 2)  # 5% large purchases
                ],
                p=[0.7, 0.25, 0.05]
            )
            
            # Normal time patterns (business hours mostly)
            base_time = datetime.now() - timedelta(days=random.randint(0, time_span_days))
            if random.random() < 0.8:  # 80% during business hours
                hour = random.randint(9, 18)
            else:  # 20% outside business hours
                hour = random.choice(list(range(6, 9)) + list(range(19, 24)))
            
            transaction_time = base_time.replace(hour=hour, minute=random.randint(0, 59))
            
            # Normal locations (consistent with customer location)
            location_state = customer[6]  # customer state
            location_city = customer[5] if random.random() < 0.9 else self.fake.city()
            
            # Normal merchant categories
            normal_categories = ['Grocery', 'Gas Station', 'Restaurant', 'Retail', 'Pharmacy']
            merchant_category = random.choice(normal_categories)
            
            # Normal channels
            channel = np.random.choice(['POS', 'Online', 'Mobile'], p=[0.5, 0.3, 0.2])
            
            transaction = {
                'customer_id': customer_id,
                'amount': amount,
                'merchant_name': self.fake.company(),
                'merchant_category': merchant_category,
                'transaction_date': transaction_time,
                'location_city': location_city,
                'location_state': location_state,
                'location_country': customer[7],  # customer country
                'channel': channel,
                'card_present': channel == 'POS',
                'is_fraud': False,
                'fraud_score': random.uniform(0.0, 0.2)
            }
            
            transactions.append(transaction)
        
        return transactions
    
    def simulate_fraudulent_behavior(self, customer_id, fraud_type='high_value'):
        """Simulate different types of fraudulent behavior"""
        transactions = []
        
        # Get customer info
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
        customer = cursor.fetchone()
        conn.close()
        
        if not customer:
            return []
        
        if fraud_type == 'high_value':
            # Single high-value fraudulent transaction
            transaction = {
                'customer_id': customer_id,
                'amount': round(random.uniform(3000, 10000), 2),
                'merchant_name': self.fake.company(),
                'merchant_category': random.choice(['Electronics', 'Jewelry', 'Cash Advance']),
                'transaction_date': datetime.now(),
                'location_city': self.fake.city(),
                'location_state': customer[6],  # Same state to avoid location alerts initially
                'location_country': customer[7],
                'channel': 'Online',
                'card_present': False,
                'is_fraud': True,
                'fraud_score': random.uniform(0.8, 0.95)
            }
            transactions.append(transaction)
        
        elif fraud_type == 'velocity':
            # Multiple rapid transactions
            base_time = datetime.now()
            for i in range(8):  # 8 transactions in short time
                transaction = {
                    'customer_id': customer_id,
                    'amount': round(random.uniform(200, 800), 2),
                    'merchant_name': self.fake.company(),
                    'merchant_category': random.choice(['ATM', 'Cash Advance', 'Online']),
                    'transaction_date': base_time + timedelta(minutes=i*5),
                    'location_city': customer[5],
                    'location_state': customer[6],
                    'location_country': customer[7],
                    'channel': random.choice(['ATM', 'Online']),
                    'card_present': False,
                    'is_fraud': True,
                    'fraud_score': random.uniform(0.7, 0.9)
                }
                transactions.append(transaction)
        
        elif fraud_type == 'location_mismatch':
            # Transactions in different locations rapidly
            base_time = datetime.now()
            states = ['CA', 'NY', 'TX', 'FL']
            
            for i, state in enumerate(states):
                transaction = {
                    'customer_id': customer_id,
                    'amount': round(random.uniform(300, 1200), 2),
                    'merchant_name': self.fake.company(),
                    'merchant_category': random.choice(['Gas Station', 'ATM', 'Retail']),
                    'transaction_date': base_time + timedelta(minutes=i*30),
                    'location_city': self.fake.city(),
                    'location_state': state,
                    'location_country': 'USA',
                    'channel': 'POS',
                    'card_present': True,
                    'is_fraud': True,
                    'fraud_score': random.uniform(0.75, 0.92)
                }
                transactions.append(transaction)
        
        elif fraud_type == 'off_hours':
            # Transactions during unusual hours
            for hour in [2, 3, 4, 5]:  # Early morning hours
                transaction = {
                    'customer_id': customer_id,
                    'amount': round(random.uniform(500, 2000), 2),
                    'merchant_name': self.fake.company(),
                    'merchant_category': random.choice(['ATM', 'Online', 'Cash Advance']),
                    'transaction_date': datetime.now().replace(hour=hour, minute=random.randint(0, 59)),
                    'location_city': self.fake.city(),
                    'location_state': random.choice(['CA', 'NY', 'TX']),
                    'location_country': 'USA',
                    'channel': random.choice(['ATM', 'Online']),
                    'card_present': False,
                    'is_fraud': True,
                    'fraud_score': random.uniform(0.6, 0.85)
                }
                transactions.append(transaction)
        
        return transactions
    
    def simulate_mixed_scenario(self, num_customers=50, fraud_rate=0.1):
        """Simulate a mixed scenario with both normal and fraudulent transactions"""
        all_transactions = []
        
        # Get random customers
        customers_df = self.db.get_customers()
        if len(customers_df) == 0:
            return []
        
        selected_customers = customers_df.sample(min(num_customers, len(customers_df)))
        
        for _, customer in selected_customers.iterrows():
            customer_id = customer['customer_id']
            
            # Generate normal transactions
            normal_transactions = self.simulate_normal_behavior(
                customer_id, 
                num_transactions=random.randint(5, 15)
            )
            all_transactions.extend(normal_transactions)
            
            # Sometimes generate fraudulent transactions
            if random.random() < fraud_rate:
                fraud_type = random.choice(['high_value', 'velocity', 'location_mismatch', 'off_hours'])
                fraud_transactions = self.simulate_fraudulent_behavior(customer_id, fraud_type)
                all_transactions.extend(fraud_transactions)
        
        return all_transactions
    
    def insert_simulated_transactions(self, transactions):
        """Insert simulated transactions into database"""
        if not transactions:
            return
        
        conn = None
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Get the next transaction ID
            cursor.execute("SELECT MAX(transaction_id) FROM transactions")
            max_id = cursor.fetchone()[0] or 0
            
            # Use transaction for better performance and atomicity
            cursor.execute("BEGIN TRANSACTION")
            
            for i, transaction in enumerate(transactions):
                cursor.execute('''
                    INSERT INTO transactions 
                    (transaction_id, customer_id, amount, merchant_name, merchant_category,
                     transaction_date, location_city, location_state, location_country,
                     channel, card_present, is_fraud, fraud_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    max_id + i + 1,
                    transaction['customer_id'],
                    transaction['amount'],
                    transaction['merchant_name'],
                    transaction['merchant_category'],
                    transaction['transaction_date'],
                    transaction['location_city'],
                    transaction['location_state'],
                    transaction['location_country'],
                    transaction['channel'],
                    transaction['card_present'],
                    transaction['is_fraud'],
                    transaction['fraud_score']
                ))
            
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()
    
    def run_simulation_test(self, test_scenario):
        """Run a complete simulation test scenario"""
        results = {
            'scenario': test_scenario,
            'transactions_generated': 0,
            'fraud_transactions': 0,
            'rules_triggered': 0,
            'start_time': datetime.now()
        }
        
        transactions = []
        
        if test_scenario == 'normal_day':
            transactions = self.simulate_mixed_scenario(num_customers=30, fraud_rate=0.05)
        elif test_scenario == 'high_fraud_day':
            transactions = self.simulate_mixed_scenario(num_customers=20, fraud_rate=0.25)
        elif test_scenario == 'high_value':
            # Simulate high value fraudulent transactions
            customers_df = self.db.get_customers()
            if len(customers_df) > 0:
                customer_id = customers_df.sample(1)['customer_id'].iloc[0]
                transactions = self.simulate_fraudulent_behavior(customer_id, 'high_value')
        elif test_scenario == 'velocity' or test_scenario == 'velocity_attack':
            # Simulate coordinated velocity attacks
            customers_df = self.db.get_customers()
            if len(customers_df) > 0:
                customer_id = customers_df.sample(1)['customer_id'].iloc[0]
                transactions = self.simulate_fraudulent_behavior(customer_id, 'velocity')
        elif test_scenario == 'location_mismatch' or test_scenario == 'location_fraud':
            # Simulate location-based fraud
            customers_df = self.db.get_customers()
            if len(customers_df) > 0:
                customer_id = customers_df.sample(1)['customer_id'].iloc[0]
                transactions = self.simulate_fraudulent_behavior(customer_id, 'location_mismatch')
        elif test_scenario == 'off_hours':
            # Simulate off-hours fraudulent transactions
            customers_df = self.db.get_customers()
            if len(customers_df) > 0:
                customer_id = customers_df.sample(1)['customer_id'].iloc[0]
                transactions = self.simulate_fraudulent_behavior(customer_id, 'off_hours')
        
        # Insert transactions and run fraud detection
        if transactions:
            self.insert_simulated_transactions(transactions)
            self.db.execute_fraud_rules()
            
            results['transactions_generated'] = len(transactions)
            results['fraud_transactions'] = sum(1 for t in transactions if t['is_fraud'])
            
            # Count triggered rules
            alerts_df = self.db.get_fraud_alerts()
            results['rules_triggered'] = len(alerts_df)
        
        results['end_time'] = datetime.now()
        results['duration'] = (results['end_time'] - results['start_time']).total_seconds()
        
        return results
