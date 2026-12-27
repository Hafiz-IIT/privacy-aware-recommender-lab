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


## Privacy-utility experiment

`run_epsilon_sweep.py` evaluates binary randomized response on a synthetic 1,000-person cohort with 30% true support, across six epsilon values and 100 independent random seeds. It reports raw unbiased estimator MAE/RMSE/bias and the bias introduced by clipping the count to the valid cohort range. CI executes and archives all per-seed results. The guarantee is epsilon-local DP for one binary report per participant; repeated reports compose. This is not an end-to-end private recommender or a production privacy audit.


## Prevalence and analytic-variance sensitivity

`run_prevalence_sweep.py` evaluates 1,000 participants at true support rates 10%, 30%, 50% and 80%, six epsilon values, and 100 seeds. For the unbiased estimator, analytic variance is (N p(1-p)/(2p-1)^2), where (p=1/(1+e^{-\epsilon})). The experiment reports empirical variance-to-analytic-variance ratios, raw estimator bias/RMSE, and clipping bias. It tests whether the estimator matches its known sampling variance and how clipping behaves at different prevalences. One-shot local-DP guarantees and composition limits remain unchanged.
