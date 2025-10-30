import streamlit as st
import sys
import os

# Add the current directory to the path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.fraud_db import FraudDatabase

def main():
    st.set_page_config(
        page_title="Fraud Detection System",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize database using cache for better performance
    @st.cache_resource
    def get_fraud_db():
        db = FraudDatabase()
        db.initialize_database()
        return db
    
    # Get cached database instance
    fraud_db = get_fraud_db()
    
    # Sidebar navigation
    st.sidebar.title("🛡️ Fraud Detection System")
    
    page = st.sidebar.selectbox(
        "Navigate to:",
        [
            "Fraud Dashboard",
            "Rule Testing",
            "Threshold Optimization",
            "Executive Reports",
            "Database Management"
        ]
    )
    
    # Main content area
    if page == "Fraud Dashboard":
        from dashboard.fraud_dashboard import FraudDashboard
        dashboard = FraudDashboard(fraud_db)
        dashboard.render()
    
    elif page == "Rule Testing":
        from dashboard.rule_testing import RuleTesting
        rule_testing = RuleTesting(fraud_db)
        rule_testing.render()
    
    elif page == "Threshold Optimization":
        from fraud_engine.optimizer import ThresholdOptimizer
        optimizer = ThresholdOptimizer(fraud_db)
        optimizer.render()
    
    elif page == "Executive Reports":
        from dashboard.executive_reports import ExecutiveReports
        reports = ExecutiveReports(fraud_db)
        reports.render()
    
    elif page == "Database Management":
        render_database_management(fraud_db)

def render_database_management(fraud_db):
    st.title("Database Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Generate Sample Data", type="primary"):
            with st.spinner("Generating sample data..."):
                fraud_db.generate_sample_data()
            st.success("Sample data generated successfully!")
    
    with col2:
        if st.button("Clear All Data", type="secondary"):
            fraud_db.clear_all_data()
            st.success("All data cleared!")
    
    with col3:
        if st.button("Reset Database", type="secondary"):
            fraud_db.reset_database()
            st.success("Database reset!")
    
    # Display current data statistics
    st.subheader("Database Statistics")
    stats = fraud_db.get_database_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Transactions", stats.get('transactions', 0))
    with col2:
        st.metric("Fraud Cases", stats.get('fraud_cases', 0))
    with col3:
        st.metric("Customers", stats.get('customers', 0))
    with col4:
        st.metric("Detection Rules", stats.get('rules', 0))

if __name__ == "__main__":
    main()
