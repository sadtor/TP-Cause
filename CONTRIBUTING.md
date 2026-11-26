# Contribution and change-control rules

- Never overwrite a historical version of a script, DAG, addendum, dataset, or output. Create a new versioned artifact.
- Every substantive change must state rationale, evidence, scope, expected effects, tests, and known limitations.
- Preserve original raw values. Normalization and derived values must be separate, reproducible outputs.
- Do not change DAG edges or gate semantics as a side effect of resolving a record-level anomaly.
- Human review decisions require reviewer, date, evidence basis, decision, and uncertainty/limitation.
- Record SHA-256 for source archives and material artifacts. Recompute hashes after any authorized change.
- Keep credentials, tokens, personal information, and local environment secrets out of the repository.
- No model training or downstream Layer 2/3 execution until the Layer 1 lock criteria are met.
