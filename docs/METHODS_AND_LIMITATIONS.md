# Methods and limitations / 方法与局限

## Scope

This is a learning and reproducibility study of colorectal cancer classification
from blood cfDNA features at sample collection. It does not estimate future
5–10-year incidence risk. Clinical screening utility and publication novelty have
not been established.

## Data provenance and cohort definitions

The analysis uses the processed MESA v2 archive and the original paper's clinical
supplement. Inputs are read without modification; input filenames, sizes and SHA-256
checksums are recorded by Notebook 01.

| Data | Composition | Analysis role |
|---|---|---|
| Original Cohort 1 | 70 cases, 60 controls; 193,461 features | Internal baselines and source-grouped comparisons |
| Original Cohort 2 | 129 cases, 203 controls; 12,018 features | Separate internal baselines and stage analysis |
| Common-coordinate file labelled 3.1 | All 130 original Cohort 1 IDs; 20,083 coordinates | Development |
| S4-labelled Cohort3.1 from file labelled 3.2 | 42 cases, 100 controls | Fixed cross-group evaluation |
| Remaining controls in file labelled 3.2 | 33, labelled Cohort3.2 in S4 | Excluded from this comparison by provenance |

The archive's file labels differ from the clinical subcohort labels, so the split
is defined by sample ID and S4 membership. Of the 130 development IDs, 53 occur in
S4 and 77 are annotated using S2. The loader checks raw TSV headers before pandas
can rename duplicate columns, checks clinical disease labels, and verifies feature
identity and order. Nonoverlapping sample IDs cannot exclude undisclosed aliases
or repeated participants.

S5/S7 list region labels and genes but lack the CpG-coordinate crosswalk needed to
transfer the original Cohort 1 model directly to Cohort 2. Identical `CpG:1` labels
or gene names are not evidence of coordinate equivalence.

Negative feature values are retained. Their per-sample floors are consistent with
a background correction, but the exact formula remains unverified. No clipping or
inverse correction is applied. Clinical label variants are normalised, and Cohort 2
ID underscores are converted to hyphens after checking uniqueness.

## Model and preprocessing

The baseline is median imputation, constant-feature removal, ANOVA selection of
100 features, standardisation and logistic regression with C=1, solver=liblinear,
max_iter=2000 and random_state=42. These settings reproduce the exploratory source
analysis. The original solver is retained to avoid changing the numerical baseline
during code organisation.

Imputation, selection and scaling are fitted within training folds. Development
fits do not use evaluation samples. Stage is used only to describe performance.
Clinical and technical control models use age, sex, sequencing coverage and lambda
DNA methylation ratio, singly in the specified groups or jointly with methylation.
They examine predictive complementarity rather than establish causal independence.

## Evaluation design

Internal random evaluation uses stratified fivefold CV with shuffle=True and
random_state=42. Source-grouped evaluation uses threefold StratifiedGroupKFold with
the same seed, keeping each source within one fold and checking that both classes
occur in train and test. Fold averages are unweighted; fold standard deviations
are not confidence intervals.

The fixed cross-group analysis trains on all 130 common-coordinate development
samples and evaluates the 142 S4-defined samples. The default decision threshold
of 0.5 is retained. AUROC, average precision, sensitivity, specificity, balanced
accuracy and confusion counts are reported.

The AUROC interval is a 2,000-replicate class-stratified percentile bootstrap
(seed 42), conditional on the fitted model. It assumes independent samples and
does not include retraining, source-cluster, panel-selection or systematic
uncertainty. Stage analyses were added after overall results and are exploratory.

## Limitations

**Prior use of the evaluation set.** Outcomes have already been viewed in the
exploratory project. Re-running this package reproduces that analysis; it does not
create a fresh untouched test set. Future model selection against these outcomes
requires a new assessment strategy or new data.

**Panel-selection history.** Upstream panel design used Cohort 1. Fold-contained
preprocessing does not remove full-cohort historical feature/panel selection
effects, so development CV is not wholly independent biomarker discovery.

**Source and case mix.** In Cohort 1, 43 of 60 controls come from one source and most
sources contain only one disease class. Source grouping describes performance
under a different split but cannot separate biology, source, stage and technical
processing. Cohort 2's source field is missing throughout; sample names are not
substitutes for source metadata. Whole-sample or technical control models with
lower AUROC do not rule out confounding in molecular features.

**Early-stage evidence.** Only four known stage I–II cases occur in the 142-sample
evaluation, with one detected. Its overall AUROC does not establish reliable early
detection. Cohort 2's 26/38 early-stage detections were obtained internally by
out-of-fold predictions, at 80.8% specificity across controls. Different panels,
populations and evaluation schemes prevent a direct interpretation of those two
sensitivities as the same experiment. Control samples have no applicable cancer
stage; they are not treated as missing stage outcomes.

**Probability interpretation.** Case-control sampling does not calibrate scores to
population cancer probability. Average precision depends on case fraction. The
0.5 threshold was not selected for clinical screening, and comparative model
performance is not evidence of clinical benefit.

## Data use and attribution

The Zenodo v2 record declares CC BY 4.0 for its data. This release links to inputs
rather than redistributing them; source data and workbook terms should be checked
before redistribution. No project-wide code license is assigned in this release.

Analysis code was developed with AI assistance. The researcher is responsible for
verification, interpretation and any disclosure required by the relevant institution
or journal. Reproduction alone does not establish an original biomarker contribution.
