
from pathlib import Path
import json

from profiler import DataProfilerAgent
from investigator import QualityInvestigatorAgent
from remediation import RemediationAdvisorAgent
from reporter import QualityReporterAgent


class DataQualityOrchestrator:

    def __init__(self):

        self.project_directory = Path(__file__).resolve().parent.parent
        self.data_directory = self.project_directory / "data"
        self.output_directory = self.project_directory / "outputs"

        self.profiler = DataProfilerAgent(self.data_directory)
        self.investigator = QualityInvestigatorAgent(self.data_directory)
        self.advisor = RemediationAdvisorAgent(self.output_directory)
        self.reporter = QualityReporterAgent(self.output_directory)

    def run_pipeline(self):

        print("\n========== DATA QUALITY PIPELINE STARTED ==========")

        # Agent 1: Profile datasets
        print("\n[1] Running Data Profiler Agent...")

        profiling_results = self.profiler.profile_all()

        # Agent 2: Investigate quality issues
        print("\n[2] Running Quality Investigator Agent...")

        investigation_results = self.investigator.investigate()

        # Agent 3: Generate remediation recommendations
        print("\n[3] Running Remediation Advisor Agent...")

        remediation_results = self.advisor.generate_recommendations(
            investigation_results
        )

        # Agent 4: Generate consolidated report
        print("\n[4] Running Quality Reporter Agent...")

        report = self.reporter.generate_report(
            profiling_results,
            investigation_results,
            remediation_results
        )

        self.reporter.save_report(report)
        self.reporter.generate_audit_trail(remediation_results)

        # Save investigation results separately
        investigation_file = self.output_directory / "investigation_results.json"

        with open(investigation_file, "w") as file:
            json.dump(investigation_results, file, indent=4)

        print("\n========== PIPELINE COMPLETED ==========")

        print("\nFINAL SUMMARY:")
        print(json.dumps(report["summary"], indent=4))

        return report


if __name__ == "__main__":

    orchestrator = DataQualityOrchestrator()

    orchestrator.run_pipeline()
