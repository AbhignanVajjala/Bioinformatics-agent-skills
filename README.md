# Bioinformatics Agent Skills

Agent instructions and an optional scientific toolkit for researchers who use
AI agents to plan, check and execute bioinformatics workflows. The library has
**17 available skills**. A standard installation makes **seven core bioinformatics
skills** available for discovery. Researchers can opt into the other ten.

## Quick start

- **Skills only.** [Download the seven core skills](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/releases/download/v0.3.1/bioskills-core-v0.3.1.zip).
  Extract the ZIP and open the extracted folder in Codex, or copy individual
  folders into `.agents/skills/` in an existing project. Loading instructions
  needs no Python, R or Node.js.
- **Skills plus toolkit.** [Download the executable toolkit](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/releases/download/v0.3.1/bioskills-toolkit-v0.3.1.zip).
  From its root, activate a Python 3.12 virtual environment, then run:

  ```text
  python -m pip install .
  python -m bioskills --help
  ```

See [INSTALL.md](INSTALL.md) for Windows commands, one-skill installation, the
optional `skills` CLI and upgrade instructions.

## Example

In Codex, select `$bulk-rnaseq-differential-expression` and ask:

> Check whether my raw counts and sample sheet support a treated-versus-control
> comparison. Verify sample IDs, independent replicates and whether batch is
> confounded with condition. Tell me what blocks fitting.

The agent can review the design with the supplied data. Fitting the bundled
count models requires the pinned R/Bioconductor environment. For a complete
Python-only analysis on synthetic inputs, try the
[matched-assay example](examples/multiomics/README.md).

## Core skills

| Skill | Purpose | Toolkit and software |
|---|---|---|
| [Bulk RNA-seq](.agents/skills/bulk-rnaseq-differential-expression/SKILL.md) | Audit raw gene counts, sample metadata and a planned contrast. | Optional Python readiness checks. R/Bioconductor for bundled fitting. |
| [Genome-scale metabolic modeling](.agents/skills/genome-scale-metabolic-modeling/SKILL.md) | Check a model, medium and objective before FBA, pFBA or FVA. | Optional toolkit validator. COBRApy and a working solver for computation. |
| [Multi-omics integration](.agents/skills/multiomics-integration/SKILL.md) | Reconcile matched assay tables, specimen IDs and assay scales. | Optional NumPy/pandas cross-view example. |
| [Single-cell pseudobulk](.agents/skills/single-cell-rnaseq-pseudobulk/SKILL.md) | Aggregate raw cell counts with specimen, donor and population labels. | Optional Python aggregation and readiness workflow. |
| [Pathway enrichment and identifier mapping](.agents/skills/pathway-enrichment-and-identifier-mapping/SKILL.md) | Check a gene list, tested universe, identifier mapping and versioned gene sets. | Optional toolkit. SciPy for bundled Fisher/BH calculations. |
| [Public bioinformatics metadata](.agents/skills/public-bioinformatics-data-retrieval/SKILL.md) | Plan or perform a bounded lookup from a GEO, SRA or Ensembl identifier. | Optional Python client. Live requests require network access. |
| [Bioinformatics file formats](.agents/skills/bioinformatics-file-formats/SKILL.md) | Inspect small genomic files with their declared format and reference. | Optional Python inspector. Full binary parsing requires format-specific tools. |

## Optional skills

The [all-skills download](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/releases/download/v0.3.1/bioskills-all-skills-v0.3.1.zip)
and toolkit ZIP include nine optional research skills and one
maintainer skill. Copy only the ones you want into your host's discovery
directory. The [skill catalog](docs/architecture.md#optional-skills) links to
every source folder.

## Supported agents

The folders follow the [Agent Skills specification](https://agentskills.io/specification).
Codex, Claude Code, Cursor and Gemini CLI publish installation guidance.
The repository verifies skill structure and isolated copies, and records
historical Codex CLI sessions. Current end-to-end discovery and invocation
are unverified across hosts. See [compatibility](docs/compatibility.md).

## Scientific status

Experimental. Bundled workflows have synthetic test evidence. Independent
scientific review, clinical validation and evidence of improved agent
performance remain pending. See [evidence and limitations](docs/evidence-and-limitations.md).

## Further information

- [Installation](INSTALL.md) and [validator CLI](docs/validators.md)
- [Evidence and limitations](docs/evidence-and-limitations.md) and [compatibility](docs/compatibility.md)
- [Contributing](.github/CONTRIBUTING.md) and [roadmap](docs/roadmap.md)
- [Citation](CITATION.cff) and [MIT license](LICENSE)

Abhignan Vajjala initiated and maintains the project. Development, documentation
and verification have used substantial AI assistance, including OpenAI Codex.
