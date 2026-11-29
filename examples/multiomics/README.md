# First analysis: match two assays and inspect concordance

Open the toolkit or repository root in your agent. Select
[`multiomics-integration`](../../.agents/skills/multiomics-integration/SKILL.md)
and ask:

> Run the synthetic matched-assay example. Show how the specimen and subject
> IDs are checked before computing correlations. Explain what the invalid
> mapping control detects and what I can infer from the result.

Follow the [base Python installation](../../INSTALL.md#install-the-toolkit).
From the toolkit or repository root, with the environment's Python:

```sh
python examples/multiomics/run.py --output first-use
```

The example generates two simulated log2 intensity tables, their sample-to-
specimen and subject mappings, and four mapped feature pairs. Use a fresh
output directory for each run. Inspect these files:

- `scientific_report.json` records seven matched specimens and the excluded
  specimens, one found only in each assay. The script checks identities and
  partitions before computing concordance. `validation_report.json` summarizes
  the readiness, execution and interpretation checks.
- `concordance.json` contains four Pearson correlations across the matched
  specimens. The simulation plants a shared trend. A positive correlation is
  a descriptive association under those inputs.
- `analysis_run.json` records commands, versions and file hashes.

The example also changes the subject ID for one protein specimen in a copy of
the mapping. Check `negative_control.detected` in `scientific_report.json`.
A passing control means reconciliation rejected the mismatched subject. For
your own assays, check the source sample sheet before correcting a mismatch.
The matched analysis does descriptive association only. MOFA, SNF, prediction
and biological validation are outside this demonstration.
