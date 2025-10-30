import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from fraud_engine.rules import FraudRulesEngine

class ThresholdOptimizer:
    def __init__(self, fraud_db):
        self.db = fraud_db
        self.rules_engine = FraudRulesEngine(fraud_db)
    
    def render(self):
        st.title("🎯 Threshold Optimization")
        
        # Get available rules
        rules_df = self.db.get_fraud_rules()
        
        if len(rules_df) == 0:
            st.warning("No fraud rules available. Please initialize the database first.")
            return
        
        # Rule selection
        col1, col2 = st.columns(2)
        
        with col1:
            selected_rule = st.selectbox(
                "Select Rule to Optimize:",
                options=rules_df['rule_id'].tolist(),
                format_func=lambda x: rules_df[rules_df['rule_id'] == x]['rule_name'].iloc[0]
            )
        
        with col2:
            optimization_metric = st.selectbox(
                "Optimization Target:",
                ['F1 Score', 'Precision', 'Recall', 'Accuracy']
            )
        
        if st.button("Run Threshold Optimization", type="primary"):
            with st.spinner("Optimizing thresholds..."):
                results = self.optimize_threshold(selected_rule, optimization_metric.lower().replace(' ', '_'))
            
            if results:
                self.display_optimization_results(results)
        
        # Historical performance analysis
        st.subheader("📊 Historical Performance Analysis")
        
        if st.button("Analyze All Rules Performance"):
            self.analyze_all_rules_performance()
        
        # Threshold sensitivity analysis
        st.subheader("📈 Threshold Sensitivity Analysis")
        
        if st.button("Run Sensitivity Analysis"):
            self.run_sensitivity_analysis(selected_rule)
    
    def optimize_threshold(self, rule_id, target_metric='f1_score'):
        """Optimize threshold for a specific rule"""
        # Get rule details
        rules_df = self.db.get_fraud_rules()
        rule_info = rules_df[rules_df['rule_id'] == rule_id].iloc[0]
        
        # Get test data
        transactions_df = self.db.get_transactions()
        
        if len(transactions_df) == 0:
            st.error("No transaction data available for optimization.")
            return None
        
        # Define threshold range based on rule type
        original_threshold = rule_info['threshold_value']
        
        if rule_info['rule_name'] == 'High Value Transaction':
            threshold_range = np.linspace(500, 10000, 50)
        elif rule_info['rule_name'] == 'Velocity Check':
            threshold_range = np.linspace(1, 20, 20)
        elif rule_info['rule_name'] == 'Location Mismatch':
            threshold_range = np.linspace(1, 5, 5)
        else:
            # Generic range
            threshold_range = np.linspace(original_threshold * 0.1, original_threshold * 3, 30)
        
        # Test each threshold
        results = []
        
        for threshold in threshold_range:
            # Temporarily update rule threshold
            temp_rule = rule_info.copy()
            temp_rule['threshold_value'] = threshold
            
            # Test performance
            performance = self.rules_engine.test_rule_performance(rule_id, transactions_df)
            
            if performance:
                performance['threshold'] = threshold
                results.append(performance)
        
        if not results:
            return None
        
        # Find optimal threshold
        results_df = pd.DataFrame(results)
        
        if target_metric in results_df.columns:
            optimal_idx = results_df[target_metric].idxmax()
            optimal_result = results_df.iloc[optimal_idx]
            
            return {
                'rule_info': rule_info,
                'original_threshold': original_threshold,
                'optimal_threshold': optimal_result['threshold'],
                'original_performance': results_df[results_df['threshold'] == original_threshold].iloc[0] if len(results_df[results_df['threshold'] == original_threshold]) > 0 else None,
                'optimal_performance': optimal_result,
                'all_results': results_df,
                'target_metric': target_metric
            }
        
        return None
    
    def display_optimization_results(self, results):
        """Display optimization results"""
        rule_info = results['rule_info']
        original_threshold = results['original_threshold']
        optimal_threshold = results['optimal_threshold']
        
        st.success(f"✅ Optimization completed for rule: {rule_info['rule_name']}")
        
        # Display threshold comparison
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Original Threshold",
                f"{original_threshold:,.2f}",
                delta=None
            )
        
        with col2:
            st.metric(
                "Optimal Threshold",
                f"{optimal_threshold:,.2f}",
                delta=f"{optimal_threshold - original_threshold:+,.2f}"
            )
        
        with col3:
            improvement = 0
            if results['original_performance'] is not None:
                original_metric = results['original_performance'][results['target_metric']]
                optimal_metric = results['optimal_performance'][results['target_metric']]
                improvement = ((optimal_metric - original_metric) / original_metric) * 100
            
            st.metric(
                f"{results['target_metric'].replace('_', ' ').title()} Improvement",
                f"{improvement:+.1f}%",
                delta=f"{improvement:+.1f}%"
            )
        
        # Performance comparison table
        st.subheader("Performance Comparison")
        
        comparison_data = []
        
        if results['original_performance'] is not None:
            comparison_data.append({
                'Configuration': 'Original',
                'Threshold': original_threshold,
                'Precision': results['original_performance']['precision'],
                'Recall': results['original_performance']['recall'],
                'F1 Score': results['original_performance']['f1_score'],
                'Accuracy': results['original_performance']['accuracy'],
                'False Positive Rate': results['original_performance']['false_positive_rate']
            })
        
        comparison_data.append({
            'Configuration': 'Optimized',
            'Threshold': optimal_threshold,
            'Precision': results['optimal_performance']['precision'],
            'Recall': results['optimal_performance']['recall'],
            'F1 Score': results['optimal_performance']['f1_score'],
            'Accuracy': results['optimal_performance']['accuracy'],
            'False Positive Rate': results['optimal_performance']['false_positive_rate']
        })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True)
        
        # Threshold sensitivity chart
        st.subheader("Threshold Sensitivity Analysis")
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Precision vs Threshold', 'Recall vs Threshold', 
                          'F1 Score vs Threshold', 'False Positive Rate vs Threshold']
        )
        
        results_df = results['all_results']
        
        fig.add_trace(
            go.Scatter(x=results_df['threshold'], y=results_df['precision'], 
                      name='Precision', line=dict(color='blue')),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=results_df['threshold'], y=results_df['recall'], 
                      name='Recall', line=dict(color='green')),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatter(x=results_df['threshold'], y=results_df['f1_score'], 
                      name='F1 Score', line=dict(color='orange')),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=results_df['threshold'], y=results_df['false_positive_rate'], 
                      name='False Positive Rate', line=dict(color='red')),
            row=2, col=2
        )
        
        # Add vertical lines for original and optimal thresholds
        for i in range(1, 3):
            for j in range(1, 3):
                fig.add_vline(x=original_threshold, line_dash="dash", 
                            line_color="gray", row=str(i), col=str(j))
                fig.add_vline(x=optimal_threshold, line_dash="solid", 
                            line_color="purple", row=str(i), col=str(j))
        
        fig.update_layout(height=600, title_text="Threshold Sensitivity Analysis")
        st.plotly_chart(fig, use_container_width=True)
        
        # Apply optimization option
        if st.button("Apply Optimal Threshold", type="primary"):
            self.rules_engine.update_rule_threshold(rule_info['rule_id'], optimal_threshold)
            st.success(f"✅ Rule threshold updated to {optimal_threshold:,.2f}")
            st.rerun()
    
    def analyze_all_rules_performance(self):
        """Analyze performance of all active rules"""
        rules_df = self.db.get_fraud_rules()
        transactions_df = self.db.get_transactions()
        
        if len(rules_df) == 0 or len(transactions_df) == 0:
            st.warning("No data available for analysis.")
            return
        
        performance_data = []
        
        for _, rule in rules_df.iterrows():
            performance = self.rules_engine.test_rule_performance(rule['rule_id'], transactions_df)
            if performance:
                performance['rule_id'] = rule['rule_id']
                performance['current_threshold'] = rule['threshold_value']
                performance_data.append(performance)
        
        if not performance_data:
            st.warning("No performance data available.")
            return
        
        performance_df = pd.DataFrame(performance_data)
        
        # Performance summary table
        st.subheader("📋 Rules Performance Summary")
        
        display_df = performance_df[[
            'rule_name', 'current_threshold', 'precision', 'recall', 
            'f1_score', 'accuracy', 'false_positive_rate'
        ]].round(3)
        
        st.dataframe(display_df, use_container_width=True)
        
        # Performance visualization
        st.subheader("📊 Performance Metrics Visualization")
        
        # Create radar chart for each rule
        metrics = ['precision', 'recall', 'f1_score', 'accuracy']
        
        fig = go.Figure()
        
        for _, rule_perf in performance_df.iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[rule_perf[metric] for metric in metrics],
                theta=metrics,
                fill='toself',
                name=rule_perf['rule_name']
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )),
            showlegend=True,
            title="Rules Performance Comparison"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # False positive rate comparison
        st.subheader("🚨 False Positive Rate Analysis")
        
        fig_fp = px.bar(
            performance_df,
            x='rule_name',
            y='false_positive_rate',
            title='False Positive Rate by Rule',
            color='false_positive_rate',
            color_continuous_scale='Reds'
        )
        
        fig_fp.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_fp, use_container_width=True)
    
    def run_sensitivity_analysis(self, rule_id):
        """Run detailed sensitivity analysis for a specific rule"""
        st.subheader("🔍 Detailed Sensitivity Analysis")
        
        # Get rule info
        rules_df = self.db.get_fraud_rules()
        rule_info = rules_df[rules_df['rule_id'] == rule_id].iloc[0]
        
        st.write(f"**Analyzing Rule:** {rule_info['rule_name']}")
        st.write(f"**Current Threshold:** {rule_info['threshold_value']}")
        
        # Run optimization for multiple metrics
        metrics = ['precision', 'recall', 'f1_score', 'accuracy']
        
        optimization_results = {}
        
        with st.spinner("Running comprehensive sensitivity analysis..."):
            for metric in metrics:
                result = self.optimize_threshold(rule_id, metric)
                if result:
                    optimization_results[metric] = result
        
        if optimization_results:
            # Create summary table
            summary_data = []
            
            for metric, result in optimization_results.items():
                summary_data.append({
                    'Target Metric': metric.replace('_', ' ').title(),
                    'Optimal Threshold': result['optimal_threshold'],
                    'Optimal Value': result['optimal_performance'][metric],
                    'Current Value': result['original_performance'][metric] if result['original_performance'] else 0,
                    'Improvement': f"{((result['optimal_performance'][metric] - (result['original_performance'][metric] if result['original_performance'] else 0)) / (result['original_performance'][metric] if result['original_performance'] else 1)) * 100:+.1f}%"
                })
            
            summary_df = pd.DataFrame(summary_data)
            st.dataframe(summary_df, use_container_width=True)
            
            # Recommendation
            st.subheader("💡 Recommendations")
            
            # Find the threshold that appears most frequently in optimal results
            thresholds = [result['optimal_threshold'] for result in optimization_results.values()]
            most_common_threshold = max(set(thresholds), key=thresholds.count)
            
            st.info(f"""
            **Recommended Action:**
            
            Based on the sensitivity analysis, consider updating the threshold to **{most_common_threshold:.2f}**.
            
            This threshold provides the best balance across multiple performance metrics.
            """)
