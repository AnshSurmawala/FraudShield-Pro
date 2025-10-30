import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3

class FraudRulesEngine:
    def __init__(self, db_connection):
        self.db = db_connection
    
    def create_custom_rule(self, rule_name, description, sql_condition, threshold_value):
        """Create a new custom fraud rule"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO fraud_rules 
            (rule_name, rule_description, sql_condition, threshold_value)
            VALUES (?, ?, ?, ?)
        ''', (rule_name, description, sql_condition, threshold_value))
        
        conn.commit()
        conn.close()
        return cursor.lastrowid
    
    def update_rule_threshold(self, rule_id, new_threshold):
        """Update rule threshold"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE fraud_rules 
            SET threshold_value = ?, last_modified = CURRENT_TIMESTAMP
            WHERE rule_id = ?
        ''', (new_threshold, rule_id))
        
        conn.commit()
        conn.close()
    
    def deactivate_rule(self, rule_id):
        """Deactivate a fraud rule"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE fraud_rules 
            SET is_active = 0, last_modified = CURRENT_TIMESTAMP
            WHERE rule_id = ?
        ''', (rule_id,))
        
        conn.commit()
        conn.close()
    
    def activate_rule(self, rule_id):
        """Activate a fraud rule"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE fraud_rules 
            SET is_active = 1, last_modified = CURRENT_TIMESTAMP
            WHERE rule_id = ?
        ''', (rule_id,))
        
        conn.commit()
        conn.close()
    
    def test_rule_performance(self, rule_id, test_data=None):
        """Test rule performance against historical data"""
        if test_data is None:
            test_data = self.db.get_transactions()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get rule details
        cursor.execute("SELECT * FROM fraud_rules WHERE rule_id = ?", (rule_id,))
        rule = cursor.fetchone()
        
        if not rule:
            return None
        
        rule_dict = {
            'rule_id': rule[0],
            'rule_name': rule[1],
            'rule_description': rule[2],
            'sql_condition': rule[3],
            'threshold_value': rule[4]
        }
        
        # Evaluate rule against test data
        true_positives = 0
        false_positives = 0
        true_negatives = 0
        false_negatives = 0
        
        for _, transaction in test_data.iterrows():
            rule_triggered = self.db.evaluate_rule(transaction, rule_dict)
            is_actual_fraud = transaction['is_fraud']
            
            if rule_triggered and is_actual_fraud:
                true_positives += 1
            elif rule_triggered and not is_actual_fraud:
                false_positives += 1
            elif not rule_triggered and not is_actual_fraud:
                true_negatives += 1
            elif not rule_triggered and is_actual_fraud:
                false_negatives += 1
        
        # Calculate performance metrics
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        accuracy = (true_positives + true_negatives) / len(test_data)
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        conn.close()
        
        return {
            'rule_name': rule_dict['rule_name'],
            'true_positives': true_positives,
            'false_positives': false_positives,
            'true_negatives': true_negatives,
            'false_negatives': false_negatives,
            'precision': precision,
            'recall': recall,
            'accuracy': accuracy,
            'f1_score': f1_score,
            'false_positive_rate': false_positives / (false_positives + true_negatives) if (false_positives + true_negatives) > 0 else 0
        }
    
    def get_rule_suggestions(self, transaction_data):
        """Suggest new rules based on fraud patterns in data"""
        fraud_transactions = transaction_data[transaction_data['is_fraud'] == True]
        legitimate_transactions = transaction_data[transaction_data['is_fraud'] == False]
        
        suggestions = []
        
        # Analyze amount patterns
        fraud_avg_amount = fraud_transactions['amount'].mean()
        legit_avg_amount = legitimate_transactions['amount'].mean()
        
        if fraud_avg_amount > legit_avg_amount * 1.5:
            suggestions.append({
                'rule_name': f'High Amount Threshold',
                'description': f'Transactions above ${fraud_avg_amount:.2f}',
                'suggested_threshold': fraud_avg_amount * 0.8
            })
        
        # Analyze time patterns
        fraud_transactions['hour'] = pd.to_datetime(fraud_transactions['transaction_date']).dt.hour
        fraud_hour_distribution = fraud_transactions['hour'].value_counts()
        
        peak_fraud_hours = fraud_hour_distribution[fraud_hour_distribution > fraud_hour_distribution.mean() * 1.5].index.tolist()
        
        if peak_fraud_hours:
            suggestions.append({
                'rule_name': 'Peak Fraud Hours',
                'description': f'Transactions during hours: {peak_fraud_hours}',
                'suggested_threshold': 1.0
            })
        
        # Analyze merchant category patterns
        fraud_categories = fraud_transactions['merchant_category'].value_counts()
        legit_categories = legitimate_transactions['merchant_category'].value_counts()
        
        high_risk_categories = []
        for category in fraud_categories.index:
            fraud_rate = fraud_categories[category] / (fraud_categories.get(category, 0) + legit_categories.get(category, 0))
            if fraud_rate > 0.1:  # More than 10% fraud rate
                high_risk_categories.append(category)
        
        if high_risk_categories:
            suggestions.append({
                'rule_name': 'High Risk Categories',
                'description': f'Transactions in categories: {high_risk_categories}',
                'suggested_threshold': 1.0
            })
        
        return suggestions
