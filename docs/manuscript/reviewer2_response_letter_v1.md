# Response to Reviewer 2 — TP-Cause manuscript v1

**Manuscript scope:** retrospective temporal classification of PHMSA Gas Transmission & Gathering incident CAUSE categories using the locked 13-READY-field Layer 3 feature view.

**Evidence package:** Layer 3 Revision Diagnostics Artifact `15394815837` (JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`); Governance Index, Section 65, accepted at commit `079dde74367c04ac7172eb3833fec1b59c9de06c`; and `docs/layer3_feature_availability_audit.md` (blob `823a994f05ae50af5574cba52851a7385bc96be7`). Numerical references below are restricted to the verified artifact and the cited audit/governance record.

> **Provenance qualification.** This is a formal response-letter draft organized around the seven Major Concern headings in the project's internal Reviewer-2-style technical assessment. No external reviewer report or verbatim reviewer comments were supplied. Accordingly, the headings below are an explicit reconstruction of that internal assessment, not a claim that these are quotations or the exact wording of a journal reviewer.

## Revised overall contribution and claim boundary

We have reframed the manuscript as an **empirical audit of temporal distribution shift, class-imbalance and prior-correction trade-offs, calibration uncertainty, and the practical limits of conformal prediction sets** in a temporally partitioned PHMSA incident dataset. The paper does not claim a deployable incident-cause decision system, validated initial-notification prediction, reliable selective classification, or operational readiness. The diagnostic artifact itself is marked `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`; successful execution and artifact verification are not equivalent to model acceptance.

The locked temporal design is Train (2010–2017; n=985), Validation (2018–2020; n=377), Test_1 (2021–2022; n=247), Test_2 (2023–2025; n=374), and a separate, unpooled Partial_2026 slice (n=88). Validation is disjointly allocated to probability calibration (n=196) and conformal calibration (n=181). Estimators and preprocessing are fitted on Train only; Test_1 and Test_2 are frozen evaluations. Partial_2026 is preliminary and is not pooled with the test partitions.

## Major Comment 1 — Class imbalance and the adequacy of aggregate performance metrics

**Response.** We agree that overall accuracy alone is inadequate for this eight-class problem. The revised manuscript reports the complete class counts and proportions for every temporal partition (Table 1), and evaluates accuracy alongside balanced accuracy, macro-F1, log-loss, multiclass Brier score, per-class results, and confusion matrices. Uncertainty intervals are reported for the five metrics for which the artifact contains 500-replicate stratified percentile bootstrap intervals (Table 3).

The imbalance is material and changes over time. In Train, class C01 accounts for 29.54% (291/985), while C08 accounts for 4.57% (45/985). In Test_1, C01 rises to 44.13% (109/247) and C08 falls to 2.02% (5/247). In Test_2, C01 is 34.76% (130/374), while C08 is 4.28% (16/374). The class-specific supports, rather than only pooled metrics, are therefore necessary to interpret the estimates. The empirical-prior baseline is retained as a deliberately weak reference: its balanced accuracy is 0.125 on each of the three evaluation slices, consistent with predicting one class only.

**Manuscript changes.** Table 1 provides all eight class counts and proportions. Table 3 gives all five model arms and all available bootstrap intervals. The manuscript will avoid describing an accuracy advantage as a general performance improvement when balanced accuracy or macro-F1 moves in the opposite direction.

## Major Comment 2 — Temporal distribution shift and generalization

**Response.** We agree that a random split would not establish temporal generalization. The manuscript retains the chronological Train/Validation/Test_1/Test_2 design and explicitly quantifies prevalence drift relative to Train using total-variation distance (TVD) and Jensen–Shannon divergence (JSD; bits).

The verified prevalence drift is TVD/JSD 0.1166/0.0142 for Validation, 0.1679/0.0246 for Test_1, 0.0794/0.0073 for Test_2, and 0.1767/0.0510 for Partial_2026. These results show that shift is not constant or monotonic across the later partitions. The preliminary 2026 slice has the largest measured prevalence drift, but its n=88 support and incomplete-year status preclude treating it as a stable future-period estimate.

We also report raw field-level missingness drift (Table 2), because changes in data availability can accompany changes in class prevalence. This is not conflated with class-prevalence drift. No test partition is used for model fitting, probability calibration, or conformal-quantile estimation.

**Manuscript changes.** Table 1 reports the eight-class prevalence and TVD/JSD; Table 2 reports missingness rates and signed field-level deltas. Test_1 and Test_2 are described as separate frozen temporal evaluations. Partial_2026 is explicitly preliminary and unpooled.

## Major Comment 3 — Class weighting, prior correction, and model-selection claims

**Response.** We agree that class weighting and prior correction do not have a universally beneficial effect and must be treated as competing sensitivity arms rather than as an assumed remedy. The revised comparison includes empirical prior, unweighted multinomial logistic regression, class-balanced multinomial logistic regression, balanced logistic regression with prior correction, and a nonlinear tree ensemble (Table 3).

The results illustrate the trade-off. On Test_2, unweighted logistic and balanced-logistic prior-corrected arms have the same accuracy (0.4011), balanced accuracy (0.1546), and macro-F1 (0.1141), while the prior-corrected arm has worse log-loss (1.6951 versus 1.6421) and multiclass Brier score (0.7315 versus 0.7048). The class-balanced logistic arm instead improves balanced accuracy (0.3117) and macro-F1 (0.2511), but has lower accuracy (0.3636) and worse log-loss/Brier (1.8188/0.7838) than unweighted logistic. Test_1 shows the same broad tension: the prior-corrected and unweighted logistic arms both have accuracy 0.498, while the class-balanced arm has higher balanced accuracy (0.2995) and macro-F1 (0.2367) but lower accuracy (0.3684).

Thus, we do not select prior correction as a universal winner. The point is the empirically visible trade-off between majority-class accuracy and minority-class sensitivity, not a claim that one adjustment solves class imbalance.

**Manuscript changes.** Table 3 reports all five arms and uncertainty intervals. We will use the terms *sensitivity comparison* and *trade-off*, not *optimal correction* or *best model*.

## Major Comment 4 — Conformal prediction: finite-sample limits, set size, and coverage under shift

**Response.** We agree that marginal coverage without set-size information can be misleading. The revised results report LAC and APS at α ∈ {0.01, 0.05, 0.10}, including marginal coverage, mean and median set size, singleton rate, empty-set rate, and class-conditional coverage highlights on Test_1, Test_2, and Partial_2026 (Table 4).

The conformal-calibration sample contains n=181 observations. At α=0.01 the finite-sample quantile uses the maximum calibration order statistic, k=181; the nominal tail resolution is 1/(181+1) ≈ 0.00549. Consequently, this extreme-tail setting is highly sensitive to individual calibration scores. It should not be presented as precise evidence of 99% operational coverage.

The prediction sets are often too large to support useful selective decisions. For example, APS may return all eight classes for every test observation at α=0.05, yielding 100% empirical coverage but mean and median set size of eight and zero singleton rate. Such coverage is not operationally informative. Conversely, Partial_2026 displays clear empirical under-coverage for several arms. For balanced-logistic prior-corrected LAC, coverage is 82.95% at α=0.05 and 76.14% at α=0.10; corresponding APS coverage is 88.64% and 84.09%. These n=88 results are preliminary, but they directly preclude an unqualified coverage claim under temporal shift.

Class-conditional empirical coverage is also shown with its class support. Small supports, especially for less prevalent classes, make per-class estimates unstable; apparent 100% class coverage in a small cell should not be interpreted as a precise guarantee. The paper distinguishes empirical test coverage from the usual conformal marginal-coverage statement, whose assumptions may not hold under temporal distribution shift.

**Manuscript changes.** Table 4 includes the full model/method/alpha grid, set-size and singleton/empty summaries, and min–max class-conditional coverage highlights. The α=0.01 finite-sample ceiling and Partial_2026 under-coverage are explicitly flagged. We remove any implication that the resulting sets constitute useful selective classification.

## Major Comment 5 — Probability calibration, temperature uncertainty, and split sensitivity

**Response.** We agree that a single fitted temperature is insufficient to characterize calibration uncertainty. The revised manuscript reports each fitted temperature and its 500-resample percentile bootstrap 95% interval, together with a 20-salt Validation split sensitivity analysis (Table 5). The candidate grid was widened and retained as a finite discrete grid; the intervals therefore reflect row-resampling instability on that grid, not continuous-parameter uncertainty.

The primary fitted temperatures are: empirical prior T=0.70 [0.60, 0.90]; unweighted multinomial logistic T=0.60 [0.50, 0.70]; class-balanced logistic T=0.20 [0.15, 0.25]; balanced logistic with prior correction T=0.60 [0.50, 0.70]; and nonlinear tree ensemble T=0.25 [0.15, 0.60]. The 20-salt results report mean, standard deviation, minimum, and maximum for temperature, LAC/APS conformal quantiles, and Test_1/Test_2 coverage and mean set size. This makes the sensitivity to the disjoint Validation allocation visible rather than hiding it behind one split.

Top-label ECE is reported as a ten-bin point estimate. **The verified artifact does not contain bootstrap confidence intervals for ECE**, so Table 3 marks those intervals as not reported. We do not infer ECE uncertainty from the bootstrap intervals of other metrics or reconstruct it from binned reliability summaries.

**Manuscript changes.** Table 5 presents primary fitted temperatures and bootstrap intervals, plus 20-salt mean/SD/min/max summaries. Table 3 identifies the missing ECE interval explicitly. Calibration is discussed as uncertain and sensitive, not as solved by temperature scaling.

## Major Comment 6 — Feature availability at prediction time and leakage control

**Response.** We agree that semantic pre-event relevance is not proof of actual availability at the stated prediction time. The audit defines prediction at initial incident notification, before investigation, and documents each of the 13 READY fields. It explicitly states that no timestamped operator-system extract or original-notification snapshot currently establishes field-by-field availability. Some fields have plausible pre-event asset, geographic, or regulatory referents, but their values in a later PHMSA report do not prove that the same values were accessible at initial notification.

Accordingly, the study is described as a retrospective temporal proxy experiment under pre-event availability assumptions. None of the 13 READY fields is certified as notification-available. The manuscript will not claim that the current feature matrix is a validated live-notification input set.

The audit also documents the leakage boundary. The primary feature view remains exactly the 13 READY fields and their deterministic blank indicators. Sixteen candidate-only fields, four blocked fields, and ten conditional fields remain excluded. The E7/E8 eight-child/two-parent group remains conditional; `LENGTH_SEGMENT_ISOLATED` also remains excluded. Target-derived fields (`CAUSE`, `CAUSE_DETAILS`, `ROOT_CAUSE_CATEGORY`, `ROOT_CAUSE_TYPE`), Part J, Set B incident-stage variables, Set C/post-event outcomes, identifiers/administrative/report dates, narratives/free text, and other explicit or prefix-based leakage families remain excluded.

**Manuscript changes.** Supplementary Table 6 summarizes each READY field's temporal availability hypothesis and evidence gap, along with the exclusion boundary. The Methods and Limitations sections will state that operational availability is unverified and that a timestamped initial-notification replay is required before any operational claim.

## Major Comment 7 — Interpretability, explanation stability, and governance consistency

**Response.** We agree that explanation claims require their own validation and cannot be inferred from predictive metrics. MC7/SHAP has been explicitly descoped from manuscript v1 under the Owner-accepted governance record. No SHAP values, feature-attribution plots, explanation-stability scores, or SHAP-based conclusions are included in this manuscript. Explanation stability is future work only and would require separate authorization and independent review.

We have also reconciled the governance chronology. Earlier statements that Layer 1/Layer 2 design gates did not themselves authorize empirical training remain historically accurate. Subsequent Owner instructions separately authorized the bounded Layer 3 empirical diagnostics under the locked feature, Train-only fitting, disjoint Validation calibration, and frozen-test boundaries. This does not amend Layer 1 or Layer 2, and it does not retroactively change the meaning of earlier records. Governance Section 65 records the corrected raw-missingness and temperature-grid work and supersedes the erroneous zero-blank statement in Section 64.4.

**Manuscript changes.** All SHAP/explanation-stability claims are removed from v1. The manuscript cites Governance Section 65 for the corrected MC2 missingness audit and MC5 temperature-grid revision, and clearly distinguishes Layer 1/2 governance from the separately authorized Layer 3 analysis.

## Additional Concerns

### A. Raw missingness was previously misreported

The prior Section 64.4 statement that all 13 READY fields had zero raw blanks is withdrawn and must not be used. The corrected artifact counts raw cells directly and reconciles them against the missingness sidecar. Nine of 13 READY fields have non-zero raw blanks, totaling 8,885 field-level blank cells. The four zero-blank fields are `MOP_PSIG`, `PIPE_FACILITY_TYPE`, `CLASS_LOCATION_TYPE`, and `PRESSURE_RESTRICTION_IND`. Table 2 reports all 13 fields, all five partitions, and signed drift versus Train. The total is a count of field-level blank cells, not distinct incident rows.

### B. Missingness is not synonymous with operational unavailability

The raw blank rates describe the retrospective MDM extract. They do not establish whether a value was unavailable in the operator's system at notification. The audit distinguishes a raw blank, a structural-not-applicable sidecar state, a nonblank `UNKNOWN` token, and a model-encoding fallback. In particular, literal `UNKNOWN` in `WATER_DEPTH` is treated as a missing numeric value by the encoder while the deterministic raw blank indicator remains false. These states must not be collapsed into a claim about notification-time availability.

### C. Small samples and class-conditional uncertainty

Test_1 has n=247, Test_2 n=374, and Partial_2026 n=88. Some class supports are small, particularly C08 in Test_1 (n=5). Point estimates and class-conditional coverage should therefore be interpreted with their supports and uncertainty limitations in view. Bootstrap intervals are stratified percentile intervals over 500 replicates; they do not remove the limitation imposed by small class supports or establish robustness to unobserved temporal regimes.

### D. Partial_2026 is not a full-year validation set

Partial_2026 is explicitly a preliminary reporting slice, n=88, unpooled from Test_1 and Test_2. It shows prevalence drift TVD 0.1767 and JSD 0.0510 versus Train, and empirical conformal under-coverage for several arms/alphas. It is not treated as a full-year test, a final 2026 estimate, or a stable estimate of future performance.

### E. Calibration metrics have different uncertainty coverage

The artifact supplies 500-replicate bootstrap intervals for accuracy, balanced accuracy, macro-F1, log-loss, and multiclass Brier score, and temperature intervals for fitted T. It does not supply a bootstrap interval for top-label ECE. This omission is disclosed in Table 3 and is not silently repaired by substituting another metric's interval.

### F. No universal model winner or operational threshold is claimed

The model arms trade accuracy against balanced accuracy, macro-F1, log-loss, Brier score, and calibration. The revised manuscript reports the comparisons without selecting a universal winner. No operational decision threshold, alert policy, or deployment recommendation is inferred from this diagnostic study.

### G. Reproducibility and evidence identity

The response and tables identify Artifact `15394815837` by its verified JSON SHA-256. The corrected artifact from Run `46451416486` is the only artifact used for raw missingness rates and drift; the earlier Run `46449626336` artifact is not used for those claims. Governance Section 65 records the source correction, implementation/test commits, successful Actions run, and protected boundaries. The verified workflow run completed successfully with 115 tests across Layer 3, MDM Builder, ZIP publication safety, IO Guard, and Layer 1 atomic publication suites.

## Final statement of limitations

The results support a cautious empirical account of temporal prevalence shift, missingness drift, model/prior-correction trade-offs, calibration instability, and large or under-covering conformal sets. They do **not** establish operational notification-time feature availability, reliable selective classification, or deployment readiness. A future operational study must obtain timestamped original-notification payloads or contemporaneous operator-system snapshots for the 13 READY fields, establish effective-time and revision-history semantics, quantify notification-time missingness, and repeat temporal evaluation using only demonstrably available information. MC7/SHAP remains outside manuscript v1.

---

**Owner-accepted governance reference:** Section 65, commit `079dde74367c04ac7172eb3833fec1b59c9de06c`.  
**Diagnostics reference:** Artifact `15394815837`, JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`.