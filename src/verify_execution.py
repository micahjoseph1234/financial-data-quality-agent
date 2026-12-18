
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

original = pd.read_csv(
    PROJECT_DIR / "data" / "transactions.csv"
)

corrected = pd.read_csv(
    PROJECT_DIR / "outputs" / "transactions_corrected.csv"
)

reference = pd.read_csv(
    PROJECT_DIR / "data" / "trusted_transaction_reference.csv"
)

print("ORIGINAL MISSING AMOUNTS:", original["amount"].isna().sum())

print("CORRECTED MISSING AMOUNTS:", corrected["amount"].isna().sum())

print("ORIGINAL ROW COUNT:", len(original))

print("CORRECTED ROW COUNT:", len(corrected))

# Verify all previously missing amounts against trusted source
original_missing = original[original["amount"].isna()]

verification = original_missing[
    ["transaction_id"]
].merge(
    corrected[["transaction_id", "amount"]],
    on="transaction_id",
    how="left"
).merge(
    reference[["transaction_id", "amount"]].rename(
        columns={"amount": "trusted_amount"}
    ),
    on="transaction_id",
    how="left"
)

verification["verified"] = (
    verification["amount"] == verification["trusted_amount"]
)

print("\nVERIFIED CORRECTIONS:", verification["verified"].sum())

print("FAILED VERIFICATIONS:", (~verification["verified"]).sum())
