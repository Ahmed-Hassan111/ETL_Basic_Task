import pandas as pd
from sqlalchemy import create_engine

# 1.Configuration
server_name = 'AHMEDH'
source_db = 'Sales_OLTP'
dest_db = 'Sales_DWH'

# Create connection engines
source_engine = create_engine(f'mssql+pyodbc://{server_name}/{source_db}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes')
dest_engine = create_engine(f'mssql+pyodbc://{server_name}/{dest_db}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes')

print("--- Start ETL Process ---")

# =============================================
# Stage One: Extract (Extract raw data)
# =============================================
df_customer = pd.read_sql("SELECT * FROM Customer", source_engine)
df_gender = pd.read_sql("SELECT * FROM Gender", source_engine)
df_product = pd.read_sql("SELECT * FROM Product", source_engine)
df_subcat = pd.read_sql("SELECT * FROM SubCategory", source_engine)
df_cat = pd.read_sql("SELECT * FROM Category", source_engine)
df_salesman = pd.read_sql("SELECT * FROM Salesman", source_engine)
df_address = pd.read_sql("SELECT * FROM Address", source_engine)
df_order = pd.read_sql("SELECT * FROM [Order]", source_engine)
df_order_details = pd.read_sql("SELECT * FROM OrderDetails", source_engine)

# =============================================
# Stage Two: Transform (Apply Star Schema)
# =============================================

# 1. Build Dim_Customer table
dim_customer = pd.merge(df_customer, df_gender, on='GenderID', how='left')
dim_customer = dim_customer[['CustomerID', 'FirstName', 'LastName', 'Email', 'GenderName']]

# 2. Build Dim_Product table (merge 3 tables)
dim_product = pd.merge(df_product, df_subcat, on='SubCategoryID', how='left')
dim_product = pd.merge(dim_product, df_cat, on='CategoryID', how='left')
dim_product = dim_product[['ProductID', 'ProductName', 'SubCategoryName', 'CategoryName', 'Price']]

# 3. Build Dim_Salesman table
dim_salesman = pd.merge(df_salesman, df_address, on='AddressID', how='left')
dim_salesman['FullName'] = dim_salesman['FirstName'] + ' ' + dim_salesman['LastName']
dim_salesman = dim_salesman[['SalesmanID', 'FullName', 'Email', 'City', 'State']]

# 4. Build Dim_Date table (convert order date to time dimensions)
df_order['OrderDate'] = pd.to_datetime(df_order['OrderDate'])
dim_date = pd.DataFrame({'OrderDate': df_order['OrderDate'].unique()})
dim_date['Year'] = dim_date['OrderDate'].dt.year
dim_date['Month'] = dim_date['OrderDate'].dt.month
dim_date['Day'] = dim_date['OrderDate'].dt.day
dim_date['Quarter'] = dim_date['OrderDate'].dt.quarter

# 5. Build Fact table (Fact_Sales)
# Merge order details with order header to get Keys and prices
fact_sales = pd.merge(df_order_details, df_order, on='OrderID', how='inner')
fact_sales = fact_sales[['OrderID', 'CustomerID', 'ProductID', 'SalesmanID', 'OrderDate', 'Quantity', 'TotalPrice']]

# =============================================
# Stage Three: Load (Load data to Warehouse)
# =============================================
dim_customer.to_sql('Dim_Customer', dest_engine, if_exists='replace', index=False)
dim_product.to_sql('Dim_Product', dest_engine, if_exists='replace', index=False)
dim_salesman.to_sql('Dim_Salesman', dest_engine, if_exists='replace', index=False)
dim_date.to_sql('Dim_Date', dest_engine, if_exists='replace', index=False)
fact_sales.to_sql('Fact_Sales', dest_engine, if_exists='replace', index=False)

print("--- ETL Process Completed Successfully! ---")