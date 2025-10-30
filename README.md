# Fraud Detection System

## Overview

This is a comprehensive fraud detection system built with Streamlit that provides real-time monitoring, rule testing, and executive reporting capabilities. The system uses a rule-based fraud detection engine with customizable thresholds and includes sophisticated data simulation for testing scenarios. It features multiple dashboards for different user roles, from operational teams monitoring daily transactions to executives reviewing high-level performance metrics.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Streamlit-based web application** with multi-page navigation
- **Modular dashboard design** with separate components for fraud monitoring, rule testing, threshold optimization, and executive reporting
- **Interactive visualizations** using Plotly for charts and graphs
- **Session state management** for maintaining database connections and user interactions

### Backend Architecture
- **SQLite database** for local data storage with dedicated FraudDatabase class handling all database operations
- **Rule-based fraud detection engine** with customizable SQL conditions and threshold values
- **Customer behavior simulator** for generating realistic transaction patterns and testing fraud scenarios
- **Threshold optimization system** for automatically tuning rule parameters based on performance metrics

### Data Management
- **Structured database schema** with separate tables for customers, transactions, fraud rules, and alerts
- **Faker library integration** for generating realistic test data including customer profiles and transaction patterns
- **Data generator utilities** for creating comprehensive test datasets with various risk profiles

### Fraud Detection System
- **Configurable rule engine** allowing custom SQL-based fraud rules with adjustable thresholds
- **Real-time alert generation** with severity levels and detailed transaction analysis
- **Performance tracking** with metrics like precision, recall, and F1 scores for rule effectiveness
- **Scenario testing capabilities** for validating rules against simulated fraud patterns

## External Dependencies

### Core Framework
- **Streamlit** - Web application framework for the user interface
- **Plotly** - Interactive data visualization library for charts and dashboards

### Data Processing
- **Pandas** - Data manipulation and analysis
- **NumPy** - Numerical computing for statistical calculations

### Database
- **SQLite3** - Embedded database for local data storage
- **No external database dependencies** - fully self-contained

### Data Generation
- **Faker** - Library for generating realistic fake data for testing
- **Random/datetime libraries** - Built-in Python libraries for data simulation

### Development Tools
- **Standard Python libraries** - os, sys, io, base64 for file operations and utilities
