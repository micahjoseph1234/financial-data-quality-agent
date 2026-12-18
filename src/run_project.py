
from pathlib import Path

from orchestrator import DataQualityOrchestrator
from approval_engine import HumanApprovalEngine
from execution_engine import DataExecutionEngine


def main():

    project_directory = Path(__file__).resolve().parent.parent

    data_directory = project_directory / "data"
    output_directory = project_directory / "outputs"

    print("\n======================================")
    print(" FINANCIAL DATA QUALITY AGENT")
    print(" END-TO-END EXECUTION")
    print("======================================")

    # STEP 1: Run data quality pipeline
    print("\nSTEP 1: DATA QUALITY PIPELINE")

    orchestrator = DataQualityOrchestrator()
    orchestrator.run_pipeline()

    # STEP 2: Human approval
    print("\nSTEP 2: HUMAN APPROVAL")

    approval_engine = HumanApprovalEngine(output_directory)

    recommendations = approval_engine.load_recommendations()

    reviewer = input("\nEnter reviewer name: ").strip()

    if not reviewer:
        raise ValueError("Reviewer name cannot be empty.")

    decisions = approval_engine.request_approval(
        recommendations,
        reviewer
    )

    approval_engine.save_decisions(decisions)

    # STEP 3: Execute approved corrections
    print("\nSTEP 3: CONTROLLED REMEDIATION")

    execution_engine = DataExecutionEngine(
        data_directory,
        output_directory
    )

    execution_engine.run()

    print("\n======================================")
    print(" PROJECT EXECUTION COMPLETED")
    print("======================================")


if __name__ == "__main__":
    main()
