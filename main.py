import pandas as pd
import matplotlib.pyplot as plt
file_path = "data/online+retail/Online Retail.xlsx"

df = pd.read_excel(file_path)

# Check missing values
# print("Missing values per column:")
# print(df.isnull().sum())
#
# # First 5 records
# print("FIRST 5 ROWS")
# print(df.head())
#
# # Dataset dimensions
# print("\nDATASET SHAPE")
# print(df.shape)
#
# print("Duplicate rows:", df.duplicated().sum())
#
# # Column names
# print("\nCOLUMN NAMES")
# print(df.columns)
#
# # Data types and missing values
# print("\nDATA INFORMATION")
# df.info()
#
# # Statistical summary
# print("\nSTATISTICAL SUMMARY")
# print(df.describe())
#
# print(df.dtypes)
#
# print("Negative quantities:", (df["Quantity"] < 0).sum())
#
# print("Zero or negative prices:", (df["UnitPrice"] <= 0).sum())

# Create a copy of the original dataset
df_clean = df.copy()

# Remove duplicate records
# df_clean = df_clean.drop_duplicates()
#
# print("Original dataset:", df.shape)
# print("After removing duplicates:", df_clean.shape)
# print("Duplicates remaining:", df_clean.duplicated().sum())
#
# # Identify cancellation transactions
# cancellations = df_clean[
#     df_clean["InvoiceNo"].astype(str).str.startswith("C")
# ]
#
# print("Cancellation transactions:", cancellations.shape)
#
# print(cancellations.head())
#
# print("Negative quantity records:")
# print(df_clean[df_clean["Quantity"] < 0].head())
#
# print("Cancellation invoices:")
# print(cancellations.head())


# Separate cancellation records
cancellations = df_clean[
    df_clean["InvoiceNo"].astype(str).str.startswith("C")
]
#
# # Keep regular sales transactions
sales = df_clean[
    ~df_clean["InvoiceNo"].astype(str).str.startswith("C")
]

print("Sales records:", sales.shape)
print("Cancellation records:", cancellations.shape)

print("Negative quantities in sales:", (sales["Quantity"] < 0).sum())

print(sales.isnull().sum())

# Keep only positive sales quantities
# sales = sales[sales["Quantity"] > 0]
#
# # Keep only positive unit prices
# sales = sales[sales["UnitPrice"] > 0]
#
# # Remove rows with missing product descriptions
# sales = sales.dropna(subset=["Description"])
#
# print("Cleaned sales dataset:", sales.shape)
#
# print("\nRemaining missing values:")
# print(sales.isnull().sum())
#
# print("\nInvalid quantities:", (sales["Quantity"] <= 0).sum())
# print("Invalid prices:", (sales["UnitPrice"] <= 0).sum())


# Create a Revenue column
sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]
#
print(sales.head())
print("Total Revenue:", sales["Revenue"].sum())

print("\nRevenue Statistics:")
print(sales["Revenue"].describe())
# # Extract date features
sales["Year"] = sales["InvoiceDate"].dt.year
sales["Month"] = sales["InvoiceDate"].dt.month
sales["Day"] = sales["InvoiceDate"].dt.day
sales["Hour"] = sales["InvoiceDate"].dt.hour
#
# print(sales[["InvoiceDate", "Year", "Month", "Day", "Hour"]].head())

# Recreate sales dataset from deduplicated data
# sales = df_clean[
#     ~df_clean["InvoiceNo"].astype(str).str.startswith("C")
# ].copy()

# Remove invalid quantities and prices
# sales = sales[
#     (sales["Quantity"] > 0) &
#     (sales["UnitPrice"] > 0)
# ].copy()
#
# # Remove missing product descriptions
sales = sales.dropna(subset=["Description"]).copy()

# Calculate Revenue
sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]

# Verify
print("Cleaned dataset shape:", sales.shape)
print("Negative quantities:", (sales["Quantity"] < 0).sum())
print("Negative revenue:", (sales["Revenue"] < 0).sum())
print("Total Revenue:", sales["Revenue"].sum())
print(sales["Revenue"].describe())

# Group revenue by month
monthly_revenue = sales.groupby(
    ["Year", "Month"]
)["Revenue"].sum().reset_index()

