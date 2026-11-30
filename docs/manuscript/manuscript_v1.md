# Temporal Generalization, Prior-Correction Trade-offs, and Conformal Prediction Limits in PHMSA Gas Transmission and Gathering Incident Cause Classification: A Retrospective Empirical Audit

**Author:** Sadegh Torfi (corresponding author)  
**Email:** storfi@gmail.com  
**Affiliation:** National Iranian Gas Company

## Abstract

This retrospective audit evaluated eight-category CAUSE classification in 2,071 PHMSA Gas Transmission and Gathering (GTGG) incidents reported from 2010 through the available portion of 2026, using five chronological partitions. Relative to Train, class-prevalence total-variation distance was 0.1679, 0.0794 and 0.1767 in Test_1, Test_2 and Partial_2026; nine of 13 READY fields contained raw blanks (8,885 cells), with maximum absolute missingness-rate drift reaching 13.77 percentage points. On Test_1, unweighted logistic regression achieved 0.498 accuracy and 1.544 log-loss; class-balanced logistic regression reduced accuracy to 0.368 and increased log-loss to 1.802, while improving balanced accuracy (0.300) and macro-F1 (0.237). Train-prevalence prior reweighting restored accuracy to 0.498 but not minority-class discrimination, and its log-loss (1.594) remained higher than the unweighted arm. Conformal sets were often six to eight classes; class-balanced APS returned all eight classes at nominal α=0.05 on Test_1. In preliminary Partial_2026 (n=88), prior-corrected LAC coverage was 82.95% at α=0.05. These findings are retrospective: none of the 13 READY fields is verified as available at initial notification, so operational deployment readiness is not established.

**Keywords:** gas transmission pipelines; incident cause classification; temporal distribution shift; class imbalance; probability calibration; conformal prediction; pipeline integrity management.

---

## Nomenclature and Abbreviations

| Term | Definition |
|---|---|
| APS | Adaptive prediction sets; the cumulative-probability nonconformity construction used here. |
| CAUSE | PHMSA incident-cause target field, mapped to the fixed eight-class label set. |
| CI | Confidence interval. |
| ECE | Expected calibration error; here, the ten-bin top-label estimate. |
| GTGG | Gas Transmission & Gathering. |
| JSD | Jensen–Shannon divergence; reported with base-2 logarithms (bits). |
| LAC | Least ambiguous class nonconformity score and associated prediction-set method. |
| MDM | Model Design Matrix, the project’s Layer 2 model-feature design contract. |
| NLL | Negative log-likelihood. |
| PHMSA | Pipeline and Hazardous Materials Safety Administration (United States). |
| PIM | Pipeline integrity management. |
| READY | Project-defined field-readiness status for the locked feature view; not evidence of initial-notification availability. |
| SHA-256 | Secure Hash Algorithm with a 256-bit digest. |
| TVD | Total-variation distance. |

