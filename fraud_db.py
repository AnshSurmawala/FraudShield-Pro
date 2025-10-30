import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from faker import Faker
import os

class FraudDatabase:
    def __init__(self, db_path="fraud_detection.db"):
        self.db_path = db_path
        self.fake = Faker()
    
    def get_connection(self):
        """Get database connection with timeout"""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.execute("PRAGMA busy_timeout = 30000")  # 30 seconds timeout
        return conn
    
    def initialize_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                address TEXT,
                city TEXT,
                state TEXT,
                country TEXT,
                account_created DATE,
                risk_score REAL DEFAULT 0.0
            )
        ''')
        
        # Create transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                amount REAL NOT NULL,
                merchant_name TEXT,
                merchant_category TEXT,
                transaction_date DATETIME,
                location_city TEXT,
                location_state TEXT,
                location_country TEXT,
                channel TEXT,
                card_present BOOLEAN,
                is_fraud BOOLEAN DEFAULT 0,
                fraud_score REAL DEFAULT 0.0,
                FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
            )
        ''')
        
        # Create fraud_rules table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fraud_rules (
                rule_id INTEGER PRIMARY KEY,
                rule_name TEXT NOT NULL,
                rule_description TEXT,
                sql_condition TEXT,
                threshold_value REAL,
                is_active BOOLEAN DEFAULT 1,
                created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_modified DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create fraud_alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fraud_alerts (
                alert_id INTEGER PRIMARY KEY,
                transaction_id INTEGER,
                rule_id INTEGER,
                alert_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT,
                confidence_score REAL,
                status TEXT DEFAULT 'PENDING',
                FOREIGN KEY (transaction_id) REFERENCES transactions (transaction_id),
                FOREIGN KEY (rule_id) REFERENCES fraud_rules (rule_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Initialize default fraud rules
        self.initialize_default_rules()
    
    def initialize_default_rules(self):
        """Initialize default fraud detection rules"""
        default_rules = [
            {
                'rule_name': 'High Value Transaction',
                'rule_description': 'Detects transactions above $5000',
                'sql_condition': 'amount > ?',
                'threshold_value': 5000.0
            },
            {
                'rule_name': 'Velocity Check',
                'rule_description': 'Detects more than 5 transactions in 1 hour',
                'sql_condition': '''
                    SELECT COUNT(*) FROM transactions t2 
                    WHERE t2.customer_id = ? 
                    AND t2.transaction_date BETWEEN datetime(?, '-1 hour') AND ?
                ''',
                'threshold_value': 5.0
            },
            {
                'rule_name': 'Location Mismatch',
                'rule_description': 'Detects transactions in different states within 2 hours',
                'sql_condition': '''
                    SELECT COUNT(DISTINCT location_state) FROM transactions t2 
                    WHERE t2.customer_id = ? 
                    AND t2.transaction_date BETWEEN datetime(?, '-2 hours') AND ?
                ''',
                'threshold_value': 2.0
            },
            {
                'rule_name': 'Off-Hours Transaction',
                'rule_description': 'Detects transactions between 2 AM and 6 AM',
                'sql_condition': 'CAST(strftime("%H", transaction_date) AS INTEGER) BETWEEN 2 AND 6',
                'threshold_value': 1.0
            },
            {
                'rule_name': 'Unusual Merchant Category',
                'rule_description': 'Detects transactions in high-risk merchant categories',
                'sql_condition': "merchant_category IN ('Cash Advance', 'Gambling', 'Adult Entertainment')",
                'threshold_value': 1.0
            }
        ]
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        for rule in default_rules:
            cursor.execute('''
                INSERT OR IGNORE INTO fraud_rules 
                (rule_name, rule_description, sql_condition, threshold_value)
                VALUES (?, ?, ?, ?)
            ''', (rule['rule_name'], rule['rule_description'], 
                  rule['sql_condition'], rule['threshold_value']))
        
        conn.commit()
        conn.close()
    
    def generate_sample_data(self, num_customers=1000, num_transactions=10000):
        """Generate sample data for testing"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Generate customers
        customers = []
        for i in range(num_customers):
            customer = (
                i + 1,
                self.fake.name(),
                self.fake.email(),
                self.fake.phone_number(),
                self.fake.address(),
                self.fake.city(),
                self.fake.state(),
                self.fake.country(),
                self.fake.date_between(start_date='-2y', end_date='today'),
                random.uniform(0.1, 0.9)
            )
            customers.append(customer)
        
        cursor.executemany('''
            INSERT OR REPLACE INTO customers 
            (customer_id, name, email, phone, address, city, state, country, account_created, risk_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', customers)
        
        # Generate transactions
        transactions = []
        merchant_categories = ['Grocery', 'Gas Station', 'Restaurant', 'Retail', 'Online', 
                             'ATM', 'Cash Advance', 'Gambling', 'Adult Entertainment']
        channels = ['Online', 'POS', 'ATM', 'Mobile']
        
        for i in range(num_transactions):
            customer_id = random.randint(1, num_customers)
            amount = self.generate_transaction_amount()
            
            # Generate some fraudulent transactions (5% fraud rate)
            is_fraud = random.random() < 0.05
            
            # Fraudulent transactions tend to be higher amounts
            if is_fraud:
                amount = random.uniform(1000, 10000)
            
            transaction = (
                i + 1,
                customer_id,
                amount,
                self.fake.company(),
                random.choice(merchant_categories),
                self.fake.date_time_between(start_date='-30d', end_date='now'),
                self.fake.city(),
                self.fake.state(),
                self.fake.country(),
                random.choice(channels),
                random.choice([True, False]),
                is_fraud,
                random.uniform(0.0, 1.0) if is_fraud else random.uniform(0.0, 0.3)
            )
            transactions.append(transaction)
        
        cursor.executemany('''
            INSERT OR REPLACE INTO transactions 
            (transaction_id, customer_id, amount, merchant_name, merchant_category,
             transaction_date, location_city, location_state, location_country,
             channel, card_present, is_fraud, fraud_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', transactions)
        
        conn.commit()
        conn.close()
    
    def generate_transaction_amount(self):
        """Generate realistic transaction amounts"""
        # Most transactions are small
        if random.random() < 0.7:
            return round(random.uniform(5, 200), 2)
        # Some medium transactions
        elif random.random() < 0.9:
            return round(random.uniform(200, 1000), 2)
        # Few large transactions
        else:
            return round(random.uniform(1000, 5000), 2)
    
    def get_transactions(self, limit=None):
        """Get transactions data"""
        conn = None
        try:
            conn = self.get_connection()
            query = "SELECT * FROM transactions"
            if limit:
                query += f" LIMIT {limit}"
            df = pd.read_sql_query(query, conn)
            return df
        except Exception as e:
            raise e
        finally:
            if conn:
                conn.close()
    
    def get_customers(self):
        """Get customers data"""
        conn = None
        try:
            conn = self.get_connection()
            df = pd.read_sql_query("SELECT * FROM customers", conn)
            return df
        except Exception as e:
            raise e
        finally:
            if conn:
                conn.close()
    
    def get_fraud_rules(self):
        """Get fraud rules"""
        conn = None
        try:
            conn = self.get_connection()
            df = pd.read_sql_query("SELECT * FROM fraud_rules WHERE is_active = 1", conn)
            return df
        except Exception as e:
            raise e
        finally:
            if conn:
                conn.close()
    
    def get_fraud_alerts(self):
        """Get fraud alerts"""
        conn = None
        try:
            conn = self.get_connection()
            query = '''
                SELECT a.*, t.amount, t.customer_id, t.transaction_date, r.rule_name
                FROM fraud_alerts a
                JOIN transactions t ON a.transaction_id = t.transaction_id
                JOIN fraud_rules r ON a.rule_id = r.rule_id
                ORDER BY a.alert_date DESC
            '''
            df = pd.read_sql_query(query, conn)
            return df
        except Exception as e:
            raise e
        finally:
            if conn:
                conn.close()
    
    def execute_fraud_rules(self):
        """Execute all active fraud rules and generate alerts"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Clear existing alerts
            cursor.execute("DELETE FROM fraud_alerts")
            
            # Get active rules
            rules_df = self.get_fraud_rules()
            transactions_df = self.get_transactions()
            
            for _, rule in rules_df.iterrows():
                rule_id = rule['rule_id']
                rule_name = rule['rule_name']
                sql_condition = rule['sql_condition']
                threshold = rule['threshold_value']
                
                # Apply rule to each transaction
                for _, transaction in transactions_df.iterrows():
                    try:
                        if self.evaluate_rule(transaction, rule):
                            # Generate alert
                            cursor.execute('''
                                INSERT INTO fraud_alerts 
                                (transaction_id, rule_id, alert_type, confidence_score)
                                VALUES (?, ?, ?, ?)
                            ''', (transaction['transaction_id'], rule_id, 'FRAUD_DETECTION', 
                                  random.uniform(0.6, 0.95)))
                    except Exception as e:
                        print(f"Error evaluating rule {rule_name}: {e}")
            
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()
    
    def evaluate_rule(self, transaction, rule):
        """Evaluate a single fraud rule against a transaction"""
        rule_name = rule['rule_name']
        threshold = rule['threshold_value']
        
        if rule_name == 'High Value Transaction':
            return transaction['amount'] > threshold
        
        elif rule_name == 'Off-Hours Transaction':
            transaction_hour = pd.to_datetime(transaction['transaction_date']).hour
            return 2 <= transaction_hour <= 6
        
        elif rule_name == 'Unusual Merchant Category':
            high_risk_categories = ['Cash Advance', 'Gambling', 'Adult Entertainment']
            return transaction['merchant_category'] in high_risk_categories
        
        elif rule_name == 'Velocity Check':
            # Simplified velocity check
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM transactions 
                WHERE customer_id = ? 
                AND datetime(transaction_date) BETWEEN datetime(?, '-1 hour') AND datetime(?)
            ''', (transaction['customer_id'], transaction['transaction_date'], transaction['transaction_date']))
            count = cursor.fetchone()[0]
            conn.close()
            return count > threshold
        
        elif rule_name == 'Location Mismatch':
            # Simplified location check
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(DISTINCT location_state) FROM transactions 
                WHERE customer_id = ? 
                AND datetime(transaction_date) BETWEEN datetime(?, '-2 hours') AND datetime(?)
            ''', (transaction['customer_id'], transaction['transaction_date'], transaction['transaction_date']))
            count = cursor.fetchone()[0]
            conn.close()
            return count >= threshold
        
        return False
    
    def get_database_stats(self):
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        cursor.execute("SELECT COUNT(*) FROM transactions")
        stats['transactions'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE is_fraud = 1")
        stats['fraud_cases'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM customers")
        stats['customers'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM fraud_rules WHERE is_active = 1")
        stats['rules'] = cursor.fetchone()[0]
        
        conn.close()
        return stats
    
    def clear_all_data(self):
        """Clear all data from tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM fraud_alerts")
        cursor.execute("DELETE FROM transactions")
        cursor.execute("DELETE FROM customers")
        
        conn.commit()
        conn.close()
    
    def reset_database(self):
        """Reset entire database"""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.initialize_database()