print(monthly_revenue)

best_month = monthly_revenue.loc[
    monthly_revenue["Revenue"].idxmax()
]

print("Best performing month:")
print(best_month)

sales = df_clean[
    (~df_clean["InvoiceNo"].astype(str).str.startswith("C")) &
    (df_clean["Quantity"] > 0) &
    (df_clean["UnitPrice"] > 0)
].copy()

sales = sales.dropna(subset=["Description"]).copy()

sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]

sales["Year"] = sales["InvoiceDate"].dt.year
sales["Month"] = sales["InvoiceDate"].dt.month

print("Rows:", sales.shape[0])
print("Negative quantity:", (sales["Quantity"] < 0).sum())
print("Negative revenue:", (sales["Revenue"] < 0).sum())

#visualization

import matplotlib.pyplot as plt

monthly_revenue = sales.groupby(
    ["Year", "Month"]
)["Revenue"].sum().reset_index()

monthly_revenue["Month_Label"] = (
    monthly_revenue["Year"].astype(str) + "-" +
    monthly_revenue["Month"].astype(str).str.zfill(2)
)

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_revenue["Month_Label"],
    monthly_revenue["Revenue"],
    marker="o"
)

plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()
plt.show()


# TOP 10 PRODUCTS BY REVENUE

product_revenue = sales.groupby(
    "Description"
)["Revenue"].sum().reset_index()

product_revenue = product_revenue.sort_values(
    "Revenue", ascending=False
)

top_10_products = product_revenue.head(10)

print("\nTop 10 Products by Revenue:")
print(top_10_products)

# TOP 10 PRODUCTS VISUALIZATION

plt.figure(figsize=(12, 7))

plt.barh(
    top_10_products["Description"],
    top_10_products["Revenue"]
)

plt.title("Top 10 Products by Revenue")
plt.xlabel("Total Revenue")
plt.ylabel("Product")

plt.gca().invert_yaxis()

plt.tight_layout()
plt.show()

# COUNTRY-WISE REVENUE ANALYSIS

country_revenue = sales.groupby(
    "Country"
)["Revenue"].sum().reset_index()

country_revenue = country_revenue.sort_values(
    "Revenue", ascending=False
)

top_10_countries = country_revenue.head(10)

print("\nTop 10 Countries by Revenue:")
print(top_10_countries)

# COUNTRY-WISE REVENUE CHART

plt.figure(figsize=(12, 7))

plt.barh(
    top_10_countries["Country"],
    top_10_countries["Revenue"]
)

plt.title("Top 10 Countries by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Country")

plt.gca().invert_yaxis()

plt.tight_layout()
plt.show()

# CUSTOMER REVENUE ANALYSIS

customer_sales = sales.dropna(
    subset=["CustomerID"]
).copy()

customer_revenue = customer_sales.groupby(
    "CustomerID"
)["Revenue"].sum().reset_index()

customer_revenue = customer_revenue.sort_values(
    "Revenue", ascending=False
)

top_10_customers = customer_revenue.head(10)

print("\nTop 10 Customers by Revenue:")
print(top_10_customers)

plt.figure(figsize=(12, 7))

plt.barh(
    top_10_customers["CustomerID"].astype(str),
    top_10_customers["Revenue"]
)

plt.title("Top 10 Customers by Revenue")
plt.xlabel("Revenue")
plt.ylabel("Customer ID")

plt.gca().invert_yaxis()

plt.tight_layout()
plt.show()

# # CUSTOMER PURCHASING BEHAVIOR
#
customer_metrics = customer_sales.groupby(
    "CustomerID"
).agg(
    TotalOrders=("InvoiceNo", "nunique"),
    TotalRevenue=("Revenue", "sum"),
    TotalQuantity=("Quantity", "sum")
).reset_index()

customer_metrics["AverageOrderValue"] = (
    customer_metrics["TotalRevenue"] /
    customer_metrics["TotalOrders"]
)

