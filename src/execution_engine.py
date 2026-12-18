
import json
import pandas as pd
from pathlib import Path
from datetime import datetime


class DataExecutionEngine:

    def __init__(self, data_directory, output_directory):

        self.data_directory = Path(data_directory)
        self.output_directory = Path(output_directory)

        self.output_directory.mkdir(parents=True, exist_ok=True)

        self.transactions_file = self.data_directory / "transactions.csv"
        self.reference_file = self.data_directory / "trusted_transaction_reference.csv"
        self.approval_file = self.output_directory / "approval_decisions.json"

        self.corrected_file = self.output_directory / "transactions_corrected.csv"
        self.execution_log_file = self.output_directory / "execution_log.json"

    def load_data(self):

        transactions = pd.read_csv(self.transactions_file)
        reference = pd.read_csv(self.reference_file)

        with open(self.approval_file, "r") as file:
            approvals = json.load(file)

        return transactions, reference, approvals

    def execute_missing_amount_corrections(
        self, transactions, reference, approvals
    ):

        approved = any(
            item["status"] == "APPROVED"
            and item["issue"] == "Missing transaction amounts"
            for item in approvals
        )

        if not approved:
            print("Missing amount remediation is not approved.")
            return transactions, []

        execution_log = []

        # Detect duplicate IDs in both datasets
        duplicate_source_ids = set(
            transactions.loc[
                transactions["transaction_id"].duplicated(keep=False),
                "transaction_id"
            ].dropna()
        )

        duplicate_reference_ids = set(
            reference.loc[
                reference["transaction_id"].duplicated(keep=False),
                "transaction_id"
            ].dropna()
        )

        # Create a lookup only for unique reference IDs
        reference_counts = reference["transaction_id"].value_counts()
        unique_reference = reference[
            reference["transaction_id"].map(reference_counts) == 1
        ]

        reference_lookup = unique_reference.set_index(
            "transaction_id"
        )["amount"]

        missing_records = transactions[
            transactions["amount"].isna()
        ]

        for index, row in missing_records.iterrows():

            transaction_id = row["transaction_id"]

            audit_entry = {
                "transaction_id": transaction_id,
                "dataset": "transactions",
                "field": "amount",
                "old_value": None,
                "reviewer": "See approval_decisions.json",
                "timestamp": datetime.now().isoformat()
            }

            # Prevent ambiguous source transaction corrections
            if transaction_id in duplicate_source_ids:

                audit_entry.update({
                    "status": "BLOCKED",
                    "reason": "Duplicate transaction ID in source dataset"
                })

                execution_log.append(audit_entry)
                continue

            # Prevent ambiguous trusted reference lookups
            if transaction_id in duplicate_reference_ids:

                audit_entry.update({
                    "status": "BLOCKED",
                    "reason": "Duplicate transaction ID in trusted reference"
                })

                execution_log.append(audit_entry)
                continue

            if transaction_id not in reference_lookup.index:

                audit_entry.update({
                    "status": "BLOCKED",
                    "reason": "Trusted reference not found"
                })

                execution_log.append(audit_entry)
                continue

            trusted_amount = reference_lookup.loc[transaction_id]

            if pd.isna(trusted_amount):

                audit_entry.update({
                    "status": "BLOCKED",
                    "reason": "Trusted amount is missing"
                })

                execution_log.append(audit_entry)
                continue

            # Apply correction to output copy
            transactions.at[index, "amount"] = trusted_amount

            audit_entry.update({
                "new_value": float(trusted_amount),
                "source": "trusted_transaction_reference.csv",
                "status": "EXECUTED",
                "verification_status": "PENDING"
            })

            execution_log.append(audit_entry)

        return transactions, execution_log

    def verify_corrections(self, corrected, reference, execution_log):

        reference_lookup = reference.set_index(
            "transaction_id"
        )["amount"]

        for entry in execution_log:

            if entry["status"] != "EXECUTED":
                continue

            transaction_id = entry["transaction_id"]

            actual = corrected.loc[
                corrected["transaction_id"] == transaction_id,
                "amount"
            ]

            expected = reference_lookup.loc[transaction_id]

            if len(actual) == 1 and actual.iloc[0] == expected:

                entry["verification_status"] = "VERIFIED"

            else:

                entry["verification_status"] = "FAILED"

                # Do not leave a failed correction in the output
                if len(actual) == 1:
                    corrected.loc[
                        corrected["transaction_id"] == transaction_id,
                        "amount"
                    ] = None

        return corrected, execution_log

    def save_outputs(self, corrected, execution_log):

        corrected.to_csv(self.corrected_file, index=False)

        with open(self.execution_log_file, "w") as file:
            json.dump(execution_log, file, indent=4)

    def run(self):

        # Always start from the original source.
        # This makes repeated runs idempotent.
        transactions, reference, approvals = self.load_data()

        corrected, execution_log = self.execute_missing_amount_corrections(
            transactions, reference, approvals
        )

        corrected, execution_log = self.verify_corrections(
            corrected, reference, execution_log
        )

        self.save_outputs(corrected, execution_log)

        executed = sum(
            item["status"] == "EXECUTED"
            for item in execution_log
        )

        verified = sum(
            item.get("verification_status") == "VERIFIED"
            for item in execution_log
        )

        blocked = sum(
            item["status"] == "BLOCKED"
            for item in execution_log
        )

        print("\n========== EXECUTION SUMMARY ==========")
        print("Corrections executed:", executed)
        print("Corrections verified:", verified)
        print("Corrections blocked:", blocked)
        print("Corrected dataset:", self.corrected_file)
        print("Audit log:", self.execution_log_file)


if __name__ == "__main__":

    project_directory = Path(__file__).resolve().parent.parent

    engine = DataExecutionEngine(
        project_directory / "data",
        project_directory / "outputs"
    )

    engine.run()
