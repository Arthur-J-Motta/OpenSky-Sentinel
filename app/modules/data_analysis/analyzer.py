
import csv
from pathlib import Path


class DatasetAnalyzer:
    def __init__(self, file_path):
        self.file_path = Path(file_path)

        if not self.file_path.is_file():
            raise FileNotFoundError(
                f"Dataset not found: {self.file_path}"
            )

        if self.file_path.suffix.lower() != ".csv":
            raise ValueError("Only CSV files are supported.")

    def load_dataset(self):
        with self.file_path.open(
            "r",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        if not reader.fieldnames:
            raise ValueError("The CSV file has no header.")

        return reader.fieldnames, rows

    def analyze(self):
        columns, rows = self.load_dataset()

        report = {
            "file": self.file_path.name,
            "total_rows": len(rows),
            "total_columns": len(columns),
            "columns": {},
        }

        for column in columns:
            values = [
                row.get(column, "")
                for row in rows
            ]

            missing = sum(
                1 for value in values
                if value is None or not value.strip()
            )

            numeric_values = []

            for value in values:
                if value is None or not value.strip():
                    continue

                try:
                    numeric_values.append(float(value))
                except ValueError:
                    continue

            column_report = {
                "missing_values": missing,
                "numeric": bool(numeric_values),
            }

            if numeric_values:
                column_report.update({
                    "numeric_count": len(numeric_values),
                    "minimum": min(numeric_values),
                    "maximum": max(numeric_values),
                    "mean": sum(numeric_values) / len(numeric_values),
                })

            report["columns"][column] = column_report

        return report
