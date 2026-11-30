# TP-Cause Methodology Clarification: Internal Cross-Validation Schedule
**Document ID:** `METHODOLOGY_CLARIFICATION_CV_v1_0`
**Effective Date:** 2026-11-27
**Status:** Approved — Governance Clarification
**Layer 1 Status:** LOCKED (`v4.9` | Tag `layer1-v4.9-locked` -> `fa77d4241a8beed51adc2fe28608af1f7bcebe8f`)
**Training Status:** STOPPED

---

## 1. Purpose and Scope
This clarification formally resolves the recorded methodological ambiguity between `Expanding-window` cross-validation and the recorded parameter `rolling_window_years=2` for Layer 2 of the **TP-Cause** project. It documents the governing interpretation for internal validation within `Train (2010–2017)` and does not modify the locked Layer 1 artifact or authorize model training.

---

## 2. Governing Resolution

### 2.1 Primary Internal CV Protocol — Annual Expanding-Window
Annual expanding-window cross-validation within `Train (2010–2017)` is established as the **primary** internal evaluation protocol for model comparison and out-of-fold (OOF) prediction generation:

| Fold | Training Period | Validation Year | Validation Block | Step | Embargo |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | `2010–2013` | `2014` | 1 calendar year | 1 calendar year | 0 years |
| **2** | `2010–2014` | `2015` | 1 calendar year | 1 calendar year | 0 years |
| **3** | `2010–2015` | `2016` | 1 calendar year | 1 calendar year | 0 years |
| **4** | `2010–2016` | `2017` | 1 calendar year | 1 calendar year | 0 years |

*(Zero-year embargo remains subject to the cross-record and multi-report dependency limitations documented in `LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md`.)*

### 2.2 Secondary Sensitivity Analysis — Two-Year Rolling-Window (`rolling_window_years=2`)
The recorded parameter `rolling_window_years=2` is formally designated as a **secondary sensitivity analysis** evaluating sensitivity to historical data retention and temporal distribution shift. The four two-year moving windows below are established as an **explicit new operational definition** for this sensitivity experiment (not as a claim regarding the unrecorded historical meaning of the parameter):

| Fold | Rolling Training Period | Evaluation Year |
| :---: | :---: | :---: |
| **1** | `2012–2013` | `2014` |
| **2** | `2013–2014` | `2015` |
| **3** | `2014–2015` | `2016` |
| **4** | `2015–2016` | `2017` |

* This rolling-window schedule does **not** replace the primary expanding-window protocol.
* If any two-year window lacks one or more target classes ($n_{c,\text{train}} = 0$), the fixed eight-class universe, `0` probability representation, metric-time numerical clipping rule, and `ABSENT_TRAIN_CLASS` controls defined in Section 7 of `LAYER2_DESIGN_AND_AUDIT_SPEC_v1_0.md` apply strictly.

---

## 3. Non-Authorization Boundary
Approval and recording of this clarification do **not** authorize Model Design Matrix construction, feature encoding/imputation, model fitting (including Dummy Classifier), CV execution, or modification of Layer 1 (`v4.9`). `Training = STOPPED` remains in full force.
