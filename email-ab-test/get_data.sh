#!/bin/sh
# Kevin Hillstrom's MineThatData E-Mail Analytics challenge data (2008), 64,000 customers.
mkdir -p data
curl -L -o data/hillstrom.csv "http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv"
