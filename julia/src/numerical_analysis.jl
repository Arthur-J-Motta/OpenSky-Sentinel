
module NumericalAnalysis

export analyze_values, analyze_columns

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

    variance = count > 1 ? sum(
        (value - mean_value)^2
        for value in sorted_values
    ) / (count - 1) : 0.0

    standard_deviation = sqrt(variance)

    return Dict(
        "count" => count,
        "minimum" => minimum(sorted_values),
        "maximum" => maximum(sorted_values),
        "mean" => mean_value,
        "median" => median_value,
        "standard_deviation" => standard_deviation,
    )
end

function analyze_columns(columns::Dict{String, Vector{Float64}})
    results = Dict{String, Any}()

    for (column_name, values) in columns
        results[column_name] = analyze_values(values)
    end

    return results
end

end