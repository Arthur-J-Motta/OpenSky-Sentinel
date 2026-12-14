include("../src/numerical_analysis.jl")

using .NumericalAnalysis

values = [120.0, 135.0, 150.0, 145.0, 160.0]

results = analyze_values(values)

println("NUMERICAL ANALYSIS TEST")
println("------------------------------")
println("COUNT: ", results["count"])
println("MINIMUM: ", results["minimum"])
println("MAXIMUM: ", results["maximum"])
println("MEAN: ", results["mean"])
println("MEDIAN: ", results["median"])
println("STANDARD DEVIATION: ", results["standard_deviation"])