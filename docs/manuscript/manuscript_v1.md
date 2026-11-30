# Temporal Generalization, Prior-Correction Trade-offs, and Conformal Prediction Limits in PHMSA Gas Transmission and Gathering Incident Cause Classification: A Retrospective Empirical Audit

## Structured Abstract

**Background.** Incident-cause classification from pipeline event records is complicated by temporal changes in cause prevalence, class imbalance, probability-calibration uncertainty, and the distinction between statistical coverage and operationally useful prediction sets. Retrospective report fields may also be unavailable when an operator first notifies a regulator.

**Objective.** To conduct a temporally ordered empirical audit of eight-category CAUSE classification in PHMSA Gas Transmission & Gathering (GTGG) incident records, focusing on temporal prevalence and missingness drift, class-imbalance/prior-correction trade-offs, calibration uncertainty, and conformal prediction-set performance.

**Data and methods.** The analysis used 2,071 PHMSA GTGG incident records from 2010 through the available portion of 2026. Locked partitions were Train (2010–2017; n=985), Validation (2018–2020; n=377), Test_1 (2021–2022; n=247), Test_2 (2023–2025; n=374), and preliminary unpooled Partial_2026 (n=88). Five model arms were compared: empirical prior, unweighted multinomial logistic regression, class-balanced multinomial logistic regression, balanced logistic regression with prior correction, and a nonlinear tree ensemble. Fitting and feature encoding were restricted to Train. Validation was divided into disjoint probability-calibration (n=196) and conformal-calibration (n=181) subsets. Temperature scaling used a fixed expanded candidate grid from 0.10 to 4.00. LAC and APS conformal sets were evaluated at α=0.01, 0.05, and 0.10. Metric uncertainty used 500-replicate percentile bootstrap intervals; Validation-split sensitivity used 20 deterministic SHA-256 salts.

**Results.** CAUSE prevalence changed over time: total-variation distance from Train was 0.1679 on Test_1, 0.0794 on Test_2, and 0.1767 on Partial_2026; corresponding Jensen–Shannon divergences were 0.0246, 0.0073, and 0.0510 bits. Nine of 13 READY fields had non-zero raw blanks, totaling 8,885 field-level blank cells. On Test_1, unweighted logistic regression achieved accuracy 0.498 (95% CI 0.472–0.526), while class-balanced logistic regression had lower accuracy (0.368; 0.312–0.417) but higher balanced accuracy (0.300; 0.249–0.344) and macro-F1 (0.237; 0.193–0.270). Prior correction recovered accuracy to 0.498 but did not recover minority-class discrimination and had higher log-loss than the unweighted arm. The same broad trade-off persisted on Test_2. Top-label ECE is reported as a point estimate; the Owner-accepted computational diagnostics artifact does not contain bootstrap ECE intervals. Conformal sets were often large: class-balanced logistic APS returned all eight classes at α=0.05 and α=0.10 on Test_1; LAC mean set size was 7.279 at α=0.05. At α=0.01, the conformal quantile used the maximum order statistic among 181 calibration scores. Partial_2026 showed empirical under-coverage, including 82.95% for balanced-logistic prior-corrected LAC at α=0.05.

**Conclusions.** The evidence supports an empirical audit of temporal shift, prior-correction trade-offs, calibration uncertainty, and conformal set-efficiency limits under temporal change. It does not establish operational readiness. None of the 13 READY fields is empirically certified as available in the initial notification, and prediction sets are frequently too large to support useful selective classification.

**Keywords:** pipeline incidents; cause classification; temporal validation; class imbalance; prior correction; probability calibration; conformal prediction; missingness drift; PHMSA.

---

## 1. Introduction

Natural-gas transmission and gathering incidents arise from heterogeneous failure mechanisms and operating contexts. Reliable categorization of incident cause is relevant to safety analysis, integrity management, and retrospective learning. Yet a predictive model evaluated on randomly partitioned historical records can overstate likely performance when the data-generating process changes over time. Changes in cause prevalence, reporting practices, field completeness, and the operational availability of predictors can undermine temporal transportability.

