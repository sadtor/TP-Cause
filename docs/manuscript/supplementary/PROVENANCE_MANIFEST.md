# TP-Cause — Supplementary Provenance Manifest

**Purpose.** This manifest preserves the technical identifiers and integrity digests moved out of the manuscript body for readability. It supplements, but does not replace, the source records and governance logs.

**Input revision audited for this update**
- Manuscript branch: `docs/manuscript-ress-v1`
- Input commit: `b748d0e63e9dd0d556e78d0d1366b3438d58b822`
- Input manuscript path: `docs/manuscript/latex/TP-Cause_manuscript_rev4_phase_c.tex`
- Input Git blob: `254ac11ef9453017abe2cddf6f1bf815fc7e2fab`

## 1. Locked source and data identity

| Item | Identifier | SHA-256 / details |
|---|---|---|
| PHMSA source archive | Locked GTGG source archive | `68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782` |
| Source archive size | ZIP archive | 2,304,737 bytes |
| Extracted source member | `incident_gas_transmission_gathering_jan2010_present.txt` | 6,954,199 bytes; SHA-256 `3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05` |
| Source encoding/profile | PHMSA tab-delimited extract | cp1252; tab delimiter; `QUOTE_NONE`; 623 physical positions, 621 named columns, trailing blank positions 621–622 |
| Analysis records | Unique nonblank `REPORT_NUMBER` | 2,071 records; eight mapped `CAUSE` classes |

## 2. MDM sidecars and encoded feature identity

| File / object | SHA-256 |
|---|---|
| `layer2_mdm_v1_1/mdm_primary_set_a.csv` | `f25f1779a6d5f7034bc63c389efd94b0cfafb32fd70e3e2a96bd8bb1400d70de` |
| `layer2_mdm_v1_1/mdm_missingness.csv` | `c713766a823e7772ede991ae0f425a5d6b2e2e880a0d94a7f8d6390997a5f362` |
| C1 encoded feature-name sequence | `6cd42d34e1e6febd90f2399e386949db666cb06e446e84c8af7b88323e905188` |

The C1 feature contract contains 12 model predictors from 13 raw READY fields; CROSSING is MDM gate-parent metadata-only and excluded from model matrix X. The encoded matrix has 75 columns (four numeric and 71 one-hot). The matrix contains no blank-indicator columns.

## 3. Phase C execution artifacts

The ZIP digest and primary-JSON digest identify different files and must not be interchanged.

| Phase | Workflow run | Artifact ID | Primary JSON path | Primary JSON SHA-256 | Artifact ZIP SHA-256 |
|---|---:|---:|---|---|---|
| C1 — nested probabilistic model selection | 47296079069 | 15820499875 | `layer3_results/layer3_c1_nested_selection_v1_3.json` | `6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a` | `ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc` |
| C2 — TreeSHAP rank stability | 47306519556 | 15827310449 | `layer3_results/layer3_c2_shap_stability_v1_4.json` | `d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72` | `8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442` |
| C3 — ACI and delayed feedback | 47327137360 | 15837551928 | `layer3_c3_aci_delayed_feedback_v1_5.json` | `588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93` | `775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976` |

**Digest verification note.** The primary-JSON digests above are the values recorded in the corresponding project evidence/governance records. The three ZIP digests are transcribed from the existing manuscript registry. The ZIP byte streams were not downloaded and independently re-hashed during this manuscript-editing turn; independently verify each ZIP digest against the exact downloaded artifact before making a claim of binary-level verification or publishing this manifest as a verified checksum list.

## 4. Governance records and immutable project references

| Phase / reference | Path or ref | Identifier |
|---|---|---|
| C1 governance log | `docs/governance/phase_c_c1_selection_log.md` | Git blob `e6b14fb096b54f6d28184540171c0420ff765b3c` |
| C2 governance log | `docs/governance/phase_c_c2_shap_stability_log.md` | Git blob `9458c6e444a10df83e3aeba4e3ffc0ab60e37cd1` |
| C3 governance log | `docs/governance/phase_c_c3_aci_delayed_feedback_log.md` | Git blob `c1982de4b1657a123207350ff70830afe7861eb8` |
| C3 implementation commit | Implementation/result provenance | `337a9a1d3e348bed8ce16f075d4fcc38026f4912` |
| Frozen current baseline | `main`; tag `v1.5-phase-c-closed` | `6e0b3469d28918664931f6bbb26d42f3f4cff408` |
| Historical retrospective audit | Tag `v1.0-retrospective-audit` | `3f0ae550de04fb905252e8eaac692c8290d63edb` |
| Historical Zenodo software archive | Version DOI | https://doi.org/10.5281/zenodo.24693160 |
| Zenodo concept DOI | Concept DOI | https://doi.org/10.5281/zenodo.24693159 |

**C3 state distinction.** The C3 execution JSON retains `C3 NOT CLOSED — AUDIT HOLD`. The later C3 governance log records `PHASE C3 CLOSED` and `PHASE C COMPLETE`. These are distinct execution-time and subsequent governance events, not contradictory status fields.

## 5. Publication-figure file digests

| Figure file | SHA-256 |
|---|---|
| `fig1_temporal_drift.pdf` | `7439a098cdd9b6a6f4905af85a08974121fc6b2bf7e69e6b15e801aa32e08418` |
| `fig2_model_selection_temporal_evaluation.pdf` | `9a4eeb0a40c3479af7733e0844693e823d0c04bb67c95124cb827d2ec4051a88` |
| `fig3_nested_oof_reliability.pdf` | `417b8ebd38e8ea82fe1980468d16b2370e63a412f5cab5b8a4417f1ac40a6001` |
| `fig4_aci_delayed_feedback.pdf` | `29dd3dd26b1db59f2e31a3033809d0ea21e60c7d112880764c2c2adaea080591` |
| `fig5_shap_rank_stability.pdf` | `ab5e507d9e750c4dd0c1b9f8e71b0415722a38d7b555029bc8accb8c5afff050` |

**Figure verification note.** On 2026-12-05, the five publication figures were regenerated from the SHA-256-verified C1, C2, and C3 GitHub Actions artifacts listed in Section 3. The generator verifies the artifact ZIP digests and the primary JSON/MDM input-member digests before plotting. The figure-file digests above were computed from the generated PDF byte streams.

## 6. Repository and release locations

- Repository: https://github.com/sadtor/TP-Cause
- Current frozen computational baseline: `main` at `6e0b3469d28918664931f6bbb26d42f3f4cff408`, tag `v1.5-phase-c-closed`.
- Historical archive: tag `v1.0-retrospective-audit`; Zenodo `v1.0.0` DOI above. This is not the current v1.5 baseline.
- Manuscript source is maintained on a separate branch, `docs/manuscript-ress-v1`; branch-local manuscript edits do not change `main`, the frozen tags, Phase C artifacts, or computational workflows.

## 7. Interpretation and limits

This manifest is an identity and integrity index, not independent validation of the scientific analyses. Project owner acceptance and governance closure do not constitute independent scientific review, peer-review acceptance, or evidence of operational predictive validity. The study remains retrospective; no READY field is certified as available at initial notification, and predictive attributions are not causal or physical-mechanism evidence.
