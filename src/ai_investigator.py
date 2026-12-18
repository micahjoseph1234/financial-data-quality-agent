
import json
import pandas as pd
from pathlib import Path

from langchain_ollama import ChatOllama
from langchain.tools import tool
from langchain.agents import create_agent

from evidence_validator import EvidenceValidator


PROJECT_DIRECTORY = Path(__file__).resolve().parent.parent
DATA_DIRECTORY = PROJECT_DIRECTORY / "data"
OUTPUT_DIRECTORY = PROJECT_DIRECTORY / "outputs"

tool_evidence = {}


# Initialize LLM
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# Convert Pandas records into JSON-safe values
def make_json_safe(records):

    safe_records = []

    for record in records:

        safe_record = {}

        for key, value in record.items():

            if pd.isna(value):
                safe_record[key] = None
            elif hasattr(value, "item"):
                safe_record[key] = value.item()
            else:
                safe_record[key] = value

        safe_records.append(safe_record)

    return safe_records


# TOOL 1: Missing amounts
@tool
def check_missing_amounts() -> str:
    """Find missing transaction amounts and return total count and sample records."""

    df = pd.read_csv(DATA_DIRECTORY / "transactions.csv")

    missing = df[df["amount"].isnull()]

    result = {
        "total_count": int(len(missing)),
        "sample_records": make_json_safe(
            missing[
                ["transaction_id", "account_id", "amount"]
            ].head(10).to_dict(orient="records")
        )
    }

    tool_evidence["missing_amounts"] = result

    return json.dumps(result, allow_nan=False)


# TOOL 2: Negative amounts
@tool
def check_negative_transactions() -> str:
    """Find negative transaction amounts and return total count and sample records."""

    df = pd.read_csv(DATA_DIRECTORY / "transactions.csv")

    negative = df[df["amount"] < 0]

    result = {
        "total_count": int(len(negative)),
        "sample_records": make_json_safe(
            negative[
                ["transaction_id", "account_id", "amount"]
            ].head(10).to_dict(orient="records")
        )
    }

    tool_evidence["negative_transactions"] = result

    return json.dumps(result, allow_nan=False)


# TOOL 3: Duplicate transaction IDs
@tool
def check_duplicate_transactions() -> str:
    """Find duplicate transaction IDs and return total count and sample records."""

    df = pd.read_csv(DATA_DIRECTORY / "transactions.csv")

    duplicates = df[
        df["transaction_id"].duplicated(keep=False)
    ]

    result = {
        "total_count": int(
            df["transaction_id"].duplicated().sum()
        ),
        "sample_records": make_json_safe(
            duplicates[
                ["transaction_id", "account_id", "amount"]
            ].head(10).to_dict(orient="records")
        )
    }

    tool_evidence["duplicate_transactions"] = result

    return json.dumps(result, allow_nan=False)


# Register tools
tools = [
    check_missing_amounts,
    check_negative_transactions,
    check_duplicate_transactions
]


# Create AI agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are a Banking Data Quality Investigation Agent.

    Your responsibilities:

    1. Understand the investigation request.
    2. Select appropriate Python tools.
    3. Explain the findings returned by the tools.
    4. Never invent transaction IDs or financial amounts.
    5. Never modify financial records.
    6. Distinguish total counts from sample records.
    7. Recommend human review for potential corrections.

    IMPORTANT:
    The final numerical report is generated separately by Python.
    Do not guess or estimate counts.
    """
)


if __name__ == "__main__":

    print("\nBANKING AI INVESTIGATION AGENT")

    user_query = input("\nWhat should I investigate? ")

    tool_evidence.clear()

    # Run agent
    response = agent.invoke({
        "messages": [
            {"role": "user", "content": user_query}
        ]
    })

    print("\nAI ANALYSIS:\n")
    print(response["messages"][-1].content)

    # Validate evidence
    validator = EvidenceValidator(DATA_DIRECTORY)

    validation_results = {}

    if "negative_transactions" in tool_evidence:

        validation_results["negative_transactions"] = (
            validator.validate_negative_transactions(
                tool_evidence["negative_transactions"]["sample_records"]
            )
        )

    if "missing_amounts" in tool_evidence:

        validation_results["missing_amounts"] = (
            validator.validate_missing_amounts(
                tool_evidence["missing_amounts"]["sample_records"]
            )
        )

    # Generate deterministic report using Python
    final_report = {
        "investigation_request": user_query,
        "findings": {}
    }

    for issue, evidence in tool_evidence.items():

        final_report["findings"][issue] = {
            "total_affected_records": evidence["total_count"],
            "sample_records": evidence["sample_records"],
            "verified_records": validation_results.get(
                issue, {}
            ).get("verified_count", 0),
            "invalid_records": validation_results.get(
                issue, {}
            ).get("invalid_count", 0)
        }

    # Display authoritative counts
    print("\n======================================")
    print("      VERIFIED INVESTIGATION REPORT")
    print("======================================")

    for issue, result in final_report["findings"].items():

        print(f"\nIssue: {issue}")
        print("Total affected records:", result["total_affected_records"])
        print("Sample records:", len(result["sample_records"]))
        print("Verified records:", result["verified_records"])
        print("Invalid records:", result["invalid_records"])

    # Save final report
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIRECTORY / "verified_ai_investigation.json"

    with open(output_file, "w") as file:
        json.dump(final_report, file, indent=4, allow_nan=False)

    print("\nFinal report saved:", output_file)
