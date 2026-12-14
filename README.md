# MESA colorectal cancer classification — v0.1.1

基于公开血液cfDNA甲基化数据的结直肠癌分类与泛化评估。

This project reproduces a fixed baseline and examines its performance across sampling
sources and sample groups. The model, data split and recorded results are unchanged
in v0.1.1; this revision edits documentation and comments.

## Data

Download these two files into `~/Downloads`:

1. `processed_data_202312.zip` from [MESA v2](https://zenodo.org/records/10390074).
2. `13073_2023_1280_MOESM1_ESM.xlsx`, **Additional file 1** from
   [Li et al., Genome Medicine (2024)](https://doi.org/10.1186/s13073-023-01280-6).

The loader reads the archive directly. For other locations, set the paths before
starting Jupyter:

```bash
export MESA_DATA_ZIP="/your/path/processed_data_202312.zip"
export MESA_CLINICAL_XLSX="/your/path/13073_2023_1280_MOESM1_ESM.xlsx"
```

Notebook 01 records input checksums. The supplementary workbook is selected by its
exact filename or the configured path, rather than by download order.

## Setup

To use the existing MESA environment:

```bash
cd /path/to/mesa_crc_v0_1_1
source ~/Documents/MESA_project/.venv/bin/activate
jupyter lab
```

For a separate environment:

```bash
cd /path/to/mesa_crc_v0_1_1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
jupyter lab
```

The reference run used Python 3.15.3. `requirements.txt` pins the observed direct
dependencies; it is not a full transitive lockfile. Record any version substitutions
when comparing results. The original `liblinear` solver is retained for reproduction.

## Notebooks

| Notebook | Purpose |
|---|---|
| `notebooks/01_data_audit.ipynb` | Numerical checks, clinical matching and sample provenance |
| `notebooks/02_baseline_models.ipynb` | Internal baselines and clinical/technical controls |
| `notebooks/03_fixed_evaluation.ipynb` | Fixed cross-group evaluation, intervals and figures |

Run each notebook from top to bottom. Each loads its own inputs, so no kernel state
is shared between notebooks. Run them sequentially to limit memory use.

Methods, cohort definitions and interpretation limits are documented in
[Methods and limitations](docs/METHODS_AND_LIMITATIONS.md).
中文操作说明见 [START_HERE_CN](docs/START_HERE_CN.md)。

## Recorded results

| Analysis | AUROC |
|---|---:|
| Cohort 1, random fivefold mean | 0.859524 |
| Cohort 1, source-grouped threefold mean | 0.789052 |
| Common-coordinate development, source-grouped mean | 0.808157 |
| Cohort 2, internal fivefold mean | 0.810303 |
| Cohort 2, combined clinical/technical and methylation model | 0.797747 |
| Fixed 142-sample cross-group evaluation | 0.752619 |

The fixed evaluation's conditional bootstrap interval is 0.658071–0.840006.
Full aggregate results and execution checks are in `reports/`.

## Files and outputs

- `mesa_crc/`: shared loading, modelling and evaluation functions.
- `results/`: locally generated aggregate tables and figures.
- `artifacts/`: locally generated model, feature order, split manifest and predictions.
- `reports/recorded_results/`: aggregate reference results from the original analysis.
- `docs/CODE_REVIEW.md`: implementation review and revision checks.

The release excludes source datasets, participant-level files and virtual environments.
Generated `results/` and `artifacts/` are excluded by `.gitignore`. Review those rules
before publishing a repository. Data licensing and code attribution are described
in [Methods and limitations](docs/METHODS_AND_LIMITATIONS.md#data-use-and-attribution).

## References

- Li Y, Xu J, Chen C, et al. *Multimodal epigenetic sequencing analysis (MESA) of
  cell-free DNA for non-invasive colorectal cancer detection.* Genome Medicine
  16, 9 (2024). https://doi.org/10.1186/s13073-023-01280-6
- Processed data, v2: https://doi.org/10.5281/zenodo.10390074
- Original code: https://github.com/ChaorongC/MESA
- Original reproduction tutorial: https://rpubs.com/LiYumei/926228
