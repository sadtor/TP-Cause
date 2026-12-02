# Response to Reviewer 2

**Manuscript Title:** *Temporal Generalization, Prior-Correction Trade-offs, and Conformal Prediction Limits in PHMSA Gas Transmission and Gathering Incident Cause Classification: A Retrospective Empirical Audit*  
**Journal:** *Reliability Engineering & System Safety*  
**Author:** Sadegh Torfi (`storfi@gmail.com`)  
**Branch & Latest Manuscript Commit:** `docs/manuscript-ress-v1` (`1e1b828`)

---

Dear Reviewer 2,

Thank you for your thorough and constructive review. All revisions have been applied cleanly on the `docs/manuscript-ress-v1` branch while leaving the frozen scientific/code audit baseline (`main`, commit `3f0ae550de04fb905252e8eaac692c8290d63edb`, tag `v1.0-retrospective-audit`) untouched.

## Summary of Key Updates

* **A1–A4 (Conformal APS & Provenance Hashes):** Aligned the APS definition and non-randomized prediction-set inclusion rule with the locked implementation (`_aps_score` / `_aps_prediction_set`), verified all 64-character SHA-256 digests and artifact/run identifiers, and corrected the figure-archive digest typo.
* **B1–B8 (Methodology, Missingness & Record Selection):** Clarified missingness interpretations across partitions, documented the 99-feature Train-only encoding and pure-Python estimators (`class_balanced_bagged_cart_v1`, `multinomial_logistic_sgd_v1`, `class_balanced_multinomial_logistic_sgd_v1`), specified the v1.0 SHA-256 calibration split and `Partial_2026` snapshot handling, and documented report-level record selection (`2,071` report records, `2,071` unique non-blank `REPORT_NUMBER` values, no artificial deduplication by operator/timestamp/NRC/narrative similarity, and no form-revision inference from `REPORT_TYPE` or `REPORT_RECEIVED_DATE`).
* **C1–C6, D & E (Layout, References & Reproducible Build):** Fixed table column widths/spacing and page flow, normalized Greek and mathematical Unicode symbols in the LaTeX build pipeline, verified all 31 bibliography entries and cross-references, and added explicit 8-class (`C01`–`C08`) and support validation for Table 4 in CI.

Sincerely,  
**Sadegh Torfi**