**Mathematical symbols.** \(c,j\in\{1,\ldots,8\}\) index cause classes; \(i\) indexes records; \(n\) is the number of evaluation records; \(n_c\) and \(n_{\mathrm{Train}}\) are the Train count for class \(c\) and total Train count; \(\pi_c=n_c/n_{\mathrm{Train}}\) is the Train class prevalence; \(w_c=1/(8\pi_c)\) is the class-balanced training weight. \(\mathbf p^{\mathrm{bal}}(x)\) and \(\mathbf p^{\mathrm{pc}}(x)\) are balanced-model and prior-reweighted probability vectors; \(\mathbf p_i\) is a record's class-probability vector; \(p_{ic}\) is its probability for class \(c\); \(\tilde p_{ic}\) and \(\tilde p_c(x)\) are temperature-scaled probabilities. \(T\) is the temperature, \(\mathcal T\) its finite candidate grid, \(\widehat T\) the selected grid value, and \(z_{ic}=\log(\max(10^{-15},p_{ic}))\) the clipped log probability. \(y_i\) is the true class; \(\mathbb 1\{\cdot\}\) is the indicator function; \(\operatorname{BS}\) is the multiclass Brier score. For top-label ECE, \(\hat c_i\) is the predicted class, \(s_i\) the top-label confidence, \(a_i\) its correctness indicator, \(b_i\) its bin index, \(B\) the number of bins, \(I_b\) the records in bin \(b\), and \(\bar s_b,\bar a_b\) the bin mean confidence and accuracy. \(s_i^{\mathrm{LAC}}\) and \(s_i^{\mathrm{APS}}\) are the LAC and APS nonconformity scores; \(r_i(y_i)\) is the rank of the true class in descending-probability order. \(\alpha\) is the nominal miscoverage level; \(n_{\mathrm{cal}}\) is the conformal-calibration sample size; \(k=\lceil(n_{\mathrm{cal}}+1)(1-\alpha)\rceil\) is the conformal order-statistic index; \(s_{(k)}\) is the \(k\)-th ordered calibration score; \(\widehat q_{1-\alpha}\) is the resulting threshold; and \(\Gamma_{\mathrm{LAC}}(x)\) and \(\Gamma_{\mathrm{APS}}(x)\) denote the LAC and APS prediction sets. For prevalence comparison, \(\mathbf p,\mathbf q\) are class-prevalence vectors, \(\mathbf m=(\mathbf p+\mathbf q)/2\), and \(D_{\mathrm{KL},2}\) is base-2 Kullback–Leibler divergence. For raw missingness, \(r_j^{(t)}\) is the blank rate for field \(j\) in partition \(t\), and \(\Delta_j^{(t)}\) is its difference from Train. The symbols \(\lceil\cdot\rceil\), \(\lfloor\cdot\rfloor\), \(\arg\max\), and \(\arg\min\) denote ceiling, floor, maximizer, and minimizer, respectively.

------

## 1. Introduction

Natural-gas transmission and gathering pipelines are safety-critical lifeline assets. Incident-cause information is used retrospectively to understand threats, support pipeline integrity management (PIM), prioritize threat assessment and inspection, and inform regulatory safety oversight. PHMSA incident studies have examined causal factors, consequences, failure likelihood, and machine-learning classification using historical pipeline records [@manan2021failure; @xiao2023factors; @xiao2024dynamic; @xiao2024corroded; @xiao2025predictive]. Recent work includes supervised cause classification from PHMSA records and ensemble prediction of transmission-pipeline failure causes, while other studies focus on time-varying risk estimation and risk-informed integrity planning. These studies establish the engineering relevance of incident data, but their estimands and evaluation designs differ: cause classification, failure-risk estimation, and consequence analysis are not interchangeable tasks.

For PHMSA-based machine learning, a reported holdout accuracy is not by itself evidence of temporal transportability. For example, a prior natural-gas pipeline classification study used PHMSA incidents and a holdout evaluation, while subsequent transmission-pipeline studies have applied ensemble learning, interpolation, and other predictive approaches [@manan2021failure; @xiao2025predictive]. The published descriptions of these studies do not establish the same locked chronological train/validation/test protocol used here, nor do they jointly report leakage-boundary auditing, calibration uncertainty, and conformal set efficiency on later time periods. This is a limitation of the evidence documented in those studies, not a claim that their implementations necessarily contain leakage. Temporal dependence and concept drift are well-established concerns in non-stationary learning, and dataset shift can arise through changes in covariates, class priors, or the conditional relationship between predictors and outcomes [@gama2014drift; @webb2016drift; @moreno2012shift]. Label-shift methods, including black-box shift estimation, rely on assumptions that must be distinguished from simple reweighting of a class-balanced classifier [@lipton2018labelshift].

A second methodological issue is the interaction between class imbalance and probability quality. Inverse-frequency weighting can change the decision boundary and improve minority-sensitive metrics, but the resulting scores need not retain the natural training prevalence as their implicit prior. Prior-probability adjustment is a separate operation, and its direction and assumptions matter [@he2009imbalance; @buda2018imbalance; @cui2019classbalanced; @saerens2002prior; @menon2021logit]. A defensible reliability audit therefore compares accuracy with balanced accuracy, macro-F1, proper probability scores, and calibration diagnostics rather than selecting a model from accuracy alone. Log-loss and the Brier score are proper scoring rules, but neither should be mistaken for a pure calibration statistic; reliability, discrimination/resolution, and sharpness are related but distinct properties [@gneiting2007proper; @gneiting2007sharpness; @brocker2009decomposition]. Temperature scaling is a widely used post-hoc method, while calibration evaluation itself depends on the calibration notion, sample size, and binning design [@guo2017calibration; @silvafilho2023calibration; @huang2020calibration].

