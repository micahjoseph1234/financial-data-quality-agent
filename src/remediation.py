
from pathlib import Path
import json


class RemediationAdvisorAgent:

    def __init__(self, output_directory):
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

    def recommend_action(self, issue):

        issue_name = issue["issue"]

        recommendations = {

            "Missing customer IDs": {
                "action": "Investigate the original customer source and retrieve missing IDs.",
                "reason": "Customer IDs are essential for identifying customers.",
                "approval_required": True
            },

            "Duplicate customer IDs": {
                "action": "Identify duplicate customer records and verify the correct master record.",
                "reason": "Duplicate customer identifiers can cause incorrect customer mapping.",
                "approval_required": True
            },

            "Invalid customer references": {
                "action": "Verify invalid customer references against the customer master system.",
                "reason": "Accounts must reference valid customer records.",
                "approval_required": True
            },

            "Invalid account references": {
                "action": "Verify the account reference against the account master dataset.",
                "reason": "Transactions must belong to valid accounts.",
                "approval_required": True
            },

            "Missing transaction amounts": {
                "action": "Retrieve the original transaction amount from the source system.",
                "reason": "Missing financial amounts can affect reconciliation and reporting.",
                "approval_required": True
            },

            "Negative transaction amounts": {
                "action": "Verify whether the negative amount represents a valid reversal or an incorrect entry.",
                "reason": "Negative values may be legitimate financial reversals or data errors.",
                "approval_required": True
            },

            "Duplicate transaction IDs": {
                "action": "Compare duplicate transactions with the source system and identify the valid record.",
                "reason": "Duplicate transaction IDs can lead to double counting.",
                "approval_required": True
            },

            "Invalid transaction dates": {
                "action": "Verify the original transaction date and correct the invalid date.",
                "reason": "Invalid dates can affect financial reporting and time-based analysis.",
                "approval_required": True
            }
        }

        recommendation = recommendations.get(
            issue_name,
            {
                "action": "Investigate the issue manually.",
                "reason": "No predefined remediation rule exists.",
                "approval_required": True
            }
        )

        return {
            "dataset": issue["dataset"],
            "issue": issue_name,
            "affected_records": issue["count"],
            "severity": issue["severity"],
            "recommended_action": recommendation["action"],
            "reason": recommendation["reason"],
            "approval_required": recommendation["approval_required"],
            "status": "PENDING_APPROVAL"
        }

    def generate_recommendations(self, issues):

        recommendations = []

        for issue in issues:
            recommendation = self.recommend_action(issue)
            recommendations.append(recommendation)

        output_file = self.output_directory / "remediation_queue.json"

        with open(output_file, "w") as file:
            json.dump(recommendations, file, indent=4)

        return recommendations


if __name__ == "__main__":

    # Temporary sample findings for standalone testing
    sample_issues = [
        {
            "dataset": "transactions",
            "issue": "Missing transaction amounts",
            "count": 100,
            "severity": "HIGH"
        },
        {
            "dataset": "transactions",
            "issue": "Negative transaction amounts",
            "count": 100,
            "severity": "HIGH"
        }
    ]

    output_directory = Path(__file__).resolve().parent.parent / "outputs"

    advisor = RemediationAdvisorAgent(output_directory)

    results = advisor.generate_recommendations(sample_issues)

    print("\nREMEDIATION RECOMMENDATIONS")

    for result in results:
        print("\nIssue:", result["issue"])
        print("Recommended action:", result["recommended_action"])
        print("Reason:", result["reason"])
        print("Status:", result["status"])
