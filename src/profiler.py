
import pandas as pd
from pathlib import Path


class DataProfilerAgent:

    def __init__(self, data_directory):
        self.data_directory = Path(data_directory)

    def profile_dataset(self, file_name):

        file_path = self.data_directory / file_name

        df = pd.read_csv(file_path)

        report = {
            "dataset": file_name,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "missing_values": df.isnull().sum().to_dict(),
            "duplicate_rows": int(df.duplicated().sum()),
            "column_types": df.dtypes.astype(str).to_dict()
        }

        return report

    def profile_all(self):

        reports = []

        for file_name in [
            "customers.csv",
            "accounts.csv",
            "transactions.csv"
        ]:
            reports.append(self.profile_dataset(file_name))

        return reports


if __name__ == "__main__":

    data_directory = Path(__file__).resolve().parent.parent / "data"

    profiler = DataProfilerAgent(data_directory)

    results = profiler.profile_all()

    for report in results:
        print("\nDATASET:", report["dataset"])
        print("Rows:", report["total_rows"])
        print("Columns:", report["total_columns"])
        print("Missing values:", report["missing_values"])
        print("Duplicate rows:", report["duplicate_rows"])
        print("Column types:", report["column_types"])
