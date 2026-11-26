# Versioning, immutability, and audit trail

## Immutable history

Approved or historically relied-upon artifacts are preserved byte-for-byte. Never edit them in place. Corrections create a new version, with the prior version retained.

## Required change record

Each change must record: artifact/path; previous and new version; author/reviewer; timestamp; reason; evidence; exact change; validation performed; result; unresolved risks; and SHA-256 before/after where applicable.

## Git history

- `main` is the controlled integration branch.
- Use focused branches for changes; merge reviewed changes through pull requests.
- Do not rewrite published history or force-push.
- The first import commit must be `baseline import` and must contain only the audited import candidate plus repository governance files.
- Tag the baseline commit only after post-push file count, path, byte-size, and hash checks pass.

## Data handling

Raw PHMSA data is not part of this import candidate. Add it only after an explicit decision on repository storage, access, and licensing/redistribution constraints. Do not commit local copies, credentials, or unredacted personal information.