# print("\nCustomer Metrics:")
# print(customer_metrics.head())
#
# print("\nTop Customers by Order Count:")
# print(
#     customer_metrics.sort_values(
#         "TotalOrders", ascending=False
#     ).head(10)
# )
#
# print("\nTop Customers by Average Order Value:")
# print(
#     customer_metrics.sort_values(
#         "AverageOrderValue", ascending=False
#     ).head(10)
# )
#
# import matplotlib.pyplot as plt
#
# # TOP 10 CUSTOMERS BY NUMBER OF ORDERS
#
# top_orders = customer_metrics.sort_values(
#     "TotalOrders", ascending=False
# ).head(10)
#
# plt.figure(figsize=(10, 6))
#
# plt.bar(
#     top_orders["CustomerID"].astype(str),
#     top_orders["TotalOrders"]
# )
#
# plt.title("Top 10 Customers by Number of Orders")
# plt.xlabel("Customer ID")
# plt.ylabel("Number of Orders")
# plt.xticks(rotation=45)
#
# plt.tight_layout()
# plt.show()


# TOP 10 CUSTOMERS BY NUMBER OF ORDERS

import matplotlib.pyplot as plt

top_orders = customer_metrics.sort_values(
    "TotalOrders", ascending=False
).head(10)

plt.figure(figsize=(10, 6))

plt.bar(
    top_orders["CustomerID"].astype(str),
    top_orders["TotalOrders"]
)

plt.title("Top 10 Customers by Number of Orders")
plt.xlabel("Customer ID")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()


# TOP 10 CUSTOMERS BY TOTAL REVENUE

top_revenue_customers = customer_metrics.sort_values(
    "TotalRevenue", ascending=False
).head(10)

plt.figure(figsize=(10, 6))

plt.bar(
    top_revenue_customers["CustomerID"].astype(str),
    top_revenue_customers["TotalRevenue"]
)

plt.title("Top 10 Customers by Total Revenue")
plt.xlabel("Customer ID")
plt.ylabel("Total Revenue")

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# REVENUE DISTRIBUTION ANALYSIS

print("\nRevenue Distribution Statistics:")

print(sales["Revenue"].describe())

print("\nMedian Revenue:")
print(sales["Revenue"].median())

print("\nSkewness:")
print(sales["Revenue"].skew())

# REVENUE DISTRIBUTION HISTOGRAM

plt.figure(figsize=(10, 6))

plt.hist(
    sales["Revenue"],
    bins=50,
    edgecolor="black"
)

plt.title("Distribution of Transaction Revenue")
plt.xlabel("Revenue")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()

# FOCUSED REVENUE DISTRIBUTION

plt.figure(figsize=(10, 6))

plt.hist(
    sales["Revenue"],
    bins=50,
    range=(0, 200),
    edgecolor="black"
)

plt.title("Revenue Distribution (0 to 200)")
plt.xlabel("Transaction Revenue")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()

# HOURLY SALES ANALYSIS
print(sales.columns.tolist())
# EXTRACT HOUR FROM INVOICE DATE

sales["Hour"] = sales["InvoiceDate"].dt.hour
hourly_sales = sales.groupby("Hour").agg(
    TotalRevenue=("Revenue", "sum"),
    TotalOrders=("InvoiceNo", "nunique")
).reset_index()

print("\nHourly Sales:")
print(hourly_sales)

print("\nTop 5 Hours by Revenue:")
print(
    hourly_sales.sort_values(
        "TotalRevenue", ascending=False
    ).head(5)
)
# HOURLY REVENUE CHART

plt.figure(figsize=(10, 6))

plt.plot(
    hourly_sales["Hour"],
    hourly_sales["TotalRevenue"],
    marker="o"
)

plt.title("Revenue by Hour of the Day")
plt.xlabel("Hour")
plt.ylabel("Total Revenue")

plt.xticks(range(0, 24))
plt.grid(True)

plt.tight_layout()
plt.show()

# ORDER QUANTITY ANALYSIS

order_quantity = sales.groupby("InvoiceNo").agg(
    TotalQuantity=("Quantity", "sum"),
    TotalRevenue=("Revenue", "sum")
).reset_index()

print("\nOrder Quantity Statistics:")
print(order_quantity["TotalQuantity"].describe())

print("\nTop 10 Orders by Quantity:")
print(
    order_quantity.sort_values(
        "TotalQuantity", ascending=False
    ).head(10)
)