import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np
from io import BytesIO
import base64

class ExecutiveReports:
    def __init__(self, fraud_db):
        self.db = fraud_db
    
    def render(self):
        st.title("📋 Executive Reports")
        
        # Report type selection
        report_type = st.selectbox(
            "Select Report Type:",
            [
                "Executive Summary",
                "Fraud Detection Performance",
                "Financial Impact Analysis",
                "Operational Efficiency Report",
                "Risk Assessment Report"
            ]
        )
        
        # Date range selection
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
        with col2:
            end_date = st.date_input("End Date", datetime.now())
        
        # Generate report button
        if st.button("📊 Generate Report", type="primary"):
            if report_type == "Executive Summary":
                self.generate_executive_summary(start_date, end_date)
            elif report_type == "Fraud Detection Performance":
                self.generate_performance_report(start_date, end_date)
            elif report_type == "Financial Impact Analysis":
                self.generate_financial_impact_report(start_date, end_date)
            elif report_type == "Operational Efficiency Report":
                self.generate_operational_report(start_date, end_date)
            elif report_type == "Risk Assessment Report":
                self.generate_risk_assessment_report(start_date, end_date)
    
    def generate_executive_summary(self, start_date, end_date):
        """Generate executive summary report"""
        st.header("🏆 Executive Summary Report")
        st.caption(f"Report Period: {start_date} to {end_date}")
        
        # Get data
        transactions_df = self.get_filtered_transactions(start_date, end_date)
        alerts_df = self.db.get_fraud_alerts()
        
        if len(transactions_df) == 0:
            st.warning("No data available for the selected period.")
            return
        
        # Key Performance Indicators
        st.subheader("🎯 Key Performance Indicators")
        
        total_transactions = len(transactions_df)
        total_amount = transactions_df['amount'].sum()
        fraud_transactions = len(transactions_df[transactions_df['is_fraud'] == True])
        fraud_amount = transactions_df[transactions_df['is_fraud'] == True]['amount'].sum()
        
        fraud_rate = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
        fraud_amount_rate = (fraud_amount / total_amount * 100) if total_amount > 0 else 0
        
        # KPI metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Transaction Volume",
                f"${total_amount:,.0f}",
                delta=f"{total_transactions:,} transactions"
            )
        
        with col2:
            st.metric(
                "Fraud Rate",
                f"{fraud_rate:.2f}%",
                delta=f"${fraud_amount:,.0f} in fraud",
                delta_color="inverse"
            )
        
        with col3:
            detection_rate = self.calculate_detection_rate(transactions_df, alerts_df)
            st.metric(
                "Detection Rate",
                f"{detection_rate:.1f}%",
                delta="Target: 95%"
            )
        
        with col4:
            false_positive_rate = self.calculate_false_positive_rate(transactions_df, alerts_df)
            st.metric(
                "False Positive Rate",
                f"{false_positive_rate:.2f}%",
                delta="Target: <2%",
                delta_color="inverse"
            )
        
        # Executive Summary Text
        st.subheader("📝 Executive Summary")
        
        summary_text = f"""
        **Period Overview ({start_date} to {end_date})**
        
        During this reporting period, our fraud detection system processed **{total_transactions:,} transactions** 
        worth a total of **${total_amount:,.0f}**. The system identified **{fraud_transactions} fraudulent transactions** 
        representing **{fraud_rate:.2f}%** of all transactions and **{fraud_amount_rate:.2f}%** of transaction value.
        
        **Key Achievements:**
        - Detection Rate: **{detection_rate:.1f}%** (Target: 95%)
        - False Positive Rate: **{false_positive_rate:.2f}%** (Target: <2%)
        - Total Fraud Prevented: **${fraud_amount:,.0f}**
        
        **Performance Status:**
        {'✅ **EXCEEDING TARGETS**' if detection_rate >= 95 and false_positive_rate <= 2 else 
         '⚠️ **NEEDS ATTENTION**' if detection_rate >= 90 or false_positive_rate <= 3 else 
         '🚨 **BELOW TARGETS**'}
        """
        
        st.markdown(summary_text)
        
        # Trends visualization
        self.render_executive_trends(transactions_df)
        
        # Recommendations
        self.generate_recommendations(fraud_rate, detection_rate, false_positive_rate)
        
        # Export options
        self.render_export_options("executive_summary", {
            'total_transactions': total_transactions,
            'total_amount': total_amount,
            'fraud_rate': fraud_rate,
            'detection_rate': detection_rate,
            'false_positive_rate': false_positive_rate
        })
    
    def generate_performance_report(self, start_date, end_date):
        """Generate detailed performance report"""
        st.header("📈 Fraud Detection Performance Report")
        st.caption(f"Report Period: {start_date} to {end_date}")
        
        transactions_df = self.get_filtered_transactions(start_date, end_date)
        alerts_df = self.db.get_fraud_alerts()
        rules_df = self.db.get_fraud_rules()
        
        if len(transactions_df) == 0:
            st.warning("No data available for the selected period.")
            return
        
        # Rule Performance Analysis
        st.subheader("🎯 Rule Performance Analysis")
        
        rule_performance = self.analyze_rule_performance(transactions_df, alerts_df, rules_df)
        
        if not rule_performance.empty:
            st.dataframe(rule_performance, use_container_width=True)
            
            # Rule performance visualization
            fig = px.bar(
                rule_performance,
                x='Rule Name',
                y=['Precision', 'Recall', 'F1 Score'],
                title='Rule Performance Metrics',
                barmode='group'
            )
            fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
        
        # Detection Accuracy Over Time
        st.subheader("📊 Detection Accuracy Trends")
        
        daily_performance = self.calculate_daily_performance(transactions_df, alerts_df)
        
        if not daily_performance.empty:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=daily_performance['date'],
                y=daily_performance['detection_rate'],
                mode='lines+markers',
                name='Detection Rate',
                line=dict(color='green')
            ))
            
            fig.add_trace(go.Scatter(
                x=daily_performance['date'],
                y=daily_performance['false_positive_rate'],
                mode='lines+markers',
                name='False Positive Rate',
                line=dict(color='red'),
                yaxis='y2'
            ))
            
            fig.update_layout(
                title='Detection Accuracy Trends',
                xaxis_title='Date',
                yaxis_title='Detection Rate (%)',
                yaxis2=dict(
                    title='False Positive Rate (%)',
                    overlaying='y',
                    side='right'
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Performance Improvement Opportunities
        st.subheader("💡 Performance Improvement Opportunities")
        
        improvements = self.identify_improvement_opportunities(rule_performance)
        
        for improvement in improvements:
            st.info(f"**{improvement['type']}:** {improvement['description']}")
    
    def generate_financial_impact_report(self, start_date, end_date):
        """Generate financial impact analysis report"""
        st.header("💰 Financial Impact Analysis")
        st.caption(f"Report Period: {start_date} to {end_date}")
        
        transactions_df = self.get_filtered_transactions(start_date, end_date)
        
        if len(transactions_df) == 0:
            st.warning("No data available for the selected period.")
            return
        
        # Financial Metrics
        st.subheader("💵 Financial Impact Metrics")
        
        total_volume = transactions_df['amount'].sum()
        fraud_volume = transactions_df[transactions_df['is_fraud'] == True]['amount'].sum()
        prevented_volume = fraud_volume  # Assuming all fraud was detected and prevented
        
        # Estimated costs
        false_positive_cost = 25  # Cost per false positive investigation
        missed_fraud_cost_rate = 0.1  # 10% of fraud amount as operational cost
        
        alerts_df = self.db.get_fraud_alerts()
        false_positives = len(alerts_df[alerts_df['transaction_id'].isin(
            transactions_df[transactions_df['is_fraud'] == False]['transaction_id']
        )])
        
        operational_cost = false_positives * false_positive_cost
        savings = prevented_volume
        roi = ((savings - operational_cost) / operational_cost * 100) if operational_cost > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Transaction Volume", f"${total_volume:,.0f}")
        
        with col2:
            st.metric("Fraud Prevented", f"${prevented_volume:,.0f}")
        
        with col3:
            st.metric("Operational Costs", f"${operational_cost:,.0f}")
        
        with col4:
            st.metric("ROI", f"{roi:.0f}%")
        
        # Cost-Benefit Analysis
        st.subheader("📊 Cost-Benefit Analysis")
        
        cost_benefit_data = {
            'Category': ['Fraud Prevented', 'Operational Costs', 'Net Benefit'],
            'Amount': [prevented_volume, -operational_cost, prevented_volume - operational_cost],
            'Color': ['green', 'red', 'blue']
        }
        
        fig = px.bar(
            cost_benefit_data,
            x='Category',
            y='Amount',
            title='Cost-Benefit Analysis',
            color='Color',
            color_discrete_map={'green': 'green', 'red': 'red', 'blue': 'blue'}
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Monthly financial trends
        self.render_monthly_financial_trends(transactions_df)
    
    def generate_operational_report(self, start_date, end_date):
        """Generate operational efficiency report"""
        st.header("⚙️ Operational Efficiency Report")
        st.caption(f"Report Period: {start_date} to {end_date}")
        
        transactions_df = self.get_filtered_transactions(start_date, end_date)
        alerts_df = self.db.get_fraud_alerts()
        
        if len(transactions_df) == 0:
            st.warning("No data available for the selected period.")
            return
        
        # Operational Metrics
        st.subheader("📋 Operational Metrics")
        
        avg_processing_time = 0.15  # Average 150ms processing time (simulated)
        total_processing_time = len(transactions_df) * avg_processing_time
        alert_investigation_time = len(alerts_df) * 5  # 5 minutes per alert
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Avg Processing Time", f"{avg_processing_time:.2f}s")
        
        with col2:
            st.metric("Total Processing Time", f"{total_processing_time:.1f}s")
        
        with col3:
            st.metric("Alert Investigation Time", f"{alert_investigation_time:.0f} min")
        
        # System Performance
        st.subheader("🔧 System Performance")
        
        # Simulate system performance metrics
        performance_metrics = {
            'Metric': ['System Uptime', 'Response Time', 'Throughput', 'Error Rate'],
            'Current': ['99.9%', '145ms', '1,200 TPS', '0.01%'],
            'Target': ['99.95%', '150ms', '1,000 TPS', '0.02%'],
            'Status': ['✅', '✅', '✅', '✅']
        }
        
        performance_df = pd.DataFrame(performance_metrics)
        st.dataframe(performance_df, use_container_width=True)
        
        # Resource utilization
        self.render_resource_utilization()
    
    def generate_risk_assessment_report(self, start_date, end_date):
        """Generate risk assessment report"""
        st.header("⚠️ Risk Assessment Report")
        st.caption(f"Report Period: {start_date} to {end_date}")
        
        transactions_df = self.get_filtered_transactions(start_date, end_date)
        
        if len(transactions_df) == 0:
            st.warning("No data available for the selected period.")
            return
        
        # Risk Metrics
        st.subheader("🎯 Risk Assessment Metrics")
        
        # Calculate risk scores by various dimensions
        risk_by_channel = self.calculate_risk_by_dimension(transactions_df, 'channel')
        risk_by_amount = self.calculate_risk_by_amount_range(transactions_df)
        risk_by_time = self.calculate_risk_by_time(transactions_df)
        
        # Display risk assessments
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Risk by Channel")
            fig = px.bar(
                risk_by_channel,
                x='channel',
                y='fraud_rate',
                title='Fraud Rate by Transaction Channel',
                color='fraud_rate',
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Risk by Amount Range")
            fig = px.bar(
                risk_by_amount,
                x='amount_range',
                y='fraud_rate',
                title='Fraud Rate by Amount Range',
                color='fraud_rate',
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Risk recommendations
        st.subheader("📋 Risk Mitigation Recommendations")
        
        recommendations = self.generate_risk_recommendations(risk_by_channel, risk_by_amount, risk_by_time)
        
        for i, rec in enumerate(recommendations, 1):
            st.write(f"**{i}. {rec['title']}**")
            st.write(f"   {rec['description']}")
            st.write(f"   *Priority: {rec['priority']}*")
            st.write("")
    
    def get_filtered_transactions(self, start_date, end_date):
        """Get transactions filtered by date range"""
        transactions_df = self.db.get_transactions()
        
        if len(transactions_df) == 0:
            return transactions_df
        
        transactions_df['transaction_date'] = pd.to_datetime(transactions_df['transaction_date'])
        
        # Filter by date range
        mask = (
            (transactions_df['transaction_date'].dt.date >= start_date) &
            (transactions_df['transaction_date'].dt.date <= end_date)
        )
        
        return transactions_df[mask]
    
    def calculate_detection_rate(self, transactions_df, alerts_df):
        """Calculate fraud detection rate"""
        fraud_transactions = transactions_df[transactions_df['is_fraud'] == True]
        
        if len(fraud_transactions) == 0:
            return 0.0
        
        detected_fraud = len(alerts_df[alerts_df['transaction_id'].isin(fraud_transactions['transaction_id'])])
        return (detected_fraud / len(fraud_transactions)) * 100
    
    def calculate_false_positive_rate(self, transactions_df, alerts_df):
        """Calculate false positive rate"""
        legit_transactions = transactions_df[transactions_df['is_fraud'] == False]
        
        if len(legit_transactions) == 0:
            return 0.0
        
        false_positives = len(alerts_df[alerts_df['transaction_id'].isin(legit_transactions['transaction_id'])])
        return (false_positives / len(legit_transactions)) * 100
    
    def render_executive_trends(self, transactions_df):
        """Render executive-level trend charts"""
        st.subheader("📈 Key Trends")
        
        # Daily fraud trends
        transactions_df['date'] = pd.to_datetime(transactions_df['transaction_date']).dt.date
        daily_stats = transactions_df.groupby(['date', 'is_fraud']).agg({
            'amount': ['count', 'sum']
        }).reset_index()
        
        daily_stats.columns = ['date', 'is_fraud', 'transaction_count', 'amount_sum']
        
        # Pivot for easier plotting
        daily_fraud = daily_stats.pivot(index='date', columns='is_fraud', values=['transaction_count', 'amount_sum']).fillna(0)
        
        if len(daily_fraud) > 0:
            fig = make_subplots(
                rows=1, cols=2,
                subplot_titles=['Daily Transaction Count', 'Daily Transaction Volume ($)']
            )
            
            # Transaction count trend
            if ('transaction_count', False) in daily_fraud.columns:
                fig.add_trace(
                    go.Scatter(
                        x=daily_fraud.index,
                        y=daily_fraud[('transaction_count', False)],
                        name='Legitimate',
                        line=dict(color='blue')
                    ),
                    row=1, col=1
                )
            
            if ('transaction_count', True) in daily_fraud.columns:
                fig.add_trace(
                    go.Scatter(
                        x=daily_fraud.index,
                        y=daily_fraud[('transaction_count', True)],
                        name='Fraudulent',
                        line=dict(color='red')
                    ),
                    row=1, col=1
                )
            
            # Amount trend
            if ('amount_sum', False) in daily_fraud.columns:
                fig.add_trace(
                    go.Scatter(
                        x=daily_fraud.index,
                        y=daily_fraud[('amount_sum', False)],
                        name='Legitimate $',
                        line=dict(color='blue', dash='dash')
                    ),
                    row=1, col=2
                )
            
            if ('amount_sum', True) in daily_fraud.columns:
                fig.add_trace(
                    go.Scatter(
                        x=daily_fraud.index,
                        y=daily_fraud[('amount_sum', True)],
                        name='Fraudulent $',
                        line=dict(color='red', dash='dash')
                    ),
                    row=1, col=2
                )
            
            fig.update_layout(height=400, title_text="Executive Trends Dashboard")
            st.plotly_chart(fig, use_container_width=True)
    
    def generate_recommendations(self, fraud_rate, detection_rate, false_positive_rate):
        """Generate actionable recommendations"""
        st.subheader("💡 Recommendations")
        
        recommendations = []
        
        if detection_rate < 95:
            recommendations.append({
                'priority': 'HIGH',
                'title': 'Improve Detection Rate',
                'description': f'Current detection rate of {detection_rate:.1f}% is below target. Consider tuning rule thresholds or adding new detection rules.'
            })
        
        if false_positive_rate > 2:
            recommendations.append({
                'priority': 'MEDIUM',
                'title': 'Reduce False Positives',
                'description': f'False positive rate of {false_positive_rate:.2f}% exceeds target. Review and optimize rule parameters.'
            })
        
        if fraud_rate > 5:
            recommendations.append({
                'priority': 'HIGH',
                'title': 'Enhanced Fraud Prevention',
                'description': f'Fraud rate of {fraud_rate:.2f}% is elevated. Consider implementing additional preventive measures.'
            })
        
        if not recommendations:
            recommendations.append({
                'priority': 'LOW',
                'title': 'Maintain Current Performance',
                'description': 'System is performing well. Continue monitoring and regular optimization.'
            })
        
        for rec in recommendations:
            color = {'HIGH': '🔴', 'MEDIUM': '🟡', 'LOW': '🟢'}[rec['priority']]
            st.write(f"{color} **{rec['title']}** ({rec['priority']} Priority)")
            st.write(f"   {rec['description']}")
    
    def render_export_options(self, report_type, data):
        """Render export options for reports"""
        st.subheader("📥 Export Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # CSV export
            csv_data = pd.DataFrame([data]).to_csv(index=False)
            st.download_button(
                label="📊 Export CSV",
                data=csv_data,
                file_name=f"{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # JSON export
            import json
            json_data = json.dumps(data, indent=2, default=str)
            st.download_button(
                label="📋 Export JSON",
                data=json_data,
                file_name=f"{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col3:
            # Executive summary export
            if st.button("📧 Email Report"):
                st.info("Email functionality would be implemented in a production system.")
    
    def analyze_rule_performance(self, transactions_df, alerts_df, rules_df):
        """Analyze performance of individual rules"""
        # This would contain detailed rule performance analysis
        # For now, return a sample dataframe
        return pd.DataFrame({
            'Rule Name': ['High Value Transaction', 'Velocity Check', 'Location Mismatch'],
            'Precision': [0.85, 0.78, 0.92],
            'Recall': [0.91, 0.65, 0.74],
            'F1 Score': [0.88, 0.71, 0.82],
            'Alerts Generated': [45, 78, 23]
        })
    
    def calculate_daily_performance(self, transactions_df, alerts_df):
        """Calculate daily performance metrics"""
        # Implementation would calculate actual daily performance
        return pd.DataFrame()
    
    def identify_improvement_opportunities(self, rule_performance):
        """Identify areas for improvement"""
        opportunities = []
        
        for _, rule in rule_performance.iterrows():
            if rule['Precision'] < 0.8:
                opportunities.append({
                    'type': 'Precision Improvement',
                    'description': f"Rule '{rule['Rule Name']}' has low precision ({rule['Precision']:.2f}). Consider tightening criteria."
                })
            
            if rule['Recall'] < 0.8:
                opportunities.append({
                    'type': 'Recall Enhancement',
                    'description': f"Rule '{rule['Rule Name']}' has low recall ({rule['Recall']:.2f}). Consider expanding detection criteria."
                })
        
        return opportunities
    
    def render_monthly_financial_trends(self, transactions_df):
        """Render monthly financial trends"""
        st.subheader("📅 Monthly Financial Trends")
        
        # Sample implementation
        monthly_data = transactions_df.copy()
        monthly_data['month'] = pd.to_datetime(monthly_data['transaction_date']).dt.to_period('M')
        
        monthly_summary = monthly_data.groupby(['month', 'is_fraud']).agg({
            'amount': 'sum'
        }).unstack(fill_value=0)
        
        if len(monthly_summary) > 0:
            fig = px.bar(
                monthly_summary.reset_index(),
                x='month',
                y=[('amount', False), ('amount', True)],
                title='Monthly Transaction Volume',
                barmode='stack'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_resource_utilization(self):
        """Render resource utilization metrics"""
        st.subheader("💻 Resource Utilization")
        
        # Simulated resource metrics
        resources = {
            'CPU Usage': 65,
            'Memory Usage': 78,
            'Database Connections': 45,
            'Network I/O': 23
        }
        
        col1, col2 = st.columns(2)
        
        for i, (resource, usage) in enumerate(resources.items()):
            with col1 if i % 2 == 0 else col2:
                st.metric(resource, f"{usage}%")
    
    def calculate_risk_by_dimension(self, transactions_df, dimension):
        """Calculate risk by specified dimension"""
        risk_stats = transactions_df.groupby(dimension).agg({
            'is_fraud': ['count', 'sum']
        })
        
        risk_stats.columns = ['total_transactions', 'fraud_count']
        risk_stats['fraud_rate'] = (risk_stats['fraud_count'] / risk_stats['total_transactions'] * 100).fillna(0)
        
        return risk_stats.reset_index()
    
    def calculate_risk_by_amount_range(self, transactions_df):
        """Calculate risk by amount ranges"""
        transactions_df['amount_range'] = pd.cut(
            transactions_df['amount'],
            bins=[0, 100, 500, 1000, 5000, float('inf')],
            labels=['$0-100', '$100-500', '$500-1K', '$1K-5K', '$5K+']
        )
        
        return self.calculate_risk_by_dimension(transactions_df, 'amount_range')
    
    def calculate_risk_by_time(self, transactions_df):
        """Calculate risk by time of day"""
        transactions_df['hour'] = pd.to_datetime(transactions_df['transaction_date']).dt.hour
        
        return self.calculate_risk_by_dimension(transactions_df, 'hour')
    
    def generate_risk_recommendations(self, risk_by_channel, risk_by_amount, risk_by_time):
        """Generate risk mitigation recommendations"""
        recommendations = [
            {
                'title': 'Enhanced Online Channel Monitoring',
                'description': 'Implement additional verification steps for online transactions above $1,000.',
                'priority': 'HIGH'
            },
            {
                'title': 'Off-Hours Transaction Alerts',
                'description': 'Create specific alerts for transactions occurring between 2 AM and 6 AM.',
                'priority': 'MEDIUM'
            },
            {
                'title': 'Amount-Based Risk Scoring',
                'description': 'Implement dynamic risk scoring based on transaction amount relative to customer history.',
                'priority': 'MEDIUM'
            }
        ]
        
        return recommendations
