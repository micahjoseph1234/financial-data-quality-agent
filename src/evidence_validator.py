
import pandas as pd
from pathlib import Path


class EvidenceValidator:

    def __init__(self, data_directory):
        self.data_directory = Path(data_directory)

        self.transactions = pd.read_csv(
            self.data_directory / "transactions.csv"
        )

    def validate_negative_transactions(self, sample_records):

        verified_records = []
        invalid_records = []

        for record in sample_records:

            transaction_id = record["transaction_id"]

            actual_record = self.transactions[
                self.transactions["transaction_id"] == transaction_id
            ]

            if actual_record.empty:
                invalid_records.append(transaction_id)
                continue

            actual_amount = actual_record.iloc[0]["amount"]

            if pd.notna(actual_amount) and actual_amount < 0:
                verified_records.append({
                    "transaction_id": transaction_id,
                    "amount": float(actual_amount)
                })
            else:
                invalid_records.append(transaction_id)

        return {
            "verified_count": len(verified_records),
            "invalid_count": len(invalid_records),
            "verified_records": verified_records,
            "invalid_ids": invalid_records
        }

    def validate_missing_amounts(self, sample_records):

        verified_records = []
        invalid_records = []

        for record in sample_records:

            transaction_id = record["transaction_id"]

            actual_record = self.transactions[
                self.transactions["transaction_id"] == transaction_id
            ]

            if actual_record.empty:
                invalid_records.append(transaction_id)
                continue

            actual_amount = actual_record.iloc[0]["amount"]

            if pd.isna(actual_amount):
                verified_records.append({
                    "transaction_id": transaction_id,
                    "amount": None
                })
            else:
                invalid_records.append(transaction_id)

        return {
            "verified_count": len(verified_records),
            "invalid_count": len(invalid_records),
            "verified_records": verified_records,
            "invalid_ids": invalid_records
        }


if __name__ == "__main__":

    data_directory = Path(__file__).resolve().parent.parent / "data"

    validator = EvidenceValidator(data_directory)

    # Actual sample records returned by our AI investigation
    negative_samples = [
        {"transaction_id": "T0000253"},
        {"transaction_id": "T0000308"},
        {"transaction_id": "T0000403"}
    ]

    missing_samples = [
        {"transaction_id": "T0000075"},
        {"transaction_id": "T0000256"},
        {"transaction_id": "T0001021"}
    ]

    negative_results = validator.validate_negative_transactions(
        negative_samples
    )

    missing_results = validator.validate_missing_amounts(
        missing_samples
    )

    print("\nNEGATIVE TRANSACTION VALIDATION")
    print(negative_results)

    print("\nMISSING AMOUNT VALIDATION")
    print(missing_results)
