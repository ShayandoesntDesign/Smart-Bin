# Batch 1 compartment model

Platform data stores exactly four numbered compartments per bin (`1..4`) with a
JSON category mapping, capacity, fill level and status. The database enforces the
number range and uniqueness per bin; application logic must enforce the exactly-four
creation invariant. Category definitions remain independent from physical mapping.

`CompartmentDecisionEngine` first delegates confidence, category and controller checks
to the existing `DecisionEngine`. It then applies an explicit per-bin mapping. A
missing mapping is rejected for manual review; it is never guessed. The global
`AppConfig.categories` mapping remains a backward-compatible fallback.
