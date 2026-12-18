
import sys
from pathlib import Path

import pandas as pd

# Allow tests to import modules from src/
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

from execution_engine import DataExecutionEngine


def create_engine(tmp_path):

    data_directory = tmp_path / "data"
    output_directory = tmp_path / "outputs"

    data_directory.mkdir()
    output_directory.mkdir()

    return DataExecutionEngine(
        data_directory,
        output_directory
    )


def test_missing_amount_is_corrected(tmp_path):

    engine = create_engine(tmp_path)

    transactions = pd.DataFrame({
        "transaction_id": ["T001", "T002"],
        "amount": [None, 500.0]
    })

    reference = pd.DataFrame({
        "transaction_id": ["T001", "T002"],
        "amount": [1000.0, 500.0]
    })

    approvals = [{
        "issue": "Missing transaction amounts",
        "status": "APPROVED"
    }]

    corrected, log = engine.execute_missing_amount_corrections(
        transactions.copy(),
        reference,
        approvals
    )

    assert corrected.loc[0, "amount"] == 1000.0
    assert len(log) == 1
    assert log[0]["status"] == "EXECUTED"


def test_unapproved_correction_is_not_executed(tmp_path):

    engine = create_engine(tmp_path)

    transactions = pd.DataFrame({
        "transaction_id": ["T001"],
        "amount": [None]
    })

    reference = pd.DataFrame({
        "transaction_id": ["T001"],
        "amount": [1000.0]
    })

    approvals = [{
        "issue": "Missing transaction amounts",
        "status": "REJECTED"
    }]

    corrected, log = engine.execute_missing_amount_corrections(
        transactions.copy(),
        reference,
        approvals
    )

    assert pd.isna(corrected.loc[0, "amount"])
    assert len(log) == 0


def test_duplicate_source_transaction_is_blocked(tmp_path):

    engine = create_engine(tmp_path)

    transactions = pd.DataFrame({
        "transaction_id": ["T001", "T001"],
        "amount": [None, 500.0]
    })

    reference = pd.DataFrame({
        "transaction_id": ["T001"],
        "amount": [1000.0]
    })

    approvals = [{
        "issue": "Missing transaction amounts",
        "status": "APPROVED"
    }]

    corrected, log = engine.execute_missing_amount_corrections(
        transactions.copy(),
        reference,
        approvals
    )

    assert pd.isna(corrected.loc[0, "amount"])
    assert log[0]["status"] == "BLOCKED"


def test_duplicate_reference_transaction_is_blocked(tmp_path):

    engine = create_engine(tmp_path)

    transactions = pd.DataFrame({
        "transaction_id": ["T001"],
        "amount": [None]
    })

    reference = pd.DataFrame({
        "transaction_id": ["T001", "T001"],
        "amount": [1000.0, 1200.0]
    })

    approvals = [{
        "issue": "Missing transaction amounts",
        "status": "APPROVED"
    }]

    corrected, log = engine.execute_missing_amount_corrections(
        transactions.copy(),
        reference,
        approvals
    )

    assert pd.isna(corrected.loc[0, "amount"])
    assert log[0]["status"] == "BLOCKED"