A second difficulty is the tension between aggregate classification performance and minority-class recognition. In an imbalanced multi-class problem, a model can achieve apparently reasonable accuracy while performing poorly on less frequent classes. Class weighting may improve balanced accuracy or macro-averaged F1 while worsening probability quality and overall accuracy. Subsequent prior correction can partially restore aggregate accuracy, but it does not necessarily restore minority-class discrimination or improve log-loss. These effects should be evaluated jointly rather than reduced to a single preferred metric.

A third difficulty concerns the distinction between calibrated probabilities and prediction sets. Temperature scaling can alter probability calibration, but its fitted value may be unstable when estimated from a finite calibration subset. Conformal prediction provides a framework for constructing sets with a target marginal coverage under exchangeability assumptions. Temporal evaluation may violate those assumptions. Moreover, high empirical coverage is not sufficient evidence of practical utility when prediction sets contain most or all possible classes.

Finally, retrospective incident reports are not equivalent to a timestamped initial-notification data feed. A field may describe a pre-existing asset or geographic attribute but still be populated, revised, or validated only after an incident. A model intended to assist at initial notification must use information demonstrably available at that time. This distinction is essential to avoid a temporal availability form of information leakage.

This study takes a deliberately limited position. It is an empirical audit of temporal generalization, class-imbalance/prior-correction trade-offs, calibration uncertainty, missingness drift, and conformal prediction-set limits in PHMSA GTGG incident data. It does not claim that the resulting model is ready for operational use. The contribution is the joint, temporally ordered examination of these failure modes using a locked feature view and a reproducible diagnostics artifact.

The study addresses four questions:

1. How much do eight-class CAUSE prevalence and raw READY-field missingness vary across temporally separated partitions?
2. How do unweighted, class-balanced, and prior-corrected model arms trade aggregate accuracy against minority-class discrimination and probability loss?
3. How sensitive are fitted temperatures and conformal outcomes to finite Validation calibration samples and alternative deterministic splits?
4. Do LAC and APS achieve useful coverage–efficiency behavior on later temporal partitions, including a preliminary 2026 slice?

## 2. Data, Provenance, and Operational Availability Boundary

### 2.1 PHMSA GTGG incident records

The source is the PHMSA Gas Transmission & Gathering incident archive, covering available records from 2010 through the partial 2026 reporting period. The locked source archive has SHA-256:

`68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`

This archive identity is recorded in the locked Layer 1 v4.9 source record, Layer 2 source-profile/I/O Guard records, ENV-01 evidence, G04 temporal descriptive re-audit, and the Governance Records Index. The Layer 3 diagnostics JSON does not contain this archive SHA as an internal field; the source identity is linked through those separate provenance records and the pinned-source workflow check.

The Owner-accepted computational Layer 3 diagnostics artifact (Artifact `15394815837`; internal status `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`) comprises 2,071 incident records and eight CAUSE categories. The canonical fixed mapping, taken directly from `config/class_index_map.json` and Governance Methodology Decisions Section 2.1 at the frozen repository revision, is:

| Internal class | Exact raw PHMSA `CAUSE` value |
|---|---|
| C01 | EQUIPMENT FAILURE |
| C02 | CORROSION FAILURE |
| C03 | MATERIAL FAILURE OF PIPE OR WELD |
| C04 | EXCAVATION DAMAGE |
| C05 | NATURAL FORCE DAMAGE |
| C06 | INCORRECT OPERATION |
| C07 | OTHER OUTSIDE FORCE DAMAGE |
| C08 | OTHER INCIDENT CAUSE |

The mapping is one-to-one and preserves the exact raw strings and fixed class order. CAUSE is the target. The five temporal partitions are retained as locked; Partial_2026 is not treated as a complete annual cohort and is not pooled with either test partition.
### 2.2 Temporal partitions and analysis roles

| Partition | Years | n | Role |
|---|---:|---:|---|
| Train | 2010–2017 | 985 | Model and encoder fitting |
| Validation | 2018–2020 | 377 | Disjoint probability and conformal calibration |
| Test_1 | 2021–2022 | 247 | Frozen temporal evaluation |
| Test_2 | 2023–2025 | 374 | Frozen temporal evaluation |
| Partial_2026 | Available 2026 records | 88 | Preliminary, unpooled reporting only |

