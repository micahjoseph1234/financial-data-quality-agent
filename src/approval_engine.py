
import json
from pathlib import Path
from datetime import datetime


class HumanApprovalEngine:

    def __init__(self, output_directory):

        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)

        self.queue_file = self.output_directory / "remediation_queue.json"
        self.approval_file = self.output_directory / "approval_decisions.json"

    def load_recommendations(self):

        if not self.queue_file.exists():
            raise FileNotFoundError(
                "Remediation queue not found. Run the remediation agent first."
            )

        with open(self.queue_file, "r") as file:
            return json.load(file)

    def request_approval(self, recommendations, reviewer):

        decisions = []

        for index, item in enumerate(recommendations, start=1):

            print("\n================================")
            print(f"REMEDIATION REQUEST {index}")
            print("================================")

            print("Dataset:", item["dataset"])
            print("Issue:", item["issue"])
            print("Affected records:", item["affected_records"])
            print("Severity:", item["severity"])
            print("Recommended action:", item["recommended_action"])
            print("Reason:", item["reason"])

            while True:

                choice = input(
                    "\nApprove / Reject / Skip? (A/R/S): "
                ).strip().upper()

                if choice in ["A", "R", "S"]:
                    break

                print("Invalid choice. Enter A, R or S.")

            if choice == "A":
                status = "APPROVED"

            elif choice == "R":
                status = "REJECTED"

            else:
                status = "PENDING_APPROVAL"

            decision = {
                "dataset": item["dataset"],
                "issue": item["issue"],
                "affected_records": item["affected_records"],
                "recommended_action": item["recommended_action"],
                "status": status,
                "reviewer": reviewer,
                "decision_timestamp": datetime.now().isoformat()
            }

            decisions.append(decision)

            print("Decision recorded:", status)

        return decisions

    def save_decisions(self, decisions):

        with open(self.approval_file, "w") as file:
            json.dump(decisions, file, indent=4)

        print("\nApproval decisions saved:", self.approval_file)


if __name__ == "__main__":

    output_directory = Path(__file__).resolve().parent.parent / "outputs"

    approval_engine = HumanApprovalEngine(output_directory)

    recommendations = approval_engine.load_recommendations()

    reviewer = input("Enter reviewer name: ").strip()

    if not reviewer:
        raise ValueError("Reviewer name cannot be empty.")

    decisions = approval_engine.request_approval(
        recommendations,
        reviewer
    )

    approval_engine.save_decisions(decisions)
