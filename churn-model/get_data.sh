#!/bin/sh
# IBM's public Telco Customer Churn sample data, 7,043 customers (from IBM's GitHub repository).
mkdir -p data
curl -L -o data/telco.csv "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
