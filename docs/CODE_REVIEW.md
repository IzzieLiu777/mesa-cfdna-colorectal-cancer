# Implementation review

The source was a 36,413-byte Python export of the exploratory notebook. Its 44
numbered cells included installation commands, notebook-injected functions and
shared variables. Source notebook outputs were unavailable; numerical comparisons
used the original project's saved CSVs.

## Changes in v0.1

- Moved repeated loading and model definitions into shared modules.
- Made each notebook runnable from its own fresh kernel.
- Removed package installation from analysis cells and imported display explicitly.
- Replaced workbook-copy discovery with an exact configurable path.
- Added fail-fast label, ID, coordinate-order and raw-header checks.
- Separated generated outputs from the original project.

Three notebooks were executed in separate fresh kernels. Twelve comparisons of
aggregate results and individual predictions matched the original results within
1e-10 tolerance. The execution record is in `reports/validation.json`.

## Changes in v0.1.1

Removed repeated interpretation reminders from the README and notebook sections.
Methods and limitations now have one reference document. Comments explain choices
that affect reproduction or cohort identity, rather than narrating basic syntax.

This revision does not change executable analysis code. Module ASTs, excluding
module docstrings, and all notebook code-cell ASTs are compared against the v0.1
archive. Recorded results, figures, requirements and analysis parameters are also
checked for byte equality. The earlier full execution remains the numerical
validation; the text revision is verified by code equivalence instead of retraining.
