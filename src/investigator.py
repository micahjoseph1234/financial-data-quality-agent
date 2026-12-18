
import pandas as pd
from pathlib import Path


class QualityInvestigatorAgent:

    def __init__(self, data_directory):
        self.data_directory = Path(data_directory)

    def investigate(self):

        # Load datasets
        customers = pd.read_csv(self.data_directory / "customers.csv")
        accounts = pd.read_csv(self.data_directory / "accounts.csv")
        transactions = pd.read_csv(self.data_directory / "transactions.csv")

        issues = []

        # 1. Missing customer IDs
        missing_customers = customers["customer_id"].isnull().sum()

        if missing_customers > 0:
            issues.append({
                "dataset": "customers",
                "issue": "Missing customer IDs",
                "count": int(missing_customers),
                "severity": "HIGH"
            })

        # 2. Duplicate customer IDs
        duplicate_customers = customers["customer_id"].duplicated().sum()

        if duplicate_customers > 0:
            issues.append({
                "dataset": "customers",
                "issue": "Duplicate customer IDs",
                "count": int(duplicate_customers),
                "severity": "HIGH"
            })

        # 3. Invalid customer references in accounts
        customer_ids = set(customers["customer_id"].dropna())
        account_customer_ids = set(accounts["customer_id"].dropna())

        invalid_customer_ids = account_customer_ids - customer_ids

        if invalid_customer_ids:
            issues.append({
                "dataset": "accounts",
                "issue": "Invalid customer references",
                "count": len(invalid_customer_ids),
                "severity": "HIGH",
                "invalid_ids": list(invalid_customer_ids)
            })

        # 4. Invalid account references in transactions
        account_ids = set(accounts["account_id"].dropna())
        transaction_account_ids = set(transactions["account_id"].dropna())

        invalid_account_ids = transaction_account_ids - account_ids

        if invalid_account_ids:
            issues.append({
                "dataset": "transactions",
                "issue": "Invalid account references",
                "count": len(invalid_account_ids),
                "severity": "HIGH",
                "invalid_ids": list(invalid_account_ids)
            })

        # 5. Missing transaction amounts
        missing_amounts = transactions["amount"].isnull().sum()

        if missing_amounts > 0:
            issues.append({
                "dataset": "transactions",
                "issue": "Missing transaction amounts",
                "count": int(missing_amounts),
                "severity": "HIGH"
            })

        # 6. Negative transaction amounts
        negative_amounts = (transactions["amount"] < 0).sum()

        if negative_amounts > 0:
            issues.append({
                "dataset": "transactions",
                "issue": "Negative transaction amounts",
                "count": int(negative_amounts),
                "severity": "HIGH"
            })

        # 7. Duplicate transaction IDs
        duplicate_transactions = transactions["transaction_id"].duplicated().sum()

        if duplicate_transactions > 0:
            issues.append({
                "dataset": "transactions",
                "issue": "Duplicate transaction IDs",
                "count": int(duplicate_transactions),
                "severity": "HIGH"
            })

        # 8. Invalid transaction dates
        parsed_dates = pd.to_datetime(
            transactions["transaction_date"],
            errors="coerce"
        )

        invalid_dates = parsed_dates.isnull().sum()

        if invalid_dates > 0:
            issues.append({
                "dataset": "transactions",
                "issue": "Invalid transaction dates",
                "count": int(invalid_dates),
                "severity": "MEDIUM"
            })

        return issues


if __name__ == "__main__":

    data_directory = Path(__file__).resolve().parent.parent / "data"

    investigator = QualityInvestigatorAgent(data_directory)

    results = investigator.investigate()

    print("\nQUALITY INVESTIGATION REPORT")

    for issue in results:
        print("\nDataset:", issue["dataset"])
        print("Issue:", issue["issue"])
        print("Count:", issue["count"])
        print("Severity:", issue["severity"])

        if "invalid_ids" in issue:
            print("Invalid IDs:", issue["invalid_ids"])
