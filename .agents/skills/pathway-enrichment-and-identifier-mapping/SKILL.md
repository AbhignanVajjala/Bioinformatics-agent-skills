---
name: pathway-enrichment-and-identifier-mapping
description: "Execute scoped over-representation analysis with an eligible tested universe, audited gene mapping and multiple-testing control; use for pathway associations, not selected-only backgrounds or causal pathway activation claims."
metadata:
  maturity: experimental
---

# Pathway enrichment and gene identifier mapping

## Requirements

Use these instructions to audit identifier, background and testing choices. For
the bundled Fisher/BH calculation install the Python toolkit and SciPy. Supply
a verified tested universe, mapping and versioned gene sets. Use a validated
equivalent only if it implements the same test, universe and multiplicity
policy.

If a required tool or input is missing, stop the affected computation and
report the blocker. For bundled commands, use the repository or the
[toolkit download](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/releases/latest)
and run from its root after installing the required dependencies.

For a bounded question (QUICK), report relevant checks and blockers in the answer.
Write files only if requested or needed for execution. For reproducible work (FULL),
preserve inputs and record commands, versions, hashes, parameters, exclusions and outputs.
Produce the named outputs only when relevant. Apply the same scientific gates at either depth.

## Inputs and preflight

Selected/tested identifiers, source-to-target mappings, organism, annotation release and versioned gene sets.

## Method selection and procedure

1. Define ORA versus ranked enrichment before analysis. For ORA, require a selected
   list, eligible tested-gene universe, organism, annotation release and gene-set
   database/version. Preserve upstream ranking unchanged if it exists.
2. Require nonblank scalar string declarations and exact string identifiers.
   Audit source-to-target mappings. The implemented baseline requires one-to-one
   complete mapping. Record dropped or ambiguous IDs and resolve them under a
   separate policy before using it. Reject duplicate input IDs and selected-only
   universes.
3. Use SciPy Fisher exact tests for over-representation. Intersect gene-set
   membership with the tested universe and record duplicate memberships. Prespecify
   eligibility as at least one tested-universe member, independent of selected
   overlap or p-values. Exclude empty/outside-universe sets with explicit reasons;
   retain eligible zero-overlap pathways. Apply BH across all eligible pathways.
   No eligible pathways means NO_TESTABLE_PATHWAYS and analysis NOT_RUN.
4. Export supplied/eligible families, exclusions, pathway sizes, actual BH
   denominator, overlap counts, raw p-values, adjusted p-values, mapping
   policy and database release. Review the appropriateness of BH dependence
   assumptions for the research question.
5. Report pathway associations with uncertainty. Enrichment alone does not prove
   pathway activation, mechanism, causation or clinical utility. Ranked enrichment
   requires a separately executed established tool and remains NOT_RUN here.

## Validation and evidence

Stop dependent analysis for failed input, identity, scale or design gates.
Record actual execution status and preserve inputs. Obtain qualified human
methodological review before high-stakes interpretation. All fixtures are synthetic.

## Recipes and limitations

Read the [input contract](references/input-contract.md),
[recipes](references/recipes.md) and [troubleshooting](references/troubleshooting.md).

Example invocation follows.

> $pathway-enrichment-and-identifier-mapping audit the tested universe and mappings, then run ORA with pathway FDR.
