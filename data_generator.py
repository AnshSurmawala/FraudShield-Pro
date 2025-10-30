import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from faker import Faker
import json

class DataGenerator:
    def __init__(self):
        self.fake = Faker()
        
    def generate_customer_profiles(self, num_customers=1000):
        """Generate realistic customer profiles"""
        customers = []
        
        for i in range(num_customers):
            # Customer risk profile (affects fraud likelihood)
            risk_profile = np.random.choice(['low', 'medium', 'high'], p=[0.7, 0.25, 0.05])
            
            # Demographics based on risk profile
            if risk_profile == 'high':
                age = random.randint(18, 30)  # Younger customers slightly higher risk
                income_range = random.choice(['low', 'medium'])
            elif risk_profile == 'medium':
                age = random.randint(25, 55)
                income_range = random.choice(['medium', 'high'])
            else:
                age = random.randint(30, 70)
                income_range = random.choice(['medium', 'high', 'very_high'])
            
            # Generate customer data
            customer = {
                'customer_id': i + 1,
                'name': self.fake.name(),
                'email': self.fake.email(),
                'phone': self.fake.phone_number(),
                'date_of_birth': self.fake.date_of_birth(minimum_age=age-2, maximum_age=age+2),
                'address': self.fake.address(),
                'city': self.fake.city(),
                'state': self.fake.state_abbr(),
                'country': 'USA',
                'zip_code': self.fake.zipcode(),
                'account_created': self.fake.date_between(start_date='-5y', end_date='-30d'),
                'risk_profile': risk_profile,
                'income_range': income_range,
                'credit_score': self.generate_credit_score(risk_profile),
                'account_type': random.choice(['checking', 'savings', 'premium']),
                'is_active': random.choice([True, True, True, False])  # 75% active
            }
            
            customers.append(customer)
        
        return customers
    
    def generate_credit_score(self, risk_profile):
        """Generate credit score based on risk profile"""
        if risk_profile == 'high':
            return random.randint(300, 650)
        elif risk_profile == 'medium':
            return random.randint(600, 750)
        else:
            return random.randint(700, 850)
    
    def generate_merchant_profiles(self, num_merchants=500):
        """Generate merchant profiles"""
        merchants = []
        
        merchant_categories = {
            'grocery': {'risk_level': 'low', 'avg_amount': 75, 'std_amount': 30},
            'gas_station': {'risk_level': 'low', 'avg_amount': 45, 'std_amount': 20},
            'restaurant': {'risk_level': 'low', 'avg_amount': 35, 'std_amount': 25},
            'retail': {'risk_level': 'medium', 'avg_amount': 120, 'std_amount': 80},
            'electronics': {'risk_level': 'medium', 'avg_amount': 300, 'std_amount': 200},
            'jewelry': {'risk_level': 'high', 'avg_amount': 800, 'std_amount': 500},
            'cash_advance': {'risk_level': 'high', 'avg_amount': 400, 'std_amount': 200},
            'gambling': {'risk_level': 'very_high', 'avg_amount': 250, 'std_amount': 300},
            'adult_entertainment': {'risk_level': 'high', 'avg_amount': 50, 'std_amount': 30},
            'pharmacy': {'risk_level': 'low', 'avg_amount': 25, 'std_amount': 15},
            'online': {'risk_level': 'medium', 'avg_amount': 85, 'std_amount': 60}
        }
        
        for i in range(num_merchants):
            category = random.choice(list(merchant_categories.keys()))
            category_info = merchant_categories[category]
            
            merchant = {
                'merchant_id': i + 1,
                'name': self.generate_merchant_name(category),
                'category': category,
                'risk_level': category_info['risk_level'],
                'avg_transaction_amount': category_info['avg_amount'],
                'location_city': self.fake.city(),
                'location_state': self.fake.state_abbr(),
                'location_country': 'USA',
                'is_online': category == 'online' or random.random() < 0.3,
                'established_date': self.fake.date_between(start_date='-20y', end_date='-1y')
            }
            
            merchants.append(merchant)
        
        return merchants
    
    def generate_merchant_name(self, category):
        """Generate realistic merchant names based on category"""
        category_prefixes = {
            'grocery': ['Fresh', 'Super', 'Quick', 'Family', 'Corner'],
            'gas_station': ['Speed', 'Quick', 'Shell', 'BP', 'Mobile'],
            'restaurant': ['Tony\'s', 'The', 'Casa', 'Golden', 'Silver'],
            'retail': ['Fashion', 'Style', 'Trend', 'Modern', 'Classic'],
            'electronics': ['Tech', 'Digital', 'Smart', 'Gadget', 'Electronic'],
            'jewelry': ['Diamond', 'Gold', 'Precious', 'Fine', 'Luxury'],
            'cash_advance': ['Quick', 'Fast', 'Express', 'Instant', 'Easy'],
            'gambling': ['Lucky', 'Golden', 'Diamond', 'Royal', 'Palace'],
            'adult_entertainment': ['Club', 'Lounge', 'Entertainment', 'Adult', 'Private'],
            'pharmacy': ['Health', 'Care', 'Medical', 'Wellness', 'Family'],
            'online': ['E-Shop', 'Web', 'Online', 'Digital', 'Cyber']
        }
        
        category_suffixes = {
            'grocery': ['Market', 'Store', 'Foods', 'Mart', 'Grocers'],
            'gas_station': ['Gas', 'Fuel', 'Station', 'Stop', 'Express'],
            'restaurant': ['Restaurant', 'Cafe', 'Bistro', 'Grill', 'Kitchen'],
            'retail': ['Store', 'Shop', 'Boutique', 'Outlet', 'Mall'],
            'electronics': ['Electronics', 'Tech', 'Store', 'Shop', 'World'],
            'jewelry': ['Jewelry', 'Jewelers', 'Gems', 'Store', 'Collection'],
            'cash_advance': ['Cash', 'Loans', 'Advance', 'Money', 'Finance'],
            'gambling': ['Casino', 'Gaming', 'Slots', 'Poker', 'Betting'],
            'adult_entertainment': ['Club', 'Entertainment', 'Shows', 'Lounge', 'Bar'],
            'pharmacy': ['Pharmacy', 'Drugs', 'Medical', 'Health', 'Care'],
            'online': ['Shop', 'Store', 'Market', 'Mall', 'Deals']
        }
        
        prefix = random.choice(category_prefixes.get(category, ['Generic']))
        suffix = random.choice(category_suffixes.get(category, ['Store']))
        
        return f"{prefix} {suffix}"
    
    def generate_transaction_patterns(self, customer_profile, merchant_profiles, time_period_days=30):
        """Generate realistic transaction patterns for a customer"""
        transactions = []
        
        # Base transaction frequency based on customer profile
        if customer_profile['risk_profile'] == 'high':
            daily_transaction_prob = 0.4
            max_daily_transactions = 8
        elif customer_profile['risk_profile'] == 'medium':
            daily_transaction_prob = 0.6
            max_daily_transactions = 5
        else:
            daily_transaction_prob = 0.8
            max_daily_transactions = 3
        
        # Generate transactions over time period
        start_date = datetime.now() - timedelta(days=time_period_days)
        
        for day in range(time_period_days):
            current_date = start_date + timedelta(days=day)
            
            # Skip some days randomly
            if random.random() > daily_transaction_prob:
                continue
            
            # Number of transactions this day
            num_transactions = random.randint(1, max_daily_transactions)
            
            for _ in range(num_transactions):
                # Select merchant
                merchant = random.choice(merchant_profiles)
                
                # Generate transaction based on merchant and customer profile
                transaction = self.generate_single_transaction(
                    customer_profile, 
                    merchant, 
                    current_date
                )
                
                transactions.append(transaction)
        
        return transactions
    
    def generate_single_transaction(self, customer, merchant, base_date):
        """Generate a single transaction"""
        # Transaction timing
        if merchant['is_online']:
            # Online transactions can happen anytime
            hour = random.randint(0, 23)
        else:
            # Physical locations have business hours + some exceptions
            if random.random() < 0.85:  # 85% during business hours
                hour = random.randint(8, 22)
            else:  # 15% outside business hours (gas stations, etc.)
                hour = random.choice(list(range(0, 8)) + list(range(23, 24)))
        
        transaction_time = base_date.replace(
            hour=hour,
            minute=random.randint(0, 59),
            second=random.randint(0, 59)
        )
        
        # Transaction amount based on merchant category and customer profile
        base_amount = merchant['avg_transaction_amount']
        
        # Adjust based on customer income
        income_multiplier = {
            'low': 0.7,
            'medium': 1.0,
            'high': 1.5,
            'very_high': 2.0
        }
        
        adjusted_amount = base_amount * income_multiplier.get(customer['income_range'], 1.0)
        
        # Add randomness
        amount = max(5.0, np.random.normal(adjusted_amount, adjusted_amount * 0.3))
        amount = round(amount, 2)
        
        # Channel selection
        if merchant['is_online']:
            channel = 'online'
            card_present = False
        else:
            channel = random.choice(['pos', 'atm'])
            card_present = channel == 'pos'
        
        # Location (usually same state as customer, sometimes different)
        if random.random() < 0.9:  # 90% in same state
            location_state = customer['state']
            location_city = customer['city'] if random.random() < 0.7 else self.fake.city()
        else:  # 10% in different state
            location_state = self.fake.state_abbr()
            location_city = self.fake.city()
        
        transaction = {
            'customer_id': customer['customer_id'],
            'merchant_id': merchant['merchant_id'],
            'merchant_name': merchant['name'],
            'merchant_category': merchant['category'],
            'amount': amount,
            'transaction_date': transaction_time,
            'location_city': location_city,
            'location_state': location_state,
            'location_country': 'USA',
            'channel': channel,
            'card_present': card_present,
            'merchant_risk_level': merchant['risk_level']
        }
        
        return transaction
    
    def inject_fraud_patterns(self, transactions, fraud_rate=0.05):
        """Inject realistic fraud patterns into transaction data"""
        num_fraud_transactions = int(len(transactions) * fraud_rate)
        
        # Select random transactions to make fraudulent
        fraud_indices = random.sample(range(len(transactions)), num_fraud_transactions)
        
        fraud_patterns = [
            'high_value',
            'velocity_attack',
            'location_anomaly',
            'time_anomaly',
            'merchant_category_anomaly',
            'amount_pattern_anomaly'
        ]
        
        for idx in fraud_indices:
            pattern = random.choice(fraud_patterns)
            transactions[idx] = self.apply_fraud_pattern(transactions[idx], pattern)
            transactions[idx]['is_fraud'] = True
            transactions[idx]['fraud_type'] = pattern
            transactions[idx]['fraud_score'] = random.uniform(0.7, 0.95)
        
        # Mark non-fraud transactions
        for idx in range(len(transactions)):
            if idx not in fraud_indices:
                transactions[idx]['is_fraud'] = False
                transactions[idx]['fraud_type'] = None
                transactions[idx]['fraud_score'] = random.uniform(0.0, 0.3)
        
        return transactions
    
    def apply_fraud_pattern(self, transaction, pattern):
        """Apply specific fraud pattern to a transaction"""
        if pattern == 'high_value':
            # Significantly increase transaction amount
            transaction['amount'] = random.uniform(2000, 10000)
        
        elif pattern == 'velocity_attack':
            # This would be handled at the sequence level, not individual transaction
            # Mark for velocity pattern analysis
            transaction['velocity_flag'] = True
        
        elif pattern == 'location_anomaly':
            # Transaction in unusual location
            foreign_states = ['AK', 'HI']  # Or international
            transaction['location_state'] = random.choice(foreign_states)
            transaction['location_city'] = self.fake.city()
        
        elif pattern == 'time_anomaly':
            # Transaction at unusual time
            unusual_hour = random.randint(2, 5)  # Early morning
            transaction['transaction_date'] = transaction['transaction_date'].replace(hour=unusual_hour)
        
        elif pattern == 'merchant_category_anomaly':
            # Transaction at high-risk merchant
            high_risk_categories = ['gambling', 'adult_entertainment', 'cash_advance']
            transaction['merchant_category'] = random.choice(high_risk_categories)
            transaction['merchant_risk_level'] = 'very_high'
        
        elif pattern == 'amount_pattern_anomaly':
            # Round amounts often used in fraud
            round_amounts = [100, 200, 500, 1000, 1500, 2000]
            transaction['amount'] = random.choice(round_amounts)
        
        return transaction
    
    def generate_velocity_attack_sequence(self, customer_id, base_transaction, num_transactions=6):
        """Generate a sequence of transactions for velocity attack"""
        velocity_transactions = []
        
        for i in range(num_transactions):
            new_transaction = base_transaction.copy()
            
            # Increment time by 5-15 minutes
            time_increment = timedelta(minutes=random.randint(5, 15))
            new_transaction['transaction_date'] = base_transaction['transaction_date'] + (time_increment * i)
            
            # Vary amounts slightly
            new_transaction['amount'] = base_transaction['amount'] + random.uniform(-50, 50)
            new_transaction['amount'] = max(10, new_transaction['amount'])
            
            # Different merchants for each transaction
            new_transaction['merchant_name'] = f"Quick Stop #{i+1}"
            
            # Mark as fraud
            new_transaction['is_fraud'] = True
            new_transaction['fraud_type'] = 'velocity_attack'
            new_transaction['fraud_score'] = random.uniform(0.8, 0.95)
            
            velocity_transactions.append(new_transaction)
        
        return velocity_transactions
    
    def export_to_csv(self, data, filename, data_type='transactions'):
        """Export generated data to CSV format"""
        if data_type == 'customers':
            df = pd.DataFrame(data)
            # Convert dates to strings for CSV export
            df['date_of_birth'] = df['date_of_birth'].astype(str)
            df['account_created'] = df['account_created'].astype(str)
        
        elif data_type == 'merchants':
            df = pd.DataFrame(data)
            df['established_date'] = df['established_date'].astype(str)
        
        elif data_type == 'transactions':
            df = pd.DataFrame(data)
            df['transaction_date'] = df['transaction_date'].astype(str)
        
        else:
            df = pd.DataFrame(data)
        
        df.to_csv(filename, index=False)
        return df
    
    def export_to_json(self, data, filename):
        """Export generated data to JSON format"""
        # Convert datetime objects to strings for JSON serialization
        json_data = []
        
        for item in data:
            json_item = {}
            for key, value in item.items():
                if isinstance(value, datetime):
                    json_item[key] = value.isoformat()
                else:
                    json_item[key] = value
            json_data.append(json_item)
        
        with open(filename, 'w') as f:
            json.dump(json_data, f, indent=2, default=str)
        
        return json_data
    
    def generate_test_dataset(self, 
                            num_customers=100, 
                            num_merchants=50, 
                            time_period_days=30, 
                            fraud_rate=0.05):
        """Generate a complete test dataset"""
        
        # Generate customers
        customers = self.generate_customer_profiles(num_customers)
        
        # Generate merchants
        merchants = self.generate_merchant_profiles(num_merchants)
        
        # Generate transactions for each customer
        all_transactions = []
        
        for customer in customers:
            if customer['is_active']:  # Only generate transactions for active customers
                customer_transactions = self.generate_transaction_patterns(
                    customer, merchants, time_period_days
                )
                all_transactions.extend(customer_transactions)
        
        # Inject fraud patterns
        all_transactions = self.inject_fraud_patterns(all_transactions, fraud_rate)
        
        # Sort transactions by date
        all_transactions.sort(key=lambda x: x['transaction_date'])
        
        return {
            'customers': customers,
            'merchants': merchants,
            'transactions': all_transactions,
            'summary': {
                'total_customers': len(customers),
                'active_customers': len([c for c in customers if c['is_active']]),
                'total_merchants': len(merchants),
                'total_transactions': len(all_transactions),
                'fraud_transactions': len([t for t in all_transactions if t['is_fraud']]),
                'fraud_rate': len([t for t in all_transactions if t['is_fraud']]) / len(all_transactions) * 100,
                'time_period_days': time_period_days
            }
        }
    
    def validate_dataset(self, dataset):
        """Validate generated dataset for consistency and realism"""
        validation_results = {
            'valid': True,
            'warnings': [],
            'errors': []
        }
        
        customers = dataset['customers']
        transactions = dataset['transactions']
        
        # Check customer data consistency
        customer_ids = set(c['customer_id'] for c in customers)
        transaction_customer_ids = set(t['customer_id'] for t in transactions)
        
        orphaned_customers = customer_ids - transaction_customer_ids
        invalid_customer_refs = transaction_customer_ids - customer_ids
        
        if orphaned_customers:
            validation_results['warnings'].append(f"Customers with no transactions: {len(orphaned_customers)}")
        
        if invalid_customer_refs:
            validation_results['errors'].append(f"Transactions with invalid customer IDs: {len(invalid_customer_refs)}")
            validation_results['valid'] = False
        
        # Check fraud rate
        fraud_rate = dataset['summary']['fraud_rate']
        if fraud_rate < 1 or fraud_rate > 20:
            validation_results['warnings'].append(f"Unusual fraud rate: {fraud_rate:.2f}%")
        
        # Check transaction amounts
        amounts = [t['amount'] for t in transactions]
        if min(amounts) < 0:
            validation_results['errors'].append("Negative transaction amounts found")
            validation_results['valid'] = False
        
        if max(amounts) > 50000:
            validation_results['warnings'].append(f"Very high transaction amount: ${max(amounts):,.2f}")
        
        # Check date consistency
        transaction_dates = [t['transaction_date'] for t in transactions]
        if len(transaction_dates) != len(set(t['transaction_date'].isoformat() for t in transactions)):
            validation_results['warnings'].append("Duplicate transaction timestamps found")
        
        return validation_results
