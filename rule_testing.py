import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
from fraud_engine.rules import FraudRulesEngine
from fraud_engine.simulator import CustomerBehaviorSimulator

class RuleTesting:
    def __init__(self, fraud_db):
        self.db = fraud_db
        self.rules_engine = FraudRulesEngine(fraud_db)
        self.simulator = CustomerBehaviorSimulator(fraud_db)
    
    def render(self):
        st.title("🧪 Rule Testing Interface")
        
        # Sidebar for test configuration
        st.sidebar.subheader("Test Configuration")
        
        test_mode = st.sidebar.selectbox(
            "Select Testing Mode:",
            [
                "Single Rule Testing",
                "Rule Comparison",
                "Scenario Testing",
                "Performance Validation",
                "Custom Rule Creation"
            ]
        )
        
        # Main content based on selected mode
        if test_mode == "Single Rule Testing":
            self.render_single_rule_testing()
        elif test_mode == "Rule Comparison":
            self.render_rule_comparison()
        elif test_mode == "Scenario Testing":
            self.render_scenario_testing()
        elif test_mode == "Performance Validation":
            self.render_performance_validation()
        elif test_mode == "Custom Rule Creation":
            self.render_custom_rule_creation()
    
    def render_single_rule_testing(self):
        """Test individual fraud detection rules"""
        st.subheader("🎯 Single Rule Testing")
        
        # Get available rules
        rules_df = self.db.get_fraud_rules()
        
        if len(rules_df) == 0:
            st.warning("No fraud rules available. Please initialize the database first.")
            return
        
        # Rule selection
        col1, col2 = st.columns(2)
        
        with col1:
            selected_rule_id = st.selectbox(
                "Select Rule to Test:",
                options=rules_df['rule_id'].tolist(),
                format_func=lambda x: rules_df[rules_df['rule_id'] == x]['rule_name'].iloc[0]
            )
        
        with col2:
            test_data_size = st.slider("Test Data Size", min_value=100, max_value=5000, value=1000)
        
        # Get selected rule details
        selected_rule = rules_df[rules_df['rule_id'] == selected_rule_id].iloc[0]
        
        # Display rule information
        st.subheader("📋 Rule Information")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Rule Name:** {selected_rule['rule_name']}")
            st.write(f"**Description:** {selected_rule['rule_description']}")
        
        with col2:
            st.write(f"**Current Threshold:** {selected_rule['threshold_value']}")
            st.write(f"**Status:** {'Active' if selected_rule['is_active'] else 'Inactive'}")
        
        # Test configuration
        st.subheader("⚙️ Test Configuration")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            threshold_override = st.number_input(
                "Override Threshold (optional):",
                value=float(selected_rule['threshold_value']),
                step=0.1
            )
        
        with col2:
            fraud_rate = st.slider("Expected Fraud Rate (%)", min_value=1, max_value=20, value=5)
        
        with col3:
            use_historical_data = st.checkbox("Use Historical Data", value=True)
        
        # Run test button
        if st.button("🚀 Run Rule Test", type="primary"):
            with st.spinner("Running rule test..."):
                results = self.run_single_rule_test(
                    selected_rule_id, 
                    threshold_override, 
                    test_data_size, 
                    fraud_rate / 100,
                    use_historical_data
                )
            
            if results:
                self.display_single_rule_results(results)
    
    def render_rule_comparison(self):
        """Compare performance of multiple rules"""
        st.subheader("📊 Rule Comparison")
        
        rules_df = self.db.get_fraud_rules()
        
        if len(rules_df) < 2:
            st.warning("At least 2 rules are required for comparison.")
            return
        
        # Rule selection for comparison
        selected_rules = st.multiselect(
            "Select Rules to Compare:",
            options=rules_df['rule_id'].tolist(),
            default=rules_df['rule_id'].tolist()[:3],
            format_func=lambda x: rules_df[rules_df['rule_id'] == x]['rule_name'].iloc[0]
        )
        
        if len(selected_rules) < 2:
            st.warning("Please select at least 2 rules for comparison.")
            return
        
        # Test configuration
        col1, col2 = st.columns(2)
        
        with col1:
            test_data_size = st.slider("Test Data Size", min_value=500, max_value=10000, value=2000)
        
        with col2:
            comparison_metric = st.selectbox(
                "Primary Comparison Metric:",
                ["F1 Score", "Precision", "Recall", "Accuracy"]
            )
        
        if st.button("🔍 Compare Rules", type="primary"):
            with st.spinner("Comparing rules..."):
                comparison_results = self.run_rule_comparison(selected_rules, test_data_size)
            
            if comparison_results:
                self.display_rule_comparison_results(comparison_results, comparison_metric)
    
    def render_scenario_testing(self):
        """Test rules against specific fraud scenarios"""
        st.subheader("🎭 Scenario Testing")
        
        # Predefined scenarios
        scenarios = {
            "High Value Fraud": {
                "description": "Test detection of high-value fraudulent transactions",
                "fraud_type": "high_value",
                "expected_triggers": ["High Value Transaction"]
            },
            "Velocity Attack": {
                "description": "Test detection of rapid successive transactions",
                "fraud_type": "velocity", 
                "expected_triggers": ["Velocity Check"]
            },
            "Location Fraud": {
                "description": "Test detection of geographically impossible transactions",
                "fraud_type": "location_mismatch",
                "expected_triggers": ["Location Mismatch"]
            },
            "Off-Hours Fraud": {
                "description": "Test detection of unusual timing patterns",
                "fraud_type": "off_hours",
                "expected_triggers": ["Off-Hours Transaction"]
            }
        }
        
        # Scenario selection
        selected_scenario = st.selectbox(
            "Select Test Scenario:",
            options=list(scenarios.keys())
        )
        
        scenario_info = scenarios[selected_scenario]
        st.write(f"**Description:** {scenario_info['description']}")
        st.write(f"**Expected Rule Triggers:** {', '.join(scenario_info['expected_triggers'])}")
        
        # Test configuration
        col1, col2 = st.columns(2)
        
        with col1:
            num_customers = st.slider("Number of Test Customers", min_value=5, max_value=100, value=20)
        
        with col2:
            simulation_intensity = st.selectbox(
                "Simulation Intensity:",
                ["Low", "Medium", "High"]
            )
        
        if st.button("🎬 Run Scenario Test", type="primary"):
            with st.spinner(f"Running {selected_scenario} scenario..."):
                scenario_results = self.run_scenario_test(
                    scenario_info['fraud_type'], 
                    num_customers, 
                    simulation_intensity
                )
            
            if scenario_results:
                self.display_scenario_results(scenario_results, selected_scenario)
    
    def render_performance_validation(self):
        """Validate overall system performance"""
        st.subheader("📈 Performance Validation")
        
        # Performance test configuration
        col1, col2, col3 = st.columns(3)
        
        with col1:
            test_duration = st.selectbox(
                "Test Duration:",
                ["Quick Test (1k transactions)", "Standard Test (5k transactions)", "Comprehensive Test (10k transactions)"]
            )
        
        with col2:
            fraud_mix = st.selectbox(
                "Fraud Mix:",
                ["Low Fraud (2%)", "Normal Fraud (5%)", "High Fraud (10%)"]
            )
        
        with col3:
            performance_targets = st.checkbox("Show Performance Targets", value=True)
        
        # Performance thresholds - initialize defaults
        target_detection_rate = 95.0
        target_precision = 85.0
        target_fp_rate = 2.0
        target_response_time = 200
        
        if performance_targets:
            st.subheader("🎯 Performance Targets")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                target_detection_rate = st.number_input("Target Detection Rate (%)", value=95.0, step=0.1)
            
            with col2:
                target_precision = st.number_input("Target Precision (%)", value=85.0, step=0.1)
            
            with col3:
                target_fp_rate = st.number_input("Max False Positive Rate (%)", value=2.0, step=0.1)
            
            with col4:
                target_response_time = st.number_input("Max Response Time (ms)", value=200, step=10)
        
        if st.button("⚡ Run Performance Validation", type="primary"):
            # Extract configuration values
            if "1k" in test_duration:
                transaction_count = 1000
            elif "5k" in test_duration:
                transaction_count = 5000
            else:
                transaction_count = 10000
            
            if "2%" in fraud_mix:
                fraud_rate = 0.02
            elif "5%" in fraud_mix:
                fraud_rate = 0.05
            else:
                fraud_rate = 0.10
            
            targets = {
                'detection_rate': target_detection_rate if performance_targets else 95.0,
                'precision': target_precision if performance_targets else 85.0,
                'false_positive_rate': target_fp_rate if performance_targets else 2.0,
                'response_time': target_response_time if performance_targets else 200
            }
            
            with st.spinner("Running comprehensive performance validation..."):
                performance_results = self.run_performance_validation(
                    transaction_count, 
                    fraud_rate, 
                    targets
                )
            
            if performance_results:
                self.display_performance_validation_results(performance_results, targets)
    
    def render_custom_rule_creation(self):
        """Interface for creating and testing custom rules"""
        st.subheader("🛠️ Custom Rule Creation")
        
        # Rule definition form
        with st.form("custom_rule_form"):
            rule_name = st.text_input("Rule Name:")
            rule_description = st.text_area("Rule Description:")
            
            col1, col2 = st.columns(2)
            
            with col1:
                rule_type = st.selectbox(
                    "Rule Type:",
                    ["Amount-based", "Time-based", "Location-based", "Frequency-based", "Custom SQL"]
                )
            
            with col2:
                threshold_value = st.number_input("Threshold Value:", value=1000.0, step=0.1)
            
            # Rule condition builder
            if rule_type == "Amount-based":
                condition_operator = st.selectbox("Condition:", [">", "<", ">=", "<=", "="])
                sql_condition = f"amount {condition_operator} ?"
            
            elif rule_type == "Time-based":
                time_condition = st.selectbox(
                    "Time Condition:",
                    ["Between hours", "Outside hours", "Weekends only", "Weekdays only"]
                )
                if time_condition == "Between hours":
                    hour_start = st.number_input("Start Hour (0-23):", value=0, min_value=0, max_value=23)
                    hour_end = st.number_input("End Hour (0-23):", value=6, min_value=0, max_value=23)
                    sql_condition = f"CAST(strftime('%H', transaction_date) AS INTEGER) BETWEEN {hour_start} AND {hour_end}"
                else:
                    sql_condition = "1 = 1"  # Placeholder
            
            elif rule_type == "Custom SQL":
                sql_condition = st.text_area(
                    "SQL Condition:",
                    placeholder="Enter custom SQL condition (use ? for threshold parameter)"
                )
            
            else:
                sql_condition = st.text_area("SQL Condition:", placeholder="Custom SQL condition")
            
            submitted = st.form_submit_button("Create and Test Rule")
            
            if submitted and rule_name and sql_condition:
                # Create temporary rule for testing
                temp_rule = {
                    'rule_name': rule_name,
                    'rule_description': rule_description,
                    'sql_condition': sql_condition,
                    'threshold_value': threshold_value
                }
                
                with st.spinner("Testing custom rule..."):
                    test_results = self.test_custom_rule(temp_rule)
                
                if test_results:
                    self.display_custom_rule_results(test_results, temp_rule)
                    
                    # Option to save rule
                    if st.button("💾 Save Rule to Database", type="primary"):
                        rule_id = self.rules_engine.create_custom_rule(
                            rule_name, rule_description, sql_condition, threshold_value
                        )
                        st.success(f"Rule saved with ID: {rule_id}")
                        st.rerun()
    
    def run_single_rule_test(self, rule_id, threshold, test_data_size, fraud_rate, use_historical):
        """Run test for a single rule"""
        if use_historical:
            test_data = self.db.get_transactions(limit=test_data_size)
        else:
            # Generate fresh test data
            test_transactions = self.simulator.simulate_mixed_scenario(
                num_customers=min(50, test_data_size // 20),
                fraud_rate=fraud_rate
            )
            
            if test_transactions:
                test_data = pd.DataFrame(test_transactions)
            else:
                return None
        
        if len(test_data) == 0:
            return None
        
        # Test rule performance
        performance = self.rules_engine.test_rule_performance(rule_id, test_data)
        
        if performance:
            # Add additional metrics
            performance['test_data_size'] = len(test_data)
            performance['threshold_used'] = threshold
            performance['fraud_rate'] = fraud_rate
            
            return performance
        
        return None
    
    def run_rule_comparison(self, rule_ids, test_data_size):
        """Compare multiple rules"""
        test_data = self.db.get_transactions(limit=test_data_size)
        
        if len(test_data) == 0:
            return None
        
        comparison_results = []
        
        for rule_id in rule_ids:
            performance = self.rules_engine.test_rule_performance(rule_id, test_data)
            if performance:
                performance['rule_id'] = rule_id
                comparison_results.append(performance)
        
        return comparison_results
    
    def run_scenario_test(self, fraud_type, num_customers, intensity):
        """Run scenario-based testing"""
        # Generate scenario-specific data
        scenario_transactions = []
        
        # Get random customers for testing
        customers_df = self.db.get_customers()
        if len(customers_df) == 0:
            return None
        
        selected_customers = customers_df.sample(min(num_customers, len(customers_df)))
        
        intensity_multiplier = {'Low': 1, 'Medium': 2, 'High': 3}[intensity]
        
        for _, customer in selected_customers.iterrows():
            customer_id = customer['customer_id']
            
            # Generate normal transactions
            normal_transactions = self.simulator.simulate_normal_behavior(
                customer_id, 
                num_transactions=5 * intensity_multiplier
            )
            scenario_transactions.extend(normal_transactions)
            
            # Generate fraud transactions of specific type
            fraud_transactions = self.simulator.simulate_fraudulent_behavior(
                customer_id, 
                fraud_type
            )
            scenario_transactions.extend(fraud_transactions)
        
        if not scenario_transactions:
            return None
        
        # Insert test data temporarily
        original_transaction_count = len(self.db.get_transactions())
        self.simulator.insert_simulated_transactions(scenario_transactions)
        
        # Run fraud detection
        self.db.execute_fraud_rules()
        
        # Get results
        alerts_df = self.db.get_fraud_alerts()
        recent_alerts = alerts_df.tail(len([t for t in scenario_transactions if t['is_fraud']]))
        
        # Calculate scenario-specific metrics
        fraud_transactions_generated = len([t for t in scenario_transactions if t['is_fraud']])
        legitimate_transactions_generated = len([t for t in scenario_transactions if not t['is_fraud']])
        
        fraud_detected = len(recent_alerts)
        detection_rate = (fraud_detected / fraud_transactions_generated * 100) if fraud_transactions_generated > 0 else 0
        
        results = {
            'scenario_type': fraud_type,
            'transactions_generated': len(scenario_transactions),
            'fraud_transactions': fraud_transactions_generated,
            'legitimate_transactions': legitimate_transactions_generated,
            'alerts_generated': fraud_detected,
            'detection_rate': detection_rate,
            'alerts_detail': recent_alerts
        }
        
        return results
    
    def run_performance_validation(self, transaction_count, fraud_rate, targets):
        """Run comprehensive performance validation"""
        start_time = datetime.now()
        
        # Generate test data
        test_transactions = self.simulator.simulate_mixed_scenario(
            num_customers=min(100, transaction_count // 10),
            fraud_rate=fraud_rate
        )
        
        if not test_transactions:
            return None
        
        # Measure processing time
        processing_start = datetime.now()
        self.simulator.insert_simulated_transactions(test_transactions)
        self.db.execute_fraud_rules()
        processing_end = datetime.now()
        
        processing_time = (processing_end - processing_start).total_seconds() * 1000  # ms
        avg_response_time = processing_time / len(test_transactions)
        
        # Calculate performance metrics
        test_data = pd.DataFrame(test_transactions)
        alerts_df = self.db.get_fraud_alerts()
        
        fraud_transactions = test_data[test_data['is_fraud'] == True]
        legitimate_transactions = test_data[test_data['is_fraud'] == False]
        
        # Detection metrics
        detected_fraud = len(alerts_df[alerts_df['transaction_id'].isin(fraud_transactions.index)])
        false_positives = len(alerts_df[alerts_df['transaction_id'].isin(legitimate_transactions.index)])
        
        detection_rate = (detected_fraud / len(fraud_transactions) * 100) if len(fraud_transactions) > 0 else 0
        precision = (detected_fraud / (detected_fraud + false_positives) * 100) if (detected_fraud + false_positives) > 0 else 0
        false_positive_rate = (false_positives / len(legitimate_transactions) * 100) if len(legitimate_transactions) > 0 else 0
        
        end_time = datetime.now()
        total_duration = (end_time - start_time).total_seconds()
        
        results = {
            'total_transactions': len(test_transactions),
            'fraud_transactions': len(fraud_transactions),
            'detection_rate': detection_rate,
            'precision': precision,
            'false_positive_rate': false_positive_rate,
            'avg_response_time': avg_response_time,
            'total_processing_time': processing_time,
            'total_duration': total_duration,
            'throughput': len(test_transactions) / total_duration if total_duration > 0 else 0
        }
        
        return results
    
    def test_custom_rule(self, rule_definition):
        """Test a custom rule definition"""
        test_data = self.db.get_transactions(limit=1000)
        
        if len(test_data) == 0:
            return None
        
        # Simulate rule evaluation
        triggered_count = 0
        fraud_caught = 0
        false_positives = 0
        
        for _, transaction in test_data.iterrows():
            # Simplified rule evaluation based on rule type
            rule_triggered = False
            
            if "amount" in rule_definition['sql_condition']:
                if ">" in rule_definition['sql_condition']:
                    rule_triggered = transaction['amount'] > rule_definition['threshold_value']
                elif "<" in rule_definition['sql_condition']:
                    rule_triggered = transaction['amount'] < rule_definition['threshold_value']
            
            if rule_triggered:
                triggered_count += 1
                if transaction['is_fraud']:
                    fraud_caught += 1
                else:
                    false_positives += 1
        
        # Calculate metrics
        total_fraud = len(test_data[test_data['is_fraud'] == True])
        total_legitimate = len(test_data[test_data['is_fraud'] == False])
        
        precision = (fraud_caught / triggered_count * 100) if triggered_count > 0 else 0
        recall = (fraud_caught / total_fraud * 100) if total_fraud > 0 else 0
        false_positive_rate = (false_positives / total_legitimate * 100) if total_legitimate > 0 else 0
        
        results = {
            'rule_name': rule_definition['rule_name'],
            'triggered_count': triggered_count,
            'fraud_caught': fraud_caught,
            'false_positives': false_positives,
            'precision': precision,
            'recall': recall,
            'false_positive_rate': false_positive_rate,
            'test_data_size': len(test_data)
        }
        
        return results
    
    def display_single_rule_results(self, results):
        """Display results for single rule test"""
        st.subheader("📊 Test Results")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Precision", f"{results['precision']:.1f}%")
        
        with col2:
            st.metric("Recall", f"{results['recall']:.1f}%")
        
        with col3:
            st.metric("F1 Score", f"{results['f1_score']:.1f}%")
        
        with col4:
            st.metric("Accuracy", f"{results['accuracy']:.1f}%")
        
        # Confusion matrix
        st.subheader("🔍 Confusion Matrix")
        
        confusion_data = {
            'Predicted': ['Fraud', 'Fraud', 'Legitimate', 'Legitimate'],
            'Actual': ['Fraud', 'Legitimate', 'Fraud', 'Legitimate'],
            'Count': [
                results['true_positives'],
                results['false_positives'],
                results['false_negatives'],
                results['true_negatives']
            ]
        }
        
        confusion_df = pd.DataFrame(confusion_data)
        confusion_pivot = confusion_df.pivot(index='Predicted', columns='Actual', values='Count')
        
        fig = px.imshow(
            confusion_pivot,
            text_auto=True,
            aspect="auto",
            title="Confusion Matrix",
            color_continuous_scale='Blues'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Performance interpretation
        st.subheader("💡 Performance Interpretation")
        
        if results['precision'] >= 85 and results['recall'] >= 85:
            st.success("✅ Excellent performance! Rule is highly effective.")
        elif results['precision'] >= 70 and results['recall'] >= 70:
            st.info("⚠️ Good performance with room for improvement.")
        else:
            st.warning("🚨 Performance below targets. Consider rule optimization.")
        
        # Recommendations
        recommendations = []
        
        if results['precision'] < 80:
            recommendations.append("Consider increasing threshold to reduce false positives")
        
        if results['recall'] < 80:
            recommendations.append("Consider decreasing threshold to catch more fraud")
        
        if results['false_positive_rate'] > 5:
            recommendations.append("High false positive rate - review rule criteria")
        
        if recommendations:
            st.subheader("🔧 Recommendations")
            for rec in recommendations:
                st.write(f"• {rec}")
    
    def display_rule_comparison_results(self, comparison_results, primary_metric):
        """Display rule comparison results"""
        st.subheader("📈 Rule Comparison Results")
        
        # Create comparison dataframe
        comparison_df = pd.DataFrame(comparison_results)
        
        # Summary table
        display_columns = ['rule_name', 'precision', 'recall', 'f1_score', 'accuracy', 'false_positive_rate']
        display_df = comparison_df[display_columns].round(3)
        
        st.dataframe(display_df, use_container_width=True)
        
        # Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            # Bar chart comparison
            metrics = ['precision', 'recall', 'f1_score', 'accuracy']
            
            fig = go.Figure()
            
            for metric in metrics:
                fig.add_trace(go.Bar(
                    name=metric.replace('_', ' ').title(),
                    x=comparison_df['rule_name'],
                    y=comparison_df[metric]
                ))
            
            fig.update_layout(
                title='Performance Metrics Comparison',
                barmode='group',
                xaxis_tickangle=-45
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Radar chart
            fig = go.Figure()
            
            for _, rule in comparison_df.iterrows():
                fig.add_trace(go.Scatterpolar(
                    r=[rule['precision'], rule['recall'], rule['f1_score'], rule['accuracy']],
                    theta=['Precision', 'Recall', 'F1 Score', 'Accuracy'],
                    fill='toself',
                    name=rule['rule_name']
                ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )),
                showlegend=True,
                title="Performance Radar Chart"
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Best performing rule
        primary_metric_col = primary_metric.lower().replace(' ', '_')
        best_rule = comparison_df.loc[comparison_df[primary_metric_col].idxmax()]
        
        st.success(f"🏆 Best performing rule by {primary_metric}: **{best_rule['rule_name']}** ({best_rule[primary_metric_col]:.1f}%)")
    
    def display_scenario_results(self, results, scenario_name):
        """Display scenario testing results"""
        st.subheader(f"🎭 {scenario_name} Results")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Transactions Generated", results['transactions_generated'])
        
        with col2:
            st.metric("Fraud Transactions", results['fraud_transactions'])
        
        with col3:
            st.metric("Alerts Generated", results['alerts_generated'])
        
        with col4:
            st.metric("Detection Rate", f"{results['detection_rate']:.1f}%")
        
        # Results interpretation
        if results['detection_rate'] >= 90:
            st.success(f"✅ Excellent detection for {scenario_name}! System effectively caught {results['detection_rate']:.1f}% of fraud.")
        elif results['detection_rate'] >= 70:
            st.warning(f"⚠️ Moderate detection for {scenario_name}. {results['detection_rate']:.1f}% detection rate needs improvement.")
        else:
            st.error(f"🚨 Poor detection for {scenario_name}. Only {results['detection_rate']:.1f}% of fraud was caught.")
        
        # Alert details
        if len(results['alerts_detail']) > 0:
            st.subheader("🚨 Generated Alerts")
            st.dataframe(results['alerts_detail'], use_container_width=True)
    
    def display_performance_validation_results(self, results, targets):
        """Display performance validation results"""
        st.subheader("📊 Performance Validation Results")
        
        # Performance metrics vs targets
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            delta_detection = results['detection_rate'] - targets['detection_rate']
            st.metric(
                "Detection Rate",
                f"{results['detection_rate']:.1f}%",
                delta=f"{delta_detection:+.1f}%"
            )
        
        with col2:
            delta_precision = results['precision'] - targets['precision']
            st.metric(
                "Precision",
                f"{results['precision']:.1f}%",
                delta=f"{delta_precision:+.1f}%"
            )
        
        with col3:
            delta_fp = results['false_positive_rate'] - targets['false_positive_rate']
            st.metric(
                "False Positive Rate",
                f"{results['false_positive_rate']:.2f}%",
                delta=f"{delta_fp:+.2f}%",
                delta_color="inverse"
            )
        
        with col4:
            delta_response = results['avg_response_time'] - targets['response_time']
            st.metric(
                "Avg Response Time",
                f"{results['avg_response_time']:.1f}ms",
                delta=f"{delta_response:+.1f}ms",
                delta_color="inverse"
            )
        
        # Performance summary
        st.subheader("🎯 Performance Summary")
        
        passed_tests = 0
        total_tests = 4
        
        test_results = []
        
        if results['detection_rate'] >= targets['detection_rate']:
            test_results.append("✅ Detection Rate: PASS")
            passed_tests += 1
        else:
            test_results.append("❌ Detection Rate: FAIL")
        
        if results['precision'] >= targets['precision']:
            test_results.append("✅ Precision: PASS")
            passed_tests += 1
        else:
            test_results.append("❌ Precision: FAIL")
        
        if results['false_positive_rate'] <= targets['false_positive_rate']:
            test_results.append("✅ False Positive Rate: PASS")
            passed_tests += 1
        else:
            test_results.append("❌ False Positive Rate: FAIL")
        
        if results['avg_response_time'] <= targets['response_time']:
            test_results.append("✅ Response Time: PASS")
            passed_tests += 1
        else:
            test_results.append("❌ Response Time: FAIL")
        
        for result in test_results:
            st.write(result)
        
        # Overall assessment
        if passed_tests == total_tests:
            st.success(f"🎉 All performance targets met! ({passed_tests}/{total_tests})")
        elif passed_tests >= total_tests * 0.75:
            st.warning(f"⚠️ Most targets met. ({passed_tests}/{total_tests})")
        else:
            st.error(f"🚨 Performance targets not met. ({passed_tests}/{total_tests})")
        
        # Additional metrics
        st.subheader("📈 Additional Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Processing Time", f"{results['total_processing_time']:.0f}ms")
        
        with col2:
            st.metric("Throughput", f"{results['throughput']:.1f} TPS")
        
        with col3:
            st.metric("Test Duration", f"{results['total_duration']:.1f}s")
    
    def display_custom_rule_results(self, results, rule_definition):
        """Display custom rule test results"""
        st.subheader("🛠️ Custom Rule Test Results")
        
        st.write(f"**Rule:** {results['rule_name']}")
        st.write(f"**Test Data Size:** {results['test_data_size']} transactions")
        
        # Performance metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Alerts Triggered", results['triggered_count'])
        
        with col2:
            st.metric("Precision", f"{results['precision']:.1f}%")
        
        with col3:
            st.metric("Recall", f"{results['recall']:.1f}%")
        
        with col4:
            st.metric("False Positive Rate", f"{results['false_positive_rate']:.2f}%")
        
        # Rule effectiveness assessment
        if results['precision'] >= 80 and results['recall'] >= 70:
            st.success("✅ Custom rule shows good performance!")
        elif results['triggered_count'] == 0:
            st.warning("⚠️ Rule did not trigger on any transactions. Consider adjusting criteria.")
        else:
            st.info("ℹ️ Rule performance could be improved. Consider threshold adjustments.")
        
        # Rule definition display
        st.subheader("📋 Rule Definition")
        
        rule_info = {
            'Name': rule_definition['rule_name'],
            'Description': rule_definition['rule_description'],
            'SQL Condition': rule_definition['sql_condition'],
            'Threshold': rule_definition['threshold_value']
        }
        
        for key, value in rule_info.items():
            st.write(f"**{key}:** {value}")
