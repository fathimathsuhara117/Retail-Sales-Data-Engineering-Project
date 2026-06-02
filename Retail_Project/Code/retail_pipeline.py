# %%
"""
Retail Sales Data Engineering Project

Author: Your Name

Workflow:
1. Data Ingestion
2. Data Quality Validation
3. Data Cleaning & Transformation
4. PII Masking
5. KPI Calculation
6. Curated Dataset Export
"""
import pandas as pd

print("Setup Successful")

# %%
import pandas as pd

file = "../Data/USECASE - Data Engineering.xlsx"

product = pd.read_excel(file, sheet_name="product_details")
retail1 = pd.read_excel(file, sheet_name="retail_data1")
retail2 = pd.read_excel(file, sheet_name="retail_data2")

print("Product rows:", len(product))
print("Retail1 rows:", len(retail1))
print("Retail2 rows:", len(retail2))

# %%
product.head()

# %%
retail1.head()

# %%
print(retail1.columns)

# %%
print(product.columns)

# %%
retail1.info()


# %%
retail1.isnull().sum()


# %%
retail2.isnull().sum()

# %%
print("Retail1 duplicates:", retail1.duplicated().sum())
print("Retail2 duplicates:", retail2.duplicated().sum())


# %%
print(sorted(retail1["product_name"].unique()))

# %%
print(sorted(retail1["category"].unique()))

# %%
retail1["payment_method"].unique()

# %%
retail1["payment_status"].unique()


# %%
retail1["city"].unique()

# %%
retail1["purchase_location"].unique()

# %% [markdown]
# # Retail Data Engineering Project
# 
# ## Data Exploration Findings
# 
# ### Datasets
# - product_details: 10 records
# - retail_data1: 4243 records
# - retail_data2: 4251 records
# 
# ### Issues Identified
# - Missing prices
# - Product naming inconsistencies
# - Category naming inconsistencies
# - Date format inconsistencies
# - PII fields requiring masking

# %%
# Combine both retail datasets

retail = pd.concat([retail1, retail2], ignore_index=True)

print("Total Records:", retail.shape[0])
print("Total Columns:", retail.shape[1])

# %%
retail.isnull().sum()

# %%
print("Duplicate Rows:", retail.duplicated().sum())

# %%
print(
    "Duplicate Transaction IDs:",
    retail["transaction_id"].duplicated().sum()
)

# %%
sorted(retail["product_name"].unique())

# %%
retail["product_name"] = retail["product_name"].str.title()

# %%
sorted(retail["product_name"].unique())

# %%
retail["category"] = retail["category"].replace({
    "ELEC": "Electronics",
    "electronics": "Electronics",

    "FURN": "Furniture",
    "furniture": "Furniture",

    "HOME": "Home Appliances",
    "home appliances": "Home Appliances",

    "CLOTH": "Clothing",
    "clothing": "Clothing"
})

# %%
sorted(retail["category"].unique())

# %%
product.head()

# %%
# Merge product prices into retail data

retail = retail.merge(
    product[['product_id', 'price']],
    on='product_id',
    how='left',
    suffixes=('', '_master')
)

# Fill missing prices from product table
retail['price'] = retail['price'].fillna(retail['price_master'])

# Remove helper column
retail.drop(columns=['price_master'], inplace=True)

# Check remaining missing prices
print(retail['price'].isnull().sum())

# %%
retail['transaction_date'] = pd.to_datetime(
    retail['transaction_date'],
    errors='coerce'
)

retail['transaction_date'].head()

# %%
print(retail['price'].isnull().sum())
print(retail['transaction_date'].dtype)

# %%
# Mask Email

def mask_email(email):
    username, domain = email.split('@')
    return username[:2] + '****@' + domain

retail['email_masked'] = retail['email'].apply(mask_email)

retail[['email', 'email_masked']].head()

# %%
# Mask Phone Number

def mask_phone(phone):
    phone = str(phone)
    return 'XXXXX' + phone[-5:]

retail['phone_masked'] = retail['phone'].apply(mask_phone)

retail[['phone', 'phone_masked']].head()

# %%
retail['Revenue'] = (
    retail['quantity']
    * retail['price']
    * (1 - retail['discount']/100)
)

retail[['quantity', 'price', 'discount', 'Revenue']].head()

# %%
print("Total Revenue:", retail['Revenue'].sum())

# %%
revenue_by_category = retail.groupby(
    'category'
)['Revenue'].sum()

print(revenue_by_category)

# %%
revenue_by_city = retail.groupby(
    'city'
)['Revenue'].sum()

print(revenue_by_city)

# %%
top_products = retail.groupby(
    'product_name'
)['Revenue'].sum().sort_values(
    ascending=False
)

print(top_products.head())

# %%
retail.to_csv(
    "../Output/cleaned_retail_dataset.csv",
    index=False
)

print("Dataset Exported Successfully")

# %%
retail.shape


