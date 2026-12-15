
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

            if not reader.fieldnames:
                raise ValueError("The CSV file has no header.")

            columns = reader.fieldnames
            rows = list(reader)

        return columns, rows

    def analyze_with_numeric_values(self):
        columns, rows = self.load_dataset()

        report = {
            "file": self.file_path.name,
            "total_rows": len(rows),
            "total_columns": len(columns),
            "columns": {},
        }

        numeric_values = {}

        for column in columns:
            values = [
                row.get(column, "")
                for row in rows
            ]

            missing = sum(
                1 for value in values
                if value is None or not value.strip()
            )

            column_numeric_values = []

            for value in values:
                if value is None or not value.strip():
                    continue

                try:
                    column_numeric_values.append(float(value))
                except ValueError:
                    continue

            is_numeric = bool(column_numeric_values)

            column_report = {
                "missing_values": missing,
                "numeric": is_numeric,
            }

            if is_numeric:
                column_report.update({
                    "numeric_count": len(column_numeric_values),
                    "minimum": min(column_numeric_values),
                    "maximum": max(column_numeric_values),
                    "mean": (
                        sum(column_numeric_values)
                        / len(column_numeric_values)
                    ),
                })

                numeric_values[column] = column_numeric_values

            report["columns"][column] = column_report

        return report, numeric_values

    def analyze(self):
        report, _ = self.analyze_with_numeric_values()
        return report
