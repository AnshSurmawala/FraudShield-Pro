import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import numpy as np

class FraudDashboard:
    def __init__(self, fraud_db):
        self.db = fraud_db
    
    def render(self):
        st.title("🛡️ Fraud Detection Dashboard")
        
        # Auto-refresh option
        auto_refresh = st.sidebar.checkbox("Auto-refresh (30s)", value=False)
        if auto_refresh:
            # Note: In a real deployment, you'd implement proper auto-refresh
            pass
        
        # Execute fraud rules on current data
        if st.sidebar.button("🔄 Run Fraud Detection"):
            with st.spinner("Running fraud detection rules..."):
                self.db.execute_fraud_rules()
            st.sidebar.success("Fraud detection completed!")
        
        # Main dashboard content
        self.render_key_metrics()
        self.render_fraud_trends()
        self.render_rule_performance()
        self.render_recent_alerts()
        self.render_transaction_analysis()
    
    def render_key_metrics(self):
        """Render key performance metrics"""
        st.subheader("📊 Key Metrics")
        
        # Get data
        transactions_df = self.db.get_transactions()
        alerts_df = self.db.get_fraud_alerts()
        
        if len(transactions_df) == 0:
            st.warning("No transaction data available. Please generate sample data first.")
            return
        
        # Calculate metrics
        total_transactions = len(transactions_df)
        fraud_transactions = len(transactions_df[transactions_df['is_fraud'] == True])
        total_alerts = len(alerts_df)
        
        # Calculate fraud rate
        fraud_rate = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
        
        # Calculate detection rate (alerts generated for fraud transactions)
        detected_fraud = len(alerts_df[alerts_df['transaction_id'].isin(
            transactions_df[transactions_df['is_fraud'] == True]['transaction_id']
        )])
        detection_rate = (detected_fraud / fraud_transactions * 100) if fraud_transactions > 0 else 0
        
        # Calculate false positive rate
        false_positives = len(alerts_df[alerts_df['transaction_id'].isin(
            transactions_df[transactions_df['is_fraud'] == False]['transaction_id']
        )])
        false_positive_rate = (false_positives / (total_transactions - fraud_transactions) * 100) if (total_transactions - fraud_transactions) > 0 else 0
        
        # Display metrics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric(
                label="Total Transactions",
                value=f"{total_transactions:,}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="Fraud Rate",
                value=f"{fraud_rate:.2f}%",
                delta=f"{fraud_rate - 5:.2f}%" if fraud_rate > 5 else f"{fraud_rate - 5:.2f}%",
                delta_color="inverse"
            )
        
        with col3:
            st.metric(
                label="Detection Rate",
                value=f"{detection_rate:.1f}%",
                delta=f"{detection_rate - 85:.1f}%" if detection_rate > 85 else f"{detection_rate - 85:.1f}%"
            )
        
        with col4:
            st.metric(
                label="False Positive Rate",
                value=f"{false_positive_rate:.2f}%",
                delta=f"{false_positive_rate - 2:.2f}%" if false_positive_rate > 2 else f"{false_positive_rate - 2:.2f}%",
                delta_color="inverse"
            )
        
        with col5:
            st.metric(
                label="Total Alerts",
                value=f"{total_alerts:,}",
                delta=None
            )
    
    def render_fraud_trends(self):
        """Render fraud trends over time"""
        st.subheader("📈 Fraud Trends")
        
        transactions_df = self.db.get_transactions()
        
        if len(transactions_df) == 0:
            st.info("No data available for trend analysis.")
            return
        
        # Convert transaction_date to datetime
        transactions_df['transaction_date'] = pd.to_datetime(transactions_df['transaction_date'])
        transactions_df['date'] = transactions_df['transaction_date'].dt.date
        
        # Group by date and fraud status
        daily_stats = transactions_df.groupby(['date', 'is_fraud']).size().unstack(fill_value=0)
        daily_stats = daily_stats.reset_index()
        
        # Calculate daily fraud rate
        daily_stats['total'] = daily_stats.get(False, 0) + daily_stats.get(True, 0)
        daily_stats['fraud_rate'] = (daily_stats.get(True, 0) / daily_stats['total'] * 100).fillna(0)
        
        # Create time series chart
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=['Daily Transaction Volume', 'Daily Fraud Rate'],
            vertical_spacing=0.1
        )
        
        # Transaction volume
        if False in daily_stats.columns:
            fig.add_trace(
                go.Scatter(
                    x=daily_stats['date'],
                    y=daily_stats[False],
                    name='Legitimate',
                    fill='tonexty',
                    stackgroup='one',
                    line=dict(color='green')
                ),
                row=1, col=1
            )
        
        if True in daily_stats.columns:
            fig.add_trace(
                go.Scatter(
                    x=daily_stats['date'],
                    y=daily_stats[True],
                    name='Fraudulent',
                    fill='tonexty',
                    stackgroup='one',
                    line=dict(color='red')
                ),
                row=1, col=1
            )
        
        # Fraud rate
        fig.add_trace(
            go.Scatter(
                x=daily_stats['date'],
                y=daily_stats['fraud_rate'],
                name='Fraud Rate (%)',
                line=dict(color='orange', width=3)
            ),
            row=2, col=1
        )
        
        fig.update_layout(height=500, title_text="Fraud Trends Over Time")
        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Transactions", row=1, col=1)
        fig.update_yaxes(title_text="Fraud Rate (%)", row=2, col=1)
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_rule_performance(self):
        """Render rule performance analysis"""
        st.subheader("🎯 Rule Performance")
        
        alerts_df = self.db.get_fraud_alerts()
        rules_df = self.db.get_fraud_rules()
        
        if len(alerts_df) == 0:
            st.info("No alerts generated yet. Run fraud detection first.")
            return
        
        # Analyze rule performance
        rule_stats = alerts_df.groupby('rule_name').agg({
            'alert_id': 'count',
            'confidence_score': ['mean', 'std']
        }).round(3)
        
        rule_stats.columns = ['Alerts Generated', 'Avg Confidence', 'Confidence Std']
        rule_stats = rule_stats.reset_index()
        
        # Display rule performance table
        st.dataframe(rule_stats, use_container_width=True)
        
        # Rule performance visualization
        col1, col2 = st.columns(2)
        
        with col1:
            # Alerts by rule
            fig_alerts = px.bar(
                rule_stats,
                x='rule_name',
                y='Alerts Generated',
                title='Alerts Generated by Rule',
                color='Alerts Generated',
                color_continuous_scale='Blues'
            )
            fig_alerts.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_alerts, use_container_width=True)
        
        with col2:
            # Average confidence by rule
            fig_confidence = px.bar(
                rule_stats,
                x='rule_name',
                y='Avg Confidence',
                title='Average Confidence Score by Rule',
                color='Avg Confidence',
                color_continuous_scale='Greens'
            )
            fig_confidence.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_confidence, use_container_width=True)
    
    def render_recent_alerts(self):
        """Render recent fraud alerts"""
        st.subheader("🚨 Recent Fraud Alerts")
        
        alerts_df = self.db.get_fraud_alerts()
        
        if len(alerts_df) == 0:
            st.info("No recent alerts.")
            return
        
        # Get recent alerts (last 50)
        recent_alerts = alerts_df.head(50)
        
        # Format for display
        display_alerts = recent_alerts[[
            'alert_date', 'rule_name', 'amount', 'customer_id', 
            'confidence_score', 'status'
        ]].copy()
        
        display_alerts['alert_date'] = pd.to_datetime(display_alerts['alert_date'])
        display_alerts['amount'] = display_alerts['amount'].apply(lambda x: f"${x:,.2f}")
        display_alerts['confidence_score'] = display_alerts['confidence_score'].round(3)
        
        # Add color coding for status
        def color_status(val):
            if val == 'PENDING':
                return 'background-color: #fff3cd'
            elif val == 'CONFIRMED':
                return 'background-color: #f8d7da'
            elif val == 'FALSE_POSITIVE':
                return 'background-color: #d1ecf1'
            return ''
        
        styled_alerts = display_alerts.style.applymap(color_status, subset=['status'])
        st.dataframe(styled_alerts, use_container_width=True)
        
        # Alert actions
        if len(recent_alerts) > 0:
            st.subheader("🔧 Alert Actions")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("Mark All as Reviewed"):
                    # In a real system, you'd update the alert status
                    st.success("All alerts marked as reviewed!")
            
            with col2:
                export_csv = display_alerts.to_csv(index=False)
                st.download_button(
                    label="📥 Export Alerts CSV",
                    data=export_csv,
                    file_name=f"fraud_alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with col3:
                if st.button("🔄 Refresh Alerts"):
                    st.rerun()
    
    def render_transaction_analysis(self):
        """Render transaction analysis charts"""
        st.subheader("💳 Transaction Analysis")
        
        transactions_df = self.db.get_transactions()
        
        if len(transactions_df) == 0:
            st.info("No transaction data available.")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Amount distribution by fraud status
            fig_amount = px.histogram(
                transactions_df,
                x='amount',
                color='is_fraud',
                title='Transaction Amount Distribution',
                nbins=50,
                color_discrete_map={True: 'red', False: 'blue'}
            )
            fig_amount.update_layout(
                xaxis_title="Transaction Amount ($)",
                yaxis_title="Count"
            )
            st.plotly_chart(fig_amount, use_container_width=True)
        
        with col2:
            # Channel analysis
            channel_fraud = transactions_df.groupby(['channel', 'is_fraud']).size().unstack(fill_value=0)
            # Safely calculate fraud rate, handling cases where True or False columns might not exist
            if True in channel_fraud.columns and False in channel_fraud.columns:
                channel_fraud_rate = (channel_fraud[True] / (channel_fraud[True] + channel_fraud[False]) * 100).fillna(0)
            elif True in channel_fraud.columns:
                channel_fraud_rate = pd.Series([100.0] * len(channel_fraud), index=channel_fraud.index)
            else:
                channel_fraud_rate = pd.Series([0.0] * len(channel_fraud), index=channel_fraud.index)
            
            fig_channel = px.bar(
                x=channel_fraud_rate.index,
                y=channel_fraud_rate.values,
                title='Fraud Rate by Channel',
                labels={'x': 'Channel', 'y': 'Fraud Rate (%)'},
                color=channel_fraud_rate.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_channel, use_container_width=True)
        
        # Time-based analysis
        st.subheader("⏰ Time-based Analysis")
        
        transactions_df['transaction_date'] = pd.to_datetime(transactions_df['transaction_date'])
        transactions_df['hour'] = transactions_df['transaction_date'].dt.hour
        
        hourly_fraud = transactions_df.groupby(['hour', 'is_fraud']).size().unstack(fill_value=0)
        # Safely calculate fraud rate, handling cases where True or False columns might not exist
        if True in hourly_fraud.columns and False in hourly_fraud.columns:
            hourly_fraud_rate = (hourly_fraud[True] / (hourly_fraud[True] + hourly_fraud[False]) * 100).fillna(0)
        elif True in hourly_fraud.columns:
            hourly_fraud_rate = pd.Series([100.0] * len(hourly_fraud), index=hourly_fraud.index)
        else:
            hourly_fraud_rate = pd.Series([0.0] * len(hourly_fraud), index=hourly_fraud.index)
        
        fig_hourly = px.line(
            x=hourly_fraud_rate.index,
            y=hourly_fraud_rate.values,
            title='Fraud Rate by Hour of Day',
            labels={'x': 'Hour of Day', 'y': 'Fraud Rate (%)'},
            markers=True
        )
        fig_hourly.update_layout(
            xaxis=dict(tickmode='linear', tick0=0, dtick=2)
        )
        st.plotly_chart(fig_hourly, use_container_width=True)
        
        # Geographic analysis
        if 'location_state' in transactions_df.columns:
            st.subheader("🗺️ Geographic Analysis")
            
            state_fraud = transactions_df.groupby(['location_state', 'is_fraud']).size().unstack(fill_value=0)
            # Safely calculate fraud rate, handling cases where True or False columns might not exist
            if True in state_fraud.columns and False in state_fraud.columns:
                state_fraud_rate = (state_fraud[True] / (state_fraud[True] + state_fraud[False]) * 100).fillna(0)
            elif True in state_fraud.columns:
                state_fraud_rate = pd.Series([100.0] * len(state_fraud), index=state_fraud.index)
            else:
                state_fraud_rate = pd.Series([0.0] * len(state_fraud), index=state_fraud.index)
            state_fraud_rate = state_fraud_rate.sort_values(ascending=False).head(10)
            
            fig_geo = px.bar(
                x=state_fraud_rate.index,
                y=state_fraud_rate.values,
                title='Top 10 States by Fraud Rate',
                labels={'x': 'State', 'y': 'Fraud Rate (%)'},
                color=state_fraud_rate.values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_geo, use_container_width=True)