Validation is split deterministically into 196 probability-calibration records and 181 conformal-calibration records. The roles are disjoint. The canonical split is fixed by the project seed/salt specification; 20 additional deterministic SHA-256 salts are used for split-sensitivity analysis. Neither test partition nor Partial_2026 contributes to model fitting, feature encoding, probability calibration, or conformal-quantile estimation.

The class counts, proportions, and temporal prevalence distances are reported in Table 1 of [the manuscript tables](manuscript_tables_v1.md). Figure 1 visualizes class prevalence and raw missingness drift.

### 2.3 Feature view and leakage boundary

The locked Layer 3 experiment uses 13 READY fields: \`MOP_PSIG\`, \`PIR_RADIUS\`, \`OFF_WATER_DEPTH\`, \`WATER_DEPTH\`, \`ONSHORE_STATE_ABBREVIATION\`, \`OFFSHORE_STATE_ABBREVIATION\`, \`OFFSHORE_COUNTY_NAME\`, \`FEDERAL\`, \`LOCATION_TYPE\`, \`CROSSING\`, \`PIPE_FACILITY_TYPE\`, \`CLASS_LOCATION_TYPE\`, and \`PRESSURE_RESTRICTION_IND\`. Deterministic \`*_IS_BLANK\` indicators accompany the corresponding fields. Encoding, imputation statistics, category vocabulary, and scaling are fitted on Train only.

The Layer 1/2 feature-governance boundary remains locked. Candidate-only, blocked, and conditional fields are not promoted into the primary view. Target-derived fields (including CAUSE details and root-cause categories), post-event outcomes, investigation conclusions, incident-stage fields, report identifiers and administrative dates, narratives, free text, and other prohibited leakage families remain excluded. The diagnostics consume the existing READY_FIELDS contract; they do not widen it. See [the operational feature-availability audit](../layer3_feature_availability_audit.md) and Supplementary Table 6.

Raw blank is defined as a missing value or a string whose stripped value is empty. The corrected raw-cell audit reconciles each READY field against the Layer 2 missingness sidecar. Nine fields have non-zero raw blanks; the total is 8,885 field-level blank cells, not 8,885 distinct incident records. Four READY fields have zero raw blanks in this extract. Field-specific rates and signed drift versus Train are shown in Table 2 and Figure 1b.

### 2.4 Initial-notification availability is not established

The intended operational prediction time considered in the availability audit is the operator's initial notification, before investigation, root-cause determination, or post-event engineering assessment. A field's appearance in a later PHMSA incident report does not demonstrate that the same value was present in the initial notification or retrievable from an operator system at that time.

Several READY fields have plausible pre-event asset, regulatory, or geographic referents. That semantic property is not evidence of actual notification-time availability. The project does not currently have timestamped operator-system extracts or original initial-notification snapshots proving field-by-field availability. None of the 13 READY fields is certified as notification-available. The experiment must therefore be interpreted as a retrospective proxy analysis under explicit availability assumptions, not as a validated initial-notification model. This boundary is central to interpretation.

## 3. Methodology

### 3.1 Model arms

Five model arms are evaluated under a common Train-only feature representation:

1. **Empirical prior:** a prevalence-based reference classifier.
2. **Unweighted multinomial logistic regression:** the unweighted probabilistic linear baseline.
3. **Class-balanced multinomial logistic regression:** a weighted fit intended to reduce majority-class dominance.
4. **Balanced logistic regression with prior correction:** the balanced model's probabilities adjusted using the Train class-prior weighting specified in the locked diagnostics.
5. **Nonlinear tree ensemble:** a nonlinear comparator.

The purpose is not to identify a universal winner. The arms represent competing approaches to class imbalance and probability estimation. They are compared on accuracy, balanced accuracy, macro-F1, log-loss, multiclass Brier score, and top-label expected calibration error (ECE). Results and 500-replicate bootstrap 95% confidence intervals are given in Table 3 and Figure 2.

### 3.2 Probability calibration

Temperature scaling is fitted using only the 196-record probability-calibration portion of Validation. The deterministic candidate grid is:

\`0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25, 1.50, 1.75, 2.00, 2.50, 3.00, 4.00\`.

The fitted temperature and percentile bootstrap 95% interval are reported for each model arm. The interval quantifies row-resampling instability on the fixed finite candidate grid; it is not a continuous-parameter confidence interval. Boundary-hit diagnostics are retained. Reliability diagrams use ten top-label confidence bins, displaying bin counts, mean confidence, and empirical accuracy. ECE is reported as a point estimate only: the Owner-accepted computational diagnostics artifact contains no bootstrap ECE confidence interval, and none is imputed. Table 5 and Figure 3 summarize calibration.

### 3.3 Conformal prediction

Conformal quantiles are estimated from the disjoint 181-record conformal-calibration subset. The two evaluated nonconformity constructions are least ambiguous class (LAC) and adaptive prediction set (APS), at nominal miscoverage levels α=0.01, 0.05, and 0.10. Test summaries include empirical marginal coverage, mean and median set size, singleton and empty-set rates, and class-conditional coverage by CAUSE category. Table 4 reports detailed results; Figure 4 displays coverage–efficiency.

At α=0.01, the finite-sample quantile is based on order statistic k=181 of 181 calibration scores, the maximum observed calibration score. Its nominal tail resolution is 1/(181+1), approximately 0.00549. The quantile is finite but sensitive to individual calibration observations. The standard conformal coverage interpretation relies on exchangeability; it is not a guarantee under the temporal distribution changes observed here.

### 3.4 Uncertainty and split sensitivity

Classification metric intervals use 500 deterministic stratified percentile bootstrap replicates, with seeds derived from the locked seed 42. Temperature uncertainty uses 500 bootstrap resamples of the probability-calibration subset. The split-sensitivity analysis repeats probability/conformal role assignment under 20 fixed deterministic SHA-256 salts while keeping the Train-fitted model state fixed. For each salt, it records fitted temperature, conformal quantiles, and Test_1/Test_2 coverage and mean set size. Table 5 reports mean, standard deviation, minimum, and maximum across the 20 salts.

Top-label ECE confidence intervals are unavailable in the Owner-accepted computational diagnostics artifact (internal status `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`) and are not reported. Partial_2026 is descriptive and unpooled; its sample size does not support treating it as a stable annual performance estimate.

## 4. Empirical Results

### 4.1 Temporal prevalence and missingness drift

CAUSE prevalence is not stationary across the temporal partitions. Relative to Train, Test_1 has total-variation distance 0.1679 and Jensen–Shannon divergence 0.0246 bits; Test_2 has 0.0794 and 0.0073 bits; Partial_2026 has 0.1767 and 0.0510 bits. Validation has 0.1166 and 0.0142 bits. The largest observed distance among evaluation slices is in Partial_2026, but this slice is preliminary and unpooled. Class-level composition is provided in Table 1.

Raw feature missingness also changes. Across the 13 READY fields, nine have non-zero raw blanks and together account for 8,885 field-level blank cells. Maximum absolute missingness-rate drift versus Train is 10.21 percentage points in Validation, 7.44 in Test_1, 8.82 in Test_2, and 13.77 in Partial_2026. These field-level patterns describe the retrospective MDM extract; they are not a notification-time availability assessment. Field-specific rates and signed changes are in Table 2; Figure 1 presents both forms of drift.

### 4.2 Classification and prior-correction sensitivity

No model arm dominates across all metrics. On Test_1, unweighted multinomial logistic regression has accuracy 0.498 (95% CI 0.472–0.526), balanced accuracy 0.169 (0.152–0.188), and macro-F1 0.142 (0.121–0.162). Class-balanced logistic regression lowers accuracy to 0.368 (0.312–0.417), while increasing balanced accuracy to 0.300 (0.249–0.344) and macro-F1 to 0.237 (0.193–0.270). Its log-loss is higher (1.802; 1.701–1.913) than the unweighted arm (1.544; 1.498–1.588).

Prior correction restores the balanced model's Test_1 accuracy to 0.498 (0.470–0.524), but balanced accuracy remains 0.169 and macro-F1 0.142; log-loss is 1.594 (1.560–1.627), worse than the unweighted logistic comparator. On Test_2, unweighted logistic and prior-corrected balanced logistic both have accuracy 0.401 to three decimals, while class-balanced logistic has lower accuracy (0.364) but higher balanced accuracy (0.312) and macro-F1 (0.251). The unweighted model has lower log-loss (1.642) than the corrected model (1.695) and balanced model (1.819). These comparisons illustrate the central trade-off: class balancing can improve minority-sensitive metrics while reducing aggregate accuracy and worsening probability loss; prior correction can recover aggregate accuracy without necessarily improving minority discrimination or log-loss.

The nonlinear tree ensemble does not dominate these comparators on the reported aggregate metrics. Full results, including multiclass Brier score, ECE point estimates, and 500-replicate confidence intervals, are in Table 3. Figure 2 visualizes accuracy, balanced accuracy, macro-F1, and log-loss intervals. No post hoc single-model winner is selected.

### 4.3 Calibration uncertainty

The fitted temperatures differ across model arms: empirical prior T=0.70 (95% bootstrap CI 0.60–0.90); unweighted logistic T=0.60 (0.50–0.70); class-balanced logistic T=0.20 (0.15–0.25); prior-corrected balanced logistic T=0.60 (0.50–0.70); and nonlinear tree ensemble T=0.25 (0.15–0.60). The intervals reflect finite-sample resampling variability over the expanded grid. They do not establish that a single scalar temperature resolves all calibration deficiencies.

The reliability diagrams show differences between mean top-label confidence and empirical accuracy across populated bins. ECE is presented only as a point estimate because its bootstrap interval is not available in the Owner-accepted computational diagnostics artifact (internal status `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`). Figure 3 pairs reliability curves with fitted temperatures and bootstrap intervals; Table 5 provides numerical calibration and split-sensitivity summaries.

### 4.4 Conformal coverage and set-size limitations

Conformal coverage must be interpreted together with set size and class-conditional behavior. At α=0.05, class-balanced logistic APS returns all eight classes for every Test_1 record, yielding mean set size 8.000 and no singleton predictions. Its LAC mean set size is 7.279, with 97.2% marginal coverage. For the same arm at α=0.10, APS still returns all eight classes, while LAC mean set size is 6.680 and marginal coverage 93.1%. These sets provide broad inclusion but little class-specific resolution.

The prior-corrected balanced arm also produces large sets. On Test_1, LAC coverage is 97.2% at α=0.05 with mean set size 6.437; at α=0.10, coverage is 88.3% with mean set size 5.121. On Test_2, the same arm's LAC coverage at α=0.05 is 95.2% with mean set size 6.447. Class-conditional results can be substantially worse than marginal coverage; for example, C08 has zero coverage in several Test_1/Test_2 model-method-alpha combinations despite apparently high marginal coverage.

At α=0.01, the maximum-order-statistic calibration threshold based on n=181 makes the procedure highly sensitive to individual calibration scores and often yields sets close to all eight classes. This is a finite-sample limitation, not evidence of superior operational safety. On Partial_2026, under-coverage is visible despite the same frozen calibration thresholds: for the prior-corrected balanced model, LAC coverage is 82.95% at α=0.05 and 76.14% at α=0.10; APS coverage is 88.64% and 84.09%, respectively. Given n=88 and temporal shift, these are descriptive warnings rather than stable estimates of long-run coverage. Full LAC/APS results are in Table 4 and Figure 4.

### 4.5 Validation split sensitivity

The 20-salt analysis demonstrates that calibration and conformal summaries should not be treated as deterministic properties of the model alone. Alternative deterministic splits change the composition of the probability- and conformal-calibration roles and can change fitted temperatures, conformal quantiles, empirical coverage, and mean set size. Table 5 reports the prespecified mean, standard deviation, minimum, and maximum across the 20 salts for each model arm, method, α, and test partition. These are sensitivity diagnostics, not additional independent test evaluations. They do not replace the canonical disjoint 196/181 split.

## 5. Discussion, Operational Limitations, and Future Work

### 5.1 Interpretation

Three findings are central. First, reported cause prevalence changes across temporal partitions. The magnitude is not uniform: Test_2 is closer to Train than Test_1, while the preliminary 2026 slice has the largest observed prevalence distance. Second, class imbalance creates an objective trade-off. Class balancing improves balanced accuracy and macro-F1 in the temporal tests but can reduce accuracy and worsen probability loss. Prior correction can recover aggregate accuracy without restoring minority-class gains or matching the unweighted model's log-loss. Third, conformal coverage does not automatically produce useful selective predictions. Large prediction sets, class-specific coverage failures, finite calibration samples, and Partial_2026 under-coverage all limit operational interpretation.

The study therefore does not select a universally superior model, assert guaranteed future coverage, or claim that high marginal coverage establishes utility. Accuracy, minority-class discrimination, proper probability scores, calibration, class-conditional coverage, and set size answer different questions and must be considered together.

### 5.2 Initial-notification availability and temporal leakage

The most important operational limitation is the absence of field-by-field evidence that the 13 READY fields were actually available at initial notification. Several fields have plausible pre-event asset or geographic meanings, but the PHMSA export may reflect later completion or correction. The availability audit specifies the evidence required: timestamped notification payloads or contemporaneous operator-system snapshots, source-system provenance, effective-time semantics, historical revisions, and reproducible asset/location joins.

Until those records are collected, the current feature view is a retrospective proxy. It must not be described as a model validated for initial-notification decision support. A future study should re-run the temporal evaluation using only values shown to have been accessible at the actual prediction time, and separately quantify unavailable-at-notification rates rather than treating later PHMSA blanks as equivalent.

### 5.3 Conformal limitations under temporal change

The conformal procedures are evaluated on later periods, but exchangeability is not established across the temporal boundary. Observed prevalence and missingness drift, together with Partial_2026 under-coverage, argue against presenting nominal levels as guaranteed future coverage. The n=181 calibration sample also makes α=0.01 depend on the maximum calibration order statistic. Larger, temporally representative calibration cohorts and prospective monitoring would be needed before any coverage claim could be considered operationally meaningful.

Even where marginal coverage is near nominal, set sizes often approach the full eight-class label space. This reduces the value of the prediction set as a triage aid. The current evidence does not support a claim of useful selective classification.

### 5.4 Calibration and uncertainty

Temperature estimates differ by model arm, and the 20-salt summaries show that calibration choices depend on the finite Validation split. The reported bootstrap intervals quantify a particular resampling design, not all sources of uncertainty, and the finite candidate grid limits interpretation to evaluated values. ECE is reported without a confidence interval because the artifact does not contain one. Future analysis could prespecify uncertainty estimation for calibration summaries, evaluate alternative calibration methods, and assess temporal robustness without reusing test data for tuning.

### 5.5 Explanation analysis and future work

MC7 SHAP/explanation-stability analysis is explicitly descoped from manuscript v1 under Governance Section 65. No SHAP stability result is claimed here. Explanation analysis may be reconsidered as future work after the predictive estimand, operational availability boundary, calibration, and temporal evaluation are strengthened.

Priority future work is to obtain timestamped initial-notification and operator-system evidence; repeat the analysis with only demonstrably available features; enlarge and temporally align calibration samples; evaluate prospective or rolling-origin monitoring under delayed labels; assess class-conditional coverage and set efficiency under distribution shift; and only then reconsider explanation stability and operational integration.

## 6. Reproducibility and Governance Statement

The Layer 3 diagnostics JSON is Owner-accepted as a **computational artifact identity** only: Artifact `15394815837`, JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`. Its internal status remains `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`. Owner acceptance here does not mean independent scientific or peer-reviewed approval, model acceptance, or operational sign-off. The artifact records successful computation and supplies the numerical evidence used in this retrospective manuscript.

