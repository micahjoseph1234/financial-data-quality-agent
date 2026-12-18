
import json
from pathlib import Path
from datetime import datetime


class QualityReporterAgent:

    def __init__(self, output_directory):
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

    def generate_report(
        self,
        profiling_results,
        investigation_results,
        remediation_results
    ):

        report = {
            "report_generated_at": datetime.now().isoformat(),
            "summary": {
                "total_datasets": len(profiling_results),
                "total_issues": len(investigation_results),
                "high_severity_issues": sum(
                    1 for issue in investigation_results
                    if issue["severity"] == "HIGH"
                ),
                "medium_severity_issues": sum(
                    1 for issue in investigation_results
                    if issue["severity"] == "MEDIUM"
                ),
                "pending_approvals": sum(
                    1 for item in remediation_results
                    if item["status"] == "PENDING_APPROVAL"
                )
            },
            "profiling_results": profiling_results,
            "investigation_results": investigation_results,
            "remediation_results": remediation_results
        }

        return report

    def save_report(self, report):

        report_file = self.output_directory / "quality_report.json"

        with open(report_file, "w") as file:
            json.dump(report, file, indent=4)

        print("Quality report saved:", report_file)

    def generate_audit_trail(self, remediation_results):

        audit_entries = []

        for item in remediation_results:

            audit_entries.append({
                "timestamp": datetime.now().isoformat(),
                "dataset": item["dataset"],
                "issue": item["issue"],
                "affected_records": item["affected_records"],
                "recommended_action": item["recommended_action"],
                "status": item["status"]
            })

        audit_file = self.output_directory / "audit_trail.json"

        with open(audit_file, "w") as file:
            json.dump(audit_entries, file, indent=4)

        print("Audit trail saved:", audit_file)


if __name__ == "__main__":

    # Sample data for independent testing

    profiling_results = [
        {
            "dataset": "customers.csv",
            "total_rows": 5025,
            "total_columns": 4
        },
        {
            "dataset": "accounts.csv",
            "total_rows": 7500,
            "total_columns": 4
        },
        {
            "dataset": "transactions.csv",
            "total_rows": 50100,
            "total_columns": 6
        }
    ]

    investigation_results = [
        {
            "dataset": "transactions",
            "issue": "Missing transaction amounts",
            "count": 100,
            "severity": "HIGH"
        },
        {
            "dataset": "transactions",
            "issue": "Invalid transaction dates",
            "count": 50,
            "severity": "MEDIUM"
        }
    ]

    remediation_results = [
        {
            "dataset": "transactions",
            "issue": "Missing transaction amounts",
            "affected_records": 100,
            "recommended_action": "Retrieve original amounts from source.",
            "status": "PENDING_APPROVAL"
        }
    ]

    output_directory = Path(__file__).resolve().parent.parent / "outputs"

    reporter = QualityReporterAgent(output_directory)

    report = reporter.generate_report(
        profiling_results,
        investigation_results,
        remediation_results
    )

    reporter.save_report(report)
    reporter.generate_audit_trail(remediation_results)

    print("\nQUALITY REPORT SUMMARY")
    print(json.dumps(report["summary"], indent=4))
