# Independent review and audit for TP-Cause

This procedure describes how to assess a material change. It does not activate automation, reopen Phase C, or authorize experiments or merges.

## Evidence and responsibilities

1. The coordinator identifies the base and candidate commit IDs, changed paths, applicable owner decision and public evidence. Include open pull requests even when main has not changed. Record missing CI results as unknown.
2. The implementer describes the change and its limits. The implementer cannot sign off on their own work.
3. An independent reviewer checks the diff against the stated objective, scientific claims, interpretation limits and relevant closure records. Cite specific passages and describe any required corrections.
4. A separate auditor checks the same revision directly against original evidence, authorization boundaries, artifact identities and available checks. Distinguish recorded results from independently reproduced results. Do not run experiments without authorization.
5. The coordinator collects both findings independently before sharing conclusions. Preserve disagreements and send unresolved questions to the owner. Only the owner can authorize a merge or additional research.

## Decision record

Each assessment identifies the role, date, exact revision, evidence examined, limitations, findings and disposition (pass, changes requested, or blocked). Missing evidence or an unavailable independent assessor leaves the relevant assessment blocked. A changed candidate requires reassessment. Prior package approvals do not cover a new revision.

## Publication boundary

Public branches may contain technical documentation, authorized code and sanitized reports. Before committing, inspect the diff for private links, identifiers, raw records, secrets and unpublished material. Keep drafts and sensitive files in private Drive storage. If evidence cannot be disclosed, state the verification limit without exposing its location or contents.
