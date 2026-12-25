# Evaluation

## Question
What utility/privacy trade-off emerges when recommendations are limited to explicit consented features and minimum cohort support?

## Metrics
- Recommendation utility
- Suppression rate
- Hidden-feature leakage tests
- Ranking stability
- Coverage

## Falsification
- Unconsented features affect rank.
- Low-support items leak through.
- Empty preference sets produce personalized inference.


## Optional local differential privacy

`randomized_response.py` implements binary randomized response with truthful-report probability `exp(epsilon)/(1+exp(epsilon))`, an unbiased aggregate count estimator, and a clipped integer support count for threshold-based recommendation. `item_from_private_support` integrates the privatized support estimate into `Item` construction. The guarantee is epsilon-local DP for one binary report per participant. Repeated reports about multiple items or features compose and require an explicit total privacy budget; this helper does not solve that composition problem. Clipping the unbiased count estimate to the valid cohort range introduces bias. This is not secure aggregation, authenticated cohort membership, or end-to-end private recommendation. Utility/privacy trade-offs must be measured across epsilon values on a frozen dataset before making product claims.
