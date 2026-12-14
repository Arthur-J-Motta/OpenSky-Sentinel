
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

    def analyze_values(self, values):
        if not self.julia_executable.is_file():
            raise FileNotFoundError("Julia executable not found.")

        if not self.module_path.is_file():
            raise FileNotFoundError("Julia module not found.")

        if not values:
            raise ValueError("The dataset cannot be empty.")

        numeric_values = [float(value) for value in values]

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            input_path = temp_path / "input.json"
            output_path = temp_path / "output.json"

            input_path.write_text(
                json.dumps(numeric_values),
                encoding="utf-8",
            )

            script = f"""
include(raw"{self.module_path}")

using .NumericalAnalysis
using JSON

input_path = raw"{input_path}"
output_path = raw"{output_path}"

values = Float64.(JSON.parsefile(input_path))
results = analyze_values(values)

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