A third issue is whether uncertainty sets are both statistically defensible and useful to engineers. Split conformal prediction provides finite-sample marginal coverage under exchangeability, but marginal coverage does not guarantee class-conditional protection, and exact distribution-free conditional coverage is generally impossible without additional structure [@shafer2008conformal; @sadinle2019leastambiguous; @barber2021conditional; @fontana2023conformal; @angelopoulos2023conformal]. Adaptive prediction sets and class-conditional approaches address aspects of efficiency or subgroup protection, while non-exchangeability and temporal shift require separate analysis rather than automatic transfer of the standard guarantee [@vovk2019predictive; @ding2023classconditional; @gibbs2025conditional]. In a pipeline safety context, a set containing six to eight of the eight PHMSA cause categories may be statistically inclusive but offer little practical discrimination for incident screening or threat-specific follow-up.

Missingness is another temporal signal, not merely a preprocessing nuisance. A changing pattern of blank asset, location, or operating fields can reflect changes in reporting completeness, extraction, or the composition of incidents; it may also alter the information available to a model even when the nominal feature list is unchanged. The distinction between covariate drift, prior shift, concept drift, and missingness shift is therefore important when interpreting a temporal audit [@moreno2012shift; @gama2014drift; @webb2016drift; @zhou2023missingness]. In addition, later report completeness must not be conflated with the information available to an operator at initial notification.

This study addresses these issues through a retrospective, temporally ordered audit of eight-category PHMSA Gas Transmission & Gathering (GTGG) CAUSE classification. Its contribution is not a new operational classifier or a claim of superior failure prediction. It is the joint empirical evaluation of (i) class-prevalence and raw-field-missingness drift, (ii) the trade-off between unweighted and class-balanced learning and the exact prior correction implemented in the locked code, (iii) finite-sample temperature and calibration uncertainty, and (iv) LAC/APS conformal coverage together with class-conditional coverage and set size. The analysis uses a frozen feature view, strict temporal partitions, and immutable computational provenance. It does not certify any feature as available at initial notification and does not authorize deployment.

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

In the class-balanced logistic arm, the training loss uses the inverse-frequency sample weight \(w_c=n_{\mathrm{Train}}/(8n_c)=1/(8\pi_c)\), where \(n_c\) is the Train count for class \(c\), \(n_{\mathrm{Train}}=985\), and \(\pi_c=n_c/n_{\mathrm{Train}}\). The subsequent code-level prior correction is applied to the balanced model's probability vector \(\mathbf{p}^{\mathrm{bal}}(x)\) before temperature scaling:
\[
p^{\mathrm{pc}}_c(x)
=\frac{p^{\mathrm{bal}}_c(x)/w_c}
{\sum_{j=1}^{8}p^{\mathrm{bal}}_j(x)/w_j}
=\frac{p^{\mathrm{bal}}_c(x)\,\pi_c}
{\sum_{j=1}^{8}p^{\mathrm{bal}}_j(x)\,\pi_j}
=\operatorname{softmax}_c\!\left(\log p^{\mathrm{bal}}(x)+\log\boldsymbol{\pi}\right).
\]
This is the exact implementation in _prior_correct, with normalization after division by the class weights. It multiplies by the empirical Train class prevalence; it does **not** estimate a new test-period prior, use unlabeled target data, or implement the iterative EM correction of Saerens et al. or black-box shift estimation of Lipton et al. [@saerens2002prior; @lipton2018labelshift]. The term “prior-corrected” in this manuscript refers only to this locked computational arm.

### 3.2 Probability calibration

Temperature scaling is fitted using only the 196-record probability-calibration portion of Validation. The deterministic candidate grid is:

