# Status

## Implemented
- item feature representation
- explicit opt-in preference set
- append-only consent opt-in/revocation ledger
- current-consent snapshot used by recommendation
- content-overlap scoring
- minimum cohort-support gate
- deterministic ranking
- no hidden-preference inference when preference set is empty
- audit events
- unit tests + CI
- example fixture and research/architecture docs

## Not claimed
- formal differential privacy
- production personalization
- behavioral tracking
- hidden-interest inference
- large-scale collaborative filtering
- cryptographically authenticated user identity or consent

## Boundary
This is not differential privacy, federated learning, k-anonymity certification, or a production recommender. The privacy behavior is a design constraint, not a formal guarantee.


## Prevalence sensitivity added

The new prevalence sweep varies true support over 10%, 30%, 50% and 80%, compares empirical and analytic estimator variance across epsilon, and reports clipping bias. Results are archived with the original epsilon sweep; no production privacy claim is added.