The PHMSA source archive SHA-256 is `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`. This identity is linked to the locked Layer 1/2 source-identity records, including the Layer 1 v4.9 change record, the Layer 2 I/O Guard source profile, the ENV-01 evidence record, the G04 temporal descriptive re-audit, and the Governance Records Index (`PROJECT_RECORDS_INDEX_2026_11_27.md`). The source-identity workflow enforces the pinned archive digest before evaluation. This archive SHA is a source/provenance record; it is not represented as a field stored inside the Layer 3 diagnostics JSON. ENV-01 explicitly classifies the original local binary check as owner-provided evidence, while the repository governance and workflow records preserve the pinned identity and execution check.

Publication figures are generated only from the Owner-accepted computational diagnostics JSON, and the figure-generation workflow fails closed on a digest mismatch. Figure-generation code, tests, and workflow are version-controlled on frozen `main` under release tag `v1.0-retrospective-audit`; `feat/layer2-mdm-builder-v1` is the historical development branch, not the current publication location. The final figure workflow run is `46460560355`; its publication-figure artifact is `15399625027`, with ZIP SHA-256 `8d02da583df2db21fc7c8c1846c40201a79ea525ce48a230d2843f2e03109093`. [The workflow run](https://github.com/sadtor/TP-Cause/actions/runs/46460560355) and [figure artifact](https://github.com/sadtor/TP-Cause/actions/runs/46460560355/artifacts/15399625027) identify the reproducible figure package.

The locked Layer 1/2 feature-governance contract remains unchanged. Layer 3 diagnostics and manuscript work do not modify Layer 1/2 modules or `layer3_baseline.py`. Governance Section 65 corrects the earlier erroneous zero-blank statement, records the nine non-zero READY fields and 8,885 blank cells, documents the expanded temperature grid, confirms the corrected diagnostics artifact identity, and retains the MC7 SHAP descope. Governance Section 67 records the final merge and project freeze.

The final project merge was completed through PR [#2](https://github.com/sadtor/TP-Cause/pull/2), using merge commit `6b9c914b3e49410a4ab353c8a086bb6203678fcb`. Governance Section 67 is recorded on frozen `main` at HEAD `3f0ae550de04fb905252e8eaac692c8290d63edb`. Release tag `v1.0-retrospective-audit` is a **lightweight tag** pointing to that exact commit. The earlier pre-merge statement in Section 66 that `main` remained at the pre-merge base `534177f7f52895523743399eea30b40f403ad426` is historical and is superseded by Section 67.

The analysis remains retrospective and is not approved for operational deployment. None of the 13 READY fields is empirically certified as available at initial notification. The diagnostics artifact remains pending scientific review; this manuscript makes no claim of independent peer-reviewed approval or operational authorization.
---

## Tables and Figures

The numerical tables are maintained in [manuscript_tables_v1.md](manuscript_tables_v1.md): Table 1 (class prevalence), Table 2 (raw missingness), Table 3 (model/prior sensitivity), Table 4 (conformal performance), Table 5 (calibration and 20-salt sensitivity), and Supplementary Table 6 (operational availability and leakage boundary).

![Figure 1. Temporal prevalence and raw feature-missingness drift](figures/fig1_temporal_drift.png)

![Figure 2. Model and prior-correction sensitivity (500-bootstrap 95% CIs)](figures/fig2_model_prior_sensitivity.png)

![Figure 3. Top-label reliability and temperature uncertainty](figures/fig3_reliability_calibration.png)

![Figure 4. Conformal coverage-efficiency trade-off](figures/fig4_conformal_coverage_efficiency.png)

## Data and Code Availability

The PHMSA archive is publicly available from the [PHMSA Pipeline Incident Data portal](https://www.phmsa.dot.gov/data-and-statistics/pipeline/distribution-transmission-gathering-lng-and-liquid-accident-and-incident-data). The TP-Cause repository is [sadtor/TP-Cause](https://github.com/sadtor/TP-Cause); this manuscript revision is on branch `docs/manuscript-ress-v1`, based on frozen `main` commit `3f0ae550de04fb905252e8eaac692c8290d63edb` and release tag `v1.0-retrospective-audit` (lightweight tag). The PHMSA source archive SHA-256 is `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`, linked to the locked Layer 1/2 source-identity records, ENV-01, G04 and the Governance Records Index; it is not a field in the Layer 3 diagnostics JSON. The Owner-accepted computational diagnostics artifact is [Artifact 15394815837](https://github.com/sadtor/TP-Cause/actions/runs/46451416486/artifacts/15394815837) (JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`; internal status `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`). Publication figures were generated in [workflow run 46460560355](https://github.com/sadtor/TP-Cause/actions/runs/46460560355) and are preserved in [Figure Artifact 15399625027](https://github.com/sadtor/TP-Cause/actions/runs/46460560355/artifacts/15399625027), ZIP SHA-256 `8d02da583df2db21fc7c8c1846c40201a79ea525ce48a230d2843f2e03109093`.