\`0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.25, 1.50, 1.75, 2.00, 2.50, 3.00, 4.00\`.

The fitted temperature and percentile bootstrap 95% interval are reported for each model arm. The interval quantifies row-resampling instability on the fixed finite candidate grid; it is not a continuous-parameter confidence interval. Boundary-hit diagnostics are retained. Reliability diagrams use ten top-label confidence bins, displaying bin counts, mean confidence, and empirical accuracy. ECE is reported as a point estimate only: the Owner-accepted computational diagnostics artifact contains no bootstrap ECE confidence interval, and none is imputed. Table 5 and Figure 3 summarize calibration.

For each probability vector \(\mathbf{p}_i\), the implementation first forms \(z_{ic}=\log(\max(10^{-15},p_{ic}))\), then applies \(p_{ic}(T)=\operatorname{softmax}_c(z_i/T)\). The selected temperature is the grid minimizer of negative log-likelihood on the disjoint probability-calibration subset:
\[
\widehat T
=\underset{T\in\mathcal{T}}{\arg\min}\;
\left[-\frac{1}{196}\sum_{i=1}^{196}
\log p_{i,y_i}(T)\right],
\]
where \(\mathcal{T}\) is the exact 22-value grid listed above, from 0.10 to 4.00. This is a finite-grid search, not continuous optimization; ties are resolved by the first grid value encountered under the implementation's strict improvement tolerance.

For \(n\) evaluation records and eight classes, the reported multiclass Brier score is
\[
\operatorname{BS}=\frac{1}{n}\sum_{i=1}^{n}\sum_{c=1}^{8}
\left(p_{ic}-\mathbb{1}\{y_i=c\}\right)^2.
\]
The top-label ECE uses \(B=10\) equal-width confidence bins. Let \(\hat c_i=\arg\max_c p_{ic}\), \(s_i=p_{i\hat c_i}\), and \(a_i=\mathbb{1}\{\hat c_i=y_i\}\); assign each record to \(b_i=\min(9,\lfloor 10s_i\rfloor)\). For bin \(b\), let \(I_b=\{i:b_i=b\}\), \(\bar s_b=|I_b|^{-1}\sum_{i\in I_b}s_i\), and \(\bar a_b=|I_b|^{-1}\sum_{i\in I_b}a_i\). Then
\[
\operatorname{ECE}_{\mathrm{top}}=
\sum_{b:|I_b|>0}\frac{|I_b|}{n}
\left|\bar a_b-\bar s_b\right|.
\]
This is a top-label, fixed-bin estimate, not a classwise or full-vector calibration metric. ECE remains a point estimate only: no ECE bootstrap interval is present in the diagnostics artifact.

### 3.3 Conformal prediction

Conformal quantiles are estimated from the disjoint 181-record conformal-calibration subset. The two evaluated nonconformity constructions are least ambiguous class (LAC) and adaptive prediction set (APS), at nominal miscoverage levels α=0.01, 0.05, and 0.10. Test summaries include empirical marginal coverage, mean and median set size, singleton and empty-set rates, and class-conditional coverage by CAUSE category. Table 4 reports detailed results; Figure 4 displays coverage–efficiency.

Let \(\tilde p_{ic}\) denote the temperature-scaled probability for calibration record \(i\). The LAC nonconformity score is
\[
s_i^{\mathrm{LAC}}=1-\tilde p_{i,y_i},
\qquad
\Gamma_{\mathrm{LAC}}(x)=
\{c:1-\tilde p_c(x)\leq\widehat q_{1-\alpha}\}.
\]
For APS, classes are ordered by descending probability, with exact ties resolved by ascending locked class index. If \(r_i(y_i)\) is the position of the true class in this order, the deterministic APS score is the cumulative probability through the true class:
\[
s_i^{\mathrm{APS}}=
\sum_{j=1}^{r_i(y_i)}\tilde p_{i,(j)}.
\]
The APS prediction set includes the highest-ranked classes up to and including the class that first makes the cumulative sum reach the threshold \(\widehat q_{1-\alpha}\); it is non-randomized.

For either score, with sorted conformal-calibration scores \(s_{(1)}\leq\cdots\leq s_{(181)}\), the implementation uses
\[
k=\left\lceil(n_{\mathrm{cal}}+1)(1-\alpha)\right\rceil,
\qquad
\widehat q_{1-\alpha}=
\begin{cases}
s_{(k)},& k\leq n_{\mathrm{cal}},\\
+\infty,& k>n_{\mathrm{cal}}.
\end{cases}
\]
Here \(n_{\mathrm{cal}}=181\). In particular, at \(\alpha=0.01\), \(k=\lceil182\times0.99\rceil=\lceil180.18\rceil=181\), so the threshold is the maximum of all 181 calibration scores. At \(\alpha=0.05\), \(k=173\); at \(\alpha=0.10\), \(k=164\). The finite-sample marginal coverage statement is conditional on exchangeability of calibration and future examples. The temporally separated test partitions are not assumed exchangeable with Validation, so these nominal levels are not asserted as temporal guarantees.

At α=0.01, the finite-sample quantile is based on order statistic k=181 of 181 calibration scores, the maximum observed calibration score. Its nominal tail resolution is 1/(181+1), approximately 0.00549. The quantile is finite but sensitive to individual calibration observations. The standard conformal coverage interpretation relies on exchangeability; it is not a guarantee under the temporal distribution changes observed here.

### 3.4 Uncertainty and split sensitivity

Classification metric intervals use 500 deterministic stratified percentile bootstrap replicates, with seeds derived from the locked seed 42. Temperature uncertainty uses 500 bootstrap resamples of the probability-calibration subset. The split-sensitivity analysis repeats probability/conformal role assignment under 20 fixed deterministic SHA-256 salts while keeping the Train-fitted model state fixed. For each salt, it records fitted temperature, conformal quantiles, and Test_1/Test_2 coverage and mean set size. Table 5 reports mean, standard deviation, minimum, and maximum across the 20 salts.

Top-label ECE confidence intervals are unavailable in the Owner-accepted computational diagnostics artifact (internal status `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`) and are not reported. Partial_2026 is descriptive and unpooled; its sample size does not support treating it as a stable annual performance estimate.

## 4. Empirical Results

### 4.1 Temporal prevalence and missingness drift

CAUSE prevalence is not stationary across the temporal partitions. Relative to Train, Test_1 has total-variation distance 0.1679 and Jensen–Shannon divergence 0.0246 bits; Test_2 has 0.0794 and 0.0073 bits; Partial_2026 has 0.1767 and 0.0510 bits. Validation has 0.1166 and 0.0142 bits. The largest observed distance among evaluation slices is in Partial_2026, but this slice is preliminary and unpooled. Class-level composition is provided in Table 1.

For two eight-class empirical prevalence vectors, \(\mathbf{p}^{(\mathrm{Train})}\) and \(\mathbf{p}^{(t)}\), the diagnostics calculate total-variation distance and base-2 Jensen–Shannon divergence as
\[
\operatorname{TVD}(\mathbf{p},\mathbf{q})=\frac{1}{2}\sum_{c=1}^{8}|p_c-q_c|,
\qquad
\operatorname{JSD}_2(\mathbf{p},\mathbf{q})
=\frac{1}{2}D_{\mathrm{KL},2}(\mathbf{p}\|\mathbf{m})
+\frac{1}{2}D_{\mathrm{KL},2}(\mathbf{q}\|\mathbf{m}),
\]
where \(\mathbf{m}=(\mathbf{p}+\mathbf{q})/2\) and
\(D_{\mathrm{KL},2}(\mathbf{p}\|\mathbf{m})=\sum_{c:p_c>0}p_c\log_2(p_c/m_c)\), with zero-probability terms defined as zero. Thus JSD is expressed in bits. For each READY field \(j\), the raw missingness drift is the partition-specific blank-rate difference \(\Delta_j^{(t)}=r_j^{(t)}-r_j^{(\mathrm{Train})}\); the reported maximum absolute drift is \(\max_j|\Delta_j^{(t)}|\).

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

### 5.1 Interpretation for pipeline reliability and safety engineering

Three findings matter for pipeline reliability engineering. First, cause prevalence and raw READY-field missingness are not temporally stable in the analyzed extract. A PIM organization that uses incident histories for threat prioritization should therefore monitor both the cause mix and the completeness profile of the underlying records; a static class prior or an apparently stable feature schema can conceal a changing evidence base. The observed shifts are descriptive indicators, not proof of a particular physical degradation mechanism or of a causal change in pipeline risk.

Second, class balancing improves minority-sensitive metrics in this retrospective experiment but reduces aggregate accuracy and worsens log-loss; the implemented Train-prior adjustment restores aggregate accuracy without restoring the minority-class gains. The class-conditional results are especially consequential: C08, **OTHER INCIDENT CAUSE**, has zero empirical coverage in several Test_1/Test_2 model–method–alpha combinations, even where marginal coverage appears high. This is a direct warning against treating aggregate coverage or accuracy as adequate evidence for every physical cause category. Similar concerns apply to less frequent but engineering-significant classes such as C03, **MATERIAL FAILURE OF PIPE OR WELD**, whose low frequency does not make the consequences of missed recognition negligible.

Third, conformal sets often contain six to eight of the eight PHMSA cause categories, and class-balanced APS returns all eight classes for every Test_1 case at α=0.05 and α=0.10. Such a set can communicate uncertainty but does not provide fine-grained threat discrimination for regulatory incident screening, PIM prioritization, or cause-specific safety governance. A broad set should not be converted into a confident maintenance, inspection, or enforcement action without independent engineering evidence and a separately validated decision protocol.

These findings are consistent with the distinction in pipeline engineering between incident learning, failure-likelihood estimation, consequence analysis, and risk-informed integrity decisions [@xiao2023factors; @xiao2024dynamic; @xiao2024corroded; @xiao2025predictive; @liu2026interpretable]. This study contributes an audit of whether an eight-class statistical cause classifier can retain useful temporal discrimination and uncertainty information—not a validated PIM risk model.

### 5.2 Initial-notification availability and temporal leakage

The most important operational limitation is the absence of field-by-field evidence that the 13 READY fields were actually available at initial notification. Several fields have plausible pre-event asset or geographic meanings, but the PHMSA export may reflect later completion or correction. The availability audit specifies the evidence required: timestamped notification payloads or contemporaneous operator-system snapshots, source-system provenance, effective-time semantics, historical revisions, and reproducible asset/location joins.

Until those records are collected, the current feature view is a retrospective proxy. It must not be described as a model validated for initial-notification decision support. A future study should re-run the temporal evaluation using only values shown to have been accessible at the actual prediction time, and separately quantify unavailable-at-notification rates rather than treating later PHMSA blanks as equivalent.

### 5.3 Conformal limitations under temporal change

The split-conformal construction uses a disjoint 181-record calibration sample and the standard finite-sample order statistic. Its conventional marginal-coverage interpretation depends on exchangeability. The observed temporal prevalence and missingness changes, and the empirical under-coverage in Partial_2026, do not support treating the nominal α values as guaranteed future coverage. Recent work studies non-exchangeable conformal inference, covariate shift, and conditional coverage, but those methods require their own assumptions and procedures; they do not retroactively validate the present unweighted split-conformal thresholds [@vovk2019predictive; @barber2021conditional; @gibbs2025conditional].

Class-conditional coverage is a separate safety concern. A high marginal coverage can coexist with poor or zero coverage for a particular failure-cause class, as seen for C08 (**OTHER INCIDENT CAUSE**) in several test combinations. Label-conditional or class-conditional conformal approaches are relevant research directions, but finite per-class sample sizes can make their thresholds unstable or their sets inefficient [@sadinle2019leastambiguous; @ding2023classconditional]. The present results should therefore be read as a diagnostic of coverage disparities and set efficiency, not as evidence that the system protects every failure mechanism.

Even where marginal coverage is near nominal, sets often approach the full eight-class label space. This limits their value as a selective-classification or incident-triage aid. In pipeline integrity and regulatory settings, an inclusive but non-discriminating set may support a request for further investigation, but it cannot independently justify threat-specific inspection, repair, or enforcement. The present feature view also lacks verified initial-notification availability; no operational workflow should be inferred from these retrospective results.

### 5.4 Calibration and uncertainty

Temperature estimates differ by model arm, and the 20-salt summaries show that calibration choices depend on the finite Validation split. The reported bootstrap intervals quantify a particular resampling design, not all sources of uncertainty, and the finite candidate grid limits interpretation to evaluated values. ECE is reported without a confidence interval because the artifact does not contain one. Future analysis could prespecify uncertainty estimation for calibration summaries, evaluate alternative calibration methods, and assess temporal robustness without reusing test data for tuning.

### 5.5 Explanation analysis and future work

MC7 SHAP/explanation-stability analysis is explicitly descoped from manuscript v1 under Governance Section 65. No SHAP stability result is claimed here. Explanation analysis may be reconsidered as future work after the predictive estimand, operational availability boundary, calibration, and temporal evaluation are strengthened.

Priority future work is to obtain timestamped initial-notification and operator-system evidence; repeat the analysis with only demonstrably available features; enlarge and temporally align calibration samples; evaluate prospective or rolling-origin monitoring under delayed labels; assess class-conditional coverage and set efficiency under distribution shift; and only then reconsider explanation stability and operational integration.

## 6. Conclusions

This retrospective audit empirically established that the eight-class PHMSA GTGG incident-cause distribution and raw missingness of the locked READY feature view varied across the five chronological partitions. Nine of 13 READY fields contained raw blanks, and the maximum absolute field-level missingness-rate drift reached 13.77 percentage points in Partial_2026. On the later test partitions, class balancing improved minority-sensitive metrics at the cost of aggregate accuracy and probability loss; the implemented Train-prevalence prior reweighting restored aggregate accuracy in the reported Test_1 comparison but did not restore minority-class discrimination or the unweighted model’s log-loss. Conformal prediction sets were frequently broad, and the preliminary Partial_2026 results included under-coverage.

The audit does not establish reliable class-conditional protection, temporal conformal guarantees, or initial-notification feature availability. ECE is reported only as a point estimate because bootstrap ECE confidence intervals are absent from the accepted diagnostics artifact. MC7/SHAP explanation-stability analysis was descoped and no SHAP stability finding is claimed. Partial_2026 is a small, preliminary, unpooled slice; its results are descriptive rather than stable annual estimates.

For pipeline integrity management and safety/risk governance, these results support monitoring both cause prevalence and data completeness, and evaluating aggregate and class-specific performance together. High marginal coverage must not be interpreted as useful cause discrimination when sets include most or all eight categories; neither classifier outputs nor broad conformal sets independently justify inspection, repair, enforcement, or other safety-critical actions.

Most importantly, none of the 13 READY fields has been empirically verified as available in the operator’s information system at initial notification. The study uses retrospective PHMSA report data and does not possess the timestamped notification payloads or contemporaneous operator-system snapshots needed to establish that boundary. Accordingly, the evidence does not establish initial-notification operational deployment readiness or authorize operational use.

## CRediT authorship contribution statement

Sadegh Torfi: Conceptualization, Methodology, Software, Validation, Formal analysis, Data curation, Investigation, Visualization, Writing – original draft, and Writing – review & editing.

## Declaration of competing interest

The author declares that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

The analyses, interpretations, and conclusions are solely those of the author in an independent research capacity and do not necessarily reflect the official views, policies, or operational practices of the National Iranian Gas Company.

## Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

## 7. Reproducibility and Governance Statement

The Layer 3 diagnostics JSON is Owner-accepted as a **computational artifact identity** only: Artifact `15394815837`, JSON SHA-256 `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`. Its internal status remains `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`. Owner acceptance here does not mean independent scientific or peer-reviewed approval, model acceptance, or operational sign-off. The artifact records successful computation and supplies the numerical evidence used in this retrospective manuscript.

The software and research repository are also archived as Zenodo release `v1.0.0` under the MIT License. The version-specific DOI is [10.5281/zenodo.24693160](https://doi.org/10.5281/zenodo.24693160), and the Concept DOI covering all versions is [10.5281/zenodo.24693159](https://doi.org/10.5281/zenodo.24693159) [@tp_cause_zenodo_2026]. This Zenodo archive is a citable software release; it does not change the scientific evidence identity of the diagnostics artifact.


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

## Declaration of Generative AI and AI-Assisted Technologies in the Writing Process

During the preparation of this work, the author used generative AI tools (ChatGPT and Gemini) in order to improve readability and language, assist with manuscript structuring, and support software code review and workflow scripting. All data processing, statistical modeling, diagnostic computations, and publication figures were executed deterministically via version-controlled Python scripts and verified through automated tests and cryptographic hash checks. After using these tools, the author reviewed, verified, and edited the content as needed and takes full responsibility for the content of the published article.

## Data and Code Availability

The underlying PHMSA Gas Transmission & Gathering (GTGG) incident data are publicly accessible from the [PHMSA Pipeline Incident Data portal](https://www.phmsa.dot.gov/data-and-statistics/pipeline/distribution-transmission-gathering-lng-and-liquid-accident-and-incident-data); raw PHMSA data are not redistributed in the TP-Cause repository. The exact locked source archive SHA-256 is `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782`. Researchers can obtain the public source archive from PHMSA, verify its digest, and use the repository's locked MDM/feature-governance specifications and version-controlled deterministic analysis pipeline to reconstruct the reported feature view and analyses, subject to the source snapshot and reconstruction requirements documented in the project records.

The scientific/code audit baseline is the frozen `main` commit `3f0ae550de04fb905252e8eaac692c8290d63edb`, identified by tag `v1.0-retrospective-audit`. The separate Zenodo archival release is `v1.0.0` (MIT License), archived at the version-specific DOI [10.5281/zenodo.24693160](https://doi.org/10.5281/zenodo.24693160); the Concept DOI for all versions is [10.5281/zenodo.24693159](https://doi.org/10.5281/zenodo.24693159) [@tp_cause_zenodo_2026]. The Zenodo `v1.0.0` snapshot includes the subsequent `CITATION.cff`, MIT `LICENSE`, and documentation/publication-metadata updates. Those archival-preparation changes did not modify scientific code, source data, tests, computational outputs, or the accepted numerical results. The frozen audit commit and the Zenodo archival release therefore serve different provenance roles and must not be conflated.

The code, specifications, governance records, and reproducibility workflows are available in the [TP-Cause GitHub repository](https://github.com/sadtor/TP-Cause). The project merge was completed by PR [#2](https://github.com/sadtor/TP-Cause/pull/2), merge commit `6b9c914b3e49410a4ab353c8a086bb6203678fcb`. The present manuscript is developed separately on `docs/manuscript-ress-v1`; it does not alter the frozen scientific/code audit baseline.

The Owner-accepted computational diagnostics are preserved as [Diagnostics Artifact 15394815837](https://github.com/sadtor/TP-Cause/actions/runs/46451416486/artifacts/15394815837), generated by [Workflow Run 46451416486](https://github.com/sadtor/TP-Cause/actions/runs/46451416486). The diagnostics JSON SHA-256 is `613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d`; its internal status remains `DIAGNOSTICS_PENDING_SCIENTIFIC_REVIEW`. The publication figures are preserved as [Publication Figure Artifact 15399625027](https://github.com/sadtor/TP-Cause/actions/runs/46460560355/artifacts/15399625027), generated by [Workflow Run 46460560355](https://github.com/sadtor/TP-Cause/actions/runs/46460560355); the ZIP SHA-256 is `8d02da583df2db21fc7c8c1846c40201a79ea525ce48a230d284e2f03109093`.

The source archive identity, computational artifact provenance, figure-generation record, and project freeze are indexed in `docs/governance/PROJECT_RECORDS_INDEX_2026_11_27.md`, particularly Sections 65–67. The PHMSA source archive digest is linked through the locked Layer 1/2 source-identity records and workflow checks; it is not represented as a field within the Layer 3 diagnostics JSON. Owner acceptance denotes computational artifact identity, not independent scientific review, peer-review acceptance, or operational authorization.
