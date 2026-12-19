# Performance

<!-- devflow:starter -->

Describe representative benchmarks, comparison procedure and acceptable measurement variance. Link product targets.

## Recommended practices

Start with an observed bottleneck or a specific target. Link the governing quality requirement rather than declaring a new threshold here.

## Baseline and workload

Describe the operation, representative input sizes, concurrency, environment and revision. Choose a metric and units before comparing alternatives. Separate startup from steady state and identify relevant cache conditions.

## Optimization review

Look for repeated work, unbounded growth, unnecessary allocations and avoidable I/O. Before caching, identify invalidation rules, isolation boundaries and memory limits. Check how a speed improvement affects correctness and other resources.

## Comparison and regression

Run comparable trials under the same conditions. Report sample count, variation and outliers alongside the result. Recheck behavior, explain confounding changes and preserve the raw measurements. Do not generalize beyond the measured workload.
