import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

data = pd.read_csv(r"C:\Users\ahmed\Downloads\Sale transactions.csv", encoding='ISO-8859-1')
df = pd.DataFrame(data) #Loading the dataset

#checking the first few rows of the dataset and knowing the structure of data
print(df.head())  
print(df.shape)
print(df.info())
print(df.columns)
pd.options.mode.copy_on_write = True #avoids original vs copy error in pandas


#cleaning the data and prepping it for RFM model

df['Date'] = pd.to_datetime(df['Date'], errors='coerce') #converts date to datetime
data_cleaned = df.dropna(subset=['CustomerNo']) #drop NA customernumber values
data_cleaned['CustomerNo'] = data_cleaned['CustomerNo'].astype(int)

data_cleaned.describe #statistical summary of the columns

# Calculate total spend for each transaction
data_cleaned['TotalSpend'] = data_cleaned['Price'] * data_cleaned['Quantity']

# Lambda function utility examples

#1: Count unique products per customer
unique_products_per_customer = data_cleaned.groupby('CustomerNo')['ProductNo'].nunique()

# 2: Calculate total spend per customer
total_spend_per_customer = data_cleaned.groupby('CustomerNo')['TotalSpend'].sum()

# 3: Count transactions per customer
transaction_count_per_customer = data_cleaned.groupby('CustomerNo')['TransactionNo'].nunique()


# RFM Analysis
# Define the present time for calculating recency
present_time = data_cleaned['Date'].max()

# Aggregate Recency, Frequency, and Monetary values
observed = False
rfm = data_cleaned.groupby('CustomerNo').agg({
    'Date': lambda x: (present_time - x.max()).days,    # Recency: Days since last purchase
    'TransactionNo': 'nunique',                         # Frequency: Number of transactions
    'TotalSpend': 'sum'                                 # Monetary: Total spend
}).reset_index()

# Rename columns for clarity
rfm.columns = ['CustomerNo', 'Recency', 'Frequency', 'Monetary']

# Assigning RFM quartiles
rfm['r_quartile'] = pd.qcut(rfm['Recency'], 4, labels=['1', '2', '3', '4'])
rfm['f_quartile'] = pd.cut(rfm['Frequency'], bins=4, labels=['4', '3', '2', '1'])
rfm['m_quartile'] = pd.qcut(rfm['Monetary'], 4, labels=['4', '3', '2', '1'])

#  RFM Score
rfm['RFM_Score'] = rfm['r_quartile'].astype(str) + rfm['f_quartile'].astype(str) + rfm['m_quartile'].astype(str)

# Segment customers into value groups
rfm['RFM_Score'] = rfm['RFM_Score'].astype(int)
segment_labels = ['High-Value', 'Mid-Value', 'Low-Value']
rfm['Value_Segment'] = pd.qcut(rfm['RFM_Score'], q=3, labels=segment_labels)


# Visualizations
# Value Segment Distribution
plt.figure(figsize=(10, 6))
ax = rfm['Value_Segment'].value_counts().sort_values().plot(kind='bar', color=sns.color_palette("pastel"))
ax.set_title('Value Segment Distribution', fontsize=16)
ax.set_xlabel('Value Segment', fontsize=14)
ax.set_ylabel('Count', fontsize=14)
ax.grid(axis='y', linestyle='--', alpha=0.7)
for p in ax.patches:
    ax.annotate(f'{int(p.get_height())}', (p.get_x() + p.get_width() / 2., p.get_height()), 
                ha='center', va='bottom', fontsize=12)
plt.show()

# Average RFM Scores by Segment
segment_scores = rfm.groupby('Value_Segment')[['Recency', 'Frequency', 'Monetary']].mean().reset_index()

# Bar chart for average RFM scores
fig = go.Figure()
fig.add_trace(go.Bar(x=segment_scores['Value_Segment'], y=segment_scores['Recency'], name='Recency Score',
                     marker_color='rgb(158,202,225)'))
fig.add_trace(go.Bar(x=segment_scores['Value_Segment'], y=segment_scores['Frequency'], name='Frequency Score',
                     marker_color='rgb(94,158,217)'))
fig.add_trace(go.Bar(x=segment_scores['Value_Segment'], y=segment_scores['Monetary'], name='Monetary Score',
                     marker_color='rgb(32,102,148)'))
fig.update_layout(title='Average RFM Scores by Value Segment', xaxis_title='Value Segment',
                  yaxis_title='Average Score', barmode='group')
fig.show()


# Top 10 Customers with Highest Monetary Value
top_customers = rfm.nlargest(10, 'Monetary')[['CustomerNo', 'Monetary']]
top_customers













    





