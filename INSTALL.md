# Install Bioinformatics Agent Skills

Obtain a ZIP from [GitHub Releases](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/releases)
or download the source repository. The package names are `bioskills-core-vX.Y.Z.zip`
(seven core skills), `bioskills-all-skills-vX.Y.Z.zip` (17 skills, organized by
category) and `bioskills-toolkit-vX.Y.Z.zip` (17 skills plus runnable software
and examples). The tagged release provides SHA-256 checksums.

## Install instructions only

1. Extract the ZIP into a new directory. Copy the seven complete folders from
   `.agents/skills/` into your project at the location your host documents.
   For Codex this is `.agents/skills/`, so the final path is
   `.agents/skills/bulk-rnaseq-differential-expression/SKILL.md` for that skill.
   Copy the hidden `.agents` directory if your file manager hides it.
2. Open or reopen the project and inspect the host's available skills. Verify
   that the seven copied names appear and select one by name. For example,
   in Codex ask `$bulk-rnaseq-differential-expression` to audit your design.
   If a host does not list skills, ask it to read the complete skill directory
   or refer to its documented setup. See [host compatibility](docs/compatibility.md).
3. To add research skills from the all-skills ZIP, toolkit ZIP or repository,
   copy individual folders from `optional-skills/` into the same discovery
   directory. Contributors can similarly copy
   `docs/maintainers/bioinformatics-skill-authoring/`. Keep each skill's
   `SKILL.md` and resources together. If upgrading an old universal installation,
   move the ten previously discovered instruction folders out of the discovery
   location if you want only the seven core skills. Review existing copies
   before replacing them.

Reading and installing these experimental instructions requires no Python or R.
Keep the [MIT license](LICENSE) with redistributed copies. Executing scientific
work requires the software, input data and permissions described by the skill.
The skills-only ZIPs contain instructions and local references. Obtain the
toolkit ZIP or source for executable examples and shared resources.

## Install the toolkit

Extract the toolkit ZIP and work from its root, where `pyproject.toml` lives.
Python 3.11+ is declared and 3.12 is the tested release target for the pinned
dependencies. Choose an interpreter compatible with the packages for your
platform.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\python.exe -m bioskills --help
```

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m bioskills --help
```

Use the venv interpreter for every command below. The base package installs
NumPy, pandas and the declared YAML and JSON Schema dependencies. The
[validator reference](docs/validators.md) documents input and exit codes.
Optional dependencies are pinned in `pyproject.toml`:

| Task | Install or provide |
|---|---|
| Check counts, sample IDs or design, or run the cross-view baseline | Base package |
| Pseudobulk plus synthetic enrichment first use or standalone ORA | `python -m pip install '.[enrichment]'` (SciPy) |
| Bulk RNA-seq readiness figures | `python -m pip install '.[plots]'` (Matplotlib) |
| FBA validator and metabolic examples | `python -m pip install '.[metabolic]'` (COBRApy with working GLPK/libSBML) |
| All Python examples | `python -m pip install '.[examples]'` |
| Native bulk RNA-seq fitting | R 4.4.3/Bioconductor 3.20 and pinned packages below |

Run a minimal synthetic example with the base installation:

```text
python examples/multiomics/run.py --output first-use
```

For synthetic pseudobulk, Fisher/BH enrichment and FASTQ inspection, install the
enrichment extra and run:

```text
python examples/expanded/run.py --output first-use-expanded
```

Use a new output directory for each run. To preview a public metadata request,
`python examples/public-metadata/run.py geo GSE12345 --output metadata-plan.json`
runs in dry-run mode by default. If your home directory is read-only, set
`XDG_CACHE_HOME` and `MPLCONFIGDIR` to writable task-local directories.

### Optional R recipes

Use R 4.4.3 and [the pinned environment](recipes/rnaseq/environment.json).
Install jsonlite 1.8.9 and BiocManager 1.30.25 from the official CRAN archives,
then run `Rscript recipes/rnaseq/install.R` from the toolkit root.
Once installed, `Rscript recipes/rnaseq/test.R` runs synthetic controls in a fresh
`artifacts/rnaseq-ci` directory. To analyze validated inputs, use
`Rscript recipes/rnaseq/run.R deseq2 counts.tsv samples.tsv config.json new-output`
or choose `edger`. R is needed only for native differential expression and
the full pseudobulk-to-enrichment integration example.
