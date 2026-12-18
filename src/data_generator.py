
import random
import pandas as pd
from pathlib import Path

# Reproducible random data
random.seed(42)

# Project data directory
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# --------------------------------
# 1. GENERATE CUSTOMERS
# --------------------------------

customers = []

for i in range(1, 5001):
    customers.append({
        "customer_id": f"C{i:06d}",
        "customer_name": f"Customer_{i}",
        "city": random.choice(
            ["Mumbai", "Pune", "Nashik", "Delhi", "Bangalore"]
        ),
        "registration_date": f"202{random.randint(0, 6)}-01-15"
    })

customers_df = pd.DataFrame(customers)

# Introduce missing customer IDs
for index in random.sample(range(len(customers_df)), 50):
    customers_df.loc[index, "customer_id"] = None

# Introduce duplicate customer records
customers_df = pd.concat(
    [customers_df, customers_df.sample(25)],
    ignore_index=True
)

# --------------------------------
# 2. GENERATE ACCOUNTS
# --------------------------------

accounts = []

for i in range(1, 7501):
    accounts.append({
        "account_id": f"A{i:06d}",
        "customer_id": f"C{random.randint(1, 5000):06d}",
        "account_type": random.choice(
            ["Savings", "Current", "Salary"]
        ),
        "status": random.choice(["ACTIVE", "INACTIVE"])
    })

accounts_df = pd.DataFrame(accounts)

# Introduce invalid customer references
for index in random.sample(range(len(accounts_df)), 75):
    accounts_df.loc[index, "customer_id"] = "C999999"

# --------------------------------
# 3. GENERATE TRANSACTIONS
# --------------------------------

transactions = []

account_ids = accounts_df["account_id"].tolist()

for i in range(1, 50001):
    transactions.append({
        "transaction_id": f"T{i:07d}",
        "account_id": random.choice(account_ids),
        "amount": round(random.uniform(100, 100000), 2),
        "currency": random.choice(["INR", "INR", "INR", "USD"]),
        "transaction_date": (
            f"2026-{random.randint(1, 12):02d}-"
            f"{random.randint(1, 28):02d}"
        ),
        "transaction_type": random.choice(["CREDIT", "DEBIT"])
    })

transactions_df = pd.DataFrame(transactions)

# --------------------------------
# 4. SAVE TRUSTED REFERENCE DATA
# --------------------------------

# Preserve original transaction records before corruption.
# This file acts as the trusted source for our synthetic project.

transactions_df.to_csv(
    DATA_DIR / "trusted_transaction_reference.csv",
    index=False
)

# --------------------------------
# 5. INTRODUCE DATA QUALITY ISSUES
# --------------------------------

# Introduce missing amounts
for index in random.sample(range(len(transactions_df)), 100):
    transactions_df.loc[index, "amount"] = None

# Introduce negative amounts
for index in random.sample(range(len(transactions_df)), 100):
    transactions_df.loc[index, "amount"] = -500

# Introduce invalid account references
for index in random.sample(range(len(transactions_df)), 100):
    transactions_df.loc[index, "account_id"] = "A999999"

# Introduce invalid dates
for index in random.sample(range(len(transactions_df)), 50):
    transactions_df.loc[index, "transaction_date"] = "INVALID_DATE"

# Introduce duplicate transaction IDs
transactions_df = pd.concat(
    [transactions_df, transactions_df.sample(100)],
    ignore_index=True
)

# --------------------------------
# 6. SAVE FINAL DATASETS
# --------------------------------

customers_df.to_csv(DATA_DIR / "customers.csv", index=False)
accounts_df.to_csv(DATA_DIR / "accounts.csv", index=False)
transactions_df.to_csv(DATA_DIR / "transactions.csv", index=False)

print("\nFinancial datasets generated successfully!")

print("Customers:", len(customers_df))
print("Accounts:", len(accounts_df))
print("Transactions:", len(transactions_df))
print("Trusted reference transactions:", len(transactions))
print("\nTrusted reference file created successfully!")
