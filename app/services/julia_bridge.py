
import json
import subprocess
import tempfile
from pathlib import Path


class JuliaBridge:
    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[2]

        self.julia_executable = (
            Path.home() / ".juliaup" / "bin" / "julia"
        )

        self.module_path = (
            self.project_root
            / "julia"
            / "src"
            / "numerical_analysis.jl"
        )

    def _execute(self, input_data, julia_code):
        if not self.julia_executable.is_file():
            raise FileNotFoundError("Julia executable not found.")

        if not self.module_path.is_file():
            raise FileNotFoundError("Julia module not found.")

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            input_path = temp_path / "input.json"
            output_path = temp_path / "output.json"

            input_path.write_text(
                json.dumps(input_data),
                encoding="utf-8",
            )

            script = f"""
include(raw"{self.module_path}")

using .NumericalAnalysis
using JSON

input_path = raw"{input_path}"
output_path = raw"{output_path}"

{julia_code}

open(output_path, "w") do file
    JSON.print(file, results)
end
"""

            process = subprocess.run(
                [
                    str(self.julia_executable),
                    "--startup-file=no",
                    "-e",
                    script,
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            if process.returncode != 0:
                raise RuntimeError(
                    f"Julia execution failed: {process.stderr}"
                )

            if not output_path.is_file():
                raise RuntimeError(
                    "Julia did not generate the output file."
                )

            return json.loads(
                output_path.read_text(encoding="utf-8")
            )

    def analyze_values(self, values):
        if not values:
            raise ValueError("The dataset cannot be empty.")

        numeric_values = [float(value) for value in values]

        return self._execute(
            numeric_values,
            """
values = Float64.(JSON.parsefile(input_path))
results = analyze_values(values)
""",
        )

    def analyze_columns(self, columns):
        if not isinstance(columns, dict):
            raise TypeError("Columns must be provided as a dictionary.")

        if not columns:
            return {}

        numeric_columns = {}

        for column_name, values in columns.items():
            if not values:
                raise ValueError(
                    f"Column '{column_name}' cannot be empty."
                )

            numeric_columns[column_name] = [
                float(value) for value in values
            ]

        return self._execute(
            numeric_columns,
            """
input_columns = JSON.parsefile(input_path)

columns = Dict{String, Vector{Float64}}(
    name => Float64.(values)
    for (name, values) in input_columns
)

results = analyze_columns(columns)
""",
        )
