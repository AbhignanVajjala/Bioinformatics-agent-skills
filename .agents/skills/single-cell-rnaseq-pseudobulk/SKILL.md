---
name: single-cell-rnaseq-pseudobulk
description: "Aggregate verified raw single-cell counts by specimen and cell population with donor-aware readiness checks; use for pseudobulk preparation, not cell-level population inference or embeddings as counts."
metadata:
  maturity: experimental
---

# Single-cell RNA-seq and donor-aware pseudobulk

## Requirements

Use these instructions to audit biological units and eligibility. The bundled
aggregation uses Python, NumPy and pandas. Other implementations must verify
exact count conservation and apply the same design gates. Downstream count-
model fitting requires a separate method and its software.

If a required tool or input is missing, stop the affected computation and
report the blocker. For bundled commands, use the repository or the
[toolkit download](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/releases/latest)
and run from its root after installing the required dependencies.

For a bounded question (QUICK), report relevant checks and blockers in the answer.
Write files only if requested or needed for execution. For reproducible work (FULL),
preserve inputs and record commands, versions, hashes, parameters, exclusions and outputs.
Produce the named outputs only when relevant. Apply the same scientific gates at either depth.

## Inputs and preflight

Raw counts, cell-to-specimen/donor/timepoint/condition/population mapping, organism, reference, upstream count-generation and QC records.

## Method selection and procedure

1. Require gene-by-cell raw counts and an exact cell metadata table with donor,
   specimen, condition, timepoint, batch and cell population. Verify upstream
   cell QC, doublets, ambient RNA and annotation quality before aggregation.
2. Preserve original cell records and exact string identities. Use checked exact
   integer sums by specimen and population, reject unsupported source or aggregate
   values, and verify gene/library conservation before export. Distinguish generic
   int64 aggregation limits from the stricter downstream R input limits.
   Record cells, specimens and independent subjects separately. Only paired designs
   imply expected donor-condition combinations; unpaired absence is structural.
3. Evaluate independent subjects and paired structure per population. Validate the
   design matrix and residual degrees of freedom before testing. Missing replication
   blocks population inference and can permit labeled descriptive aggregation.
   Check declared batch-condition confounding and report each blocked population's
   reasons. Require a Boolean paired flag; readiness is not design approval.
4. For differential state, use a prespecified donor-level edgeR or muscat workflow.
   Define filtering, contrasts, gene/cell-population testing families and FDR.
   Aggregation alone leaves differential-state modeling NOT_RUN.
5. Export actual pseudobulk counts, sample metadata, exclusions and limitations.
   Keep condition changes and cell-type annotation uncertainty explicit.

## Validation and evidence

Stop dependent analysis for failed input, identity, scale or design gates.
Record actual execution status and preserve inputs. Obtain qualified human
methodological review before high-stakes interpretation. All fixtures are synthetic.

## Recipes and limitations

Read the [input contract](references/input-contract.md),
[recipes](references/recipes.md) and [troubleshooting](references/troubleshooting.md).

Example invocation follows.

> $single-cell-rnaseq-pseudobulk aggregate these raw counts by donor specimen and cell type before design review.
