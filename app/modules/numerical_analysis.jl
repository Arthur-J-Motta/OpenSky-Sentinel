module NumericalAnalysis

export analyze_values

function analyze_values(values::Vector{Float64})
    if isempty(values)
        throw(ArgumentError("The dataset cannot be empty."))
    end

    if !all(isfinite, values)
        throw(ArgumentError("All values must be finite."))
    end

    sorted_values = sort(values)

    count = length(sorted_values)
    mean_value = sum(sorted_values) / count

    median_value = if isodd(count)
        sorted_values[(count + 1) ÷ 2]
    else
        (
            sorted_values[count ÷ 2] +
            sorted_values[count ÷ 2 + 1]
        ) / 2
    end

    variance = sum(
        (value - mean_value)^2
        for value in sorted_values
    ) / (count - 1)

    standard_deviation = count > 1 ? sqrt(variance) : 0.0

    return Dict(
        "count" => count,
        "minimum" => minimum(sorted_values),
        "maximum" => maximum(sorted_values),
        "mean" => mean_value,
        "median" => median_value,
        "standard_deviation" => standard_deviation,
    )
end

end



2. Criar o primeiro teste
Abra:

julia/test/test_numerical_analysis.jl

Cole:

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