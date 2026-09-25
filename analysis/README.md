# Analysis

This folder reproduces every figure and table of the paper and its Supplementary Information from
the ReEDS model outputs and a Monte Carlo cost engine. It holds Jupyter notebooks, one small helper
package, a few frozen data records, and the results the notebooks write. There are no build scripts:
each notebook is the code of record for the items it lists in its header.

## What is where

| Path | Contents |
|---|---|
| `notebooks/` | The analysis, as numbered notebooks (run order below). `00_run_all.ipynb` runs them all. |
| `nlpaper/` | The only non-notebook code: repo-relative paths, thread and plot setup, the paper plot style, figure composition, the `outputs.h5` reader and parquet extractor, the requirement-map fitter, and a resolver for the numbers quoted in the text. `nlpaper/README.md` describes each module. |
| `data/` | Frozen records that are inputs, not results: literature tables, the registration files that record which Monte Carlo draws became ReEDS cases, two small tables taken from a local ReEDS run, the extract specification, and the manifest (SHA-256) of the archived ReEDS outputs. Each subfolder has a README line per file. |
| `results/extracts/` | Reduced, tidy parquet extracts of the 588 ReEDS output files (about 56 MB). Notebook 05 writes them; every later notebook reads them. |
| `results/exports/<nb>/` | Intermediate tables and panel images each notebook writes, under the names the analysis has always used (`t09_required_itc.csv`, `m104_requirement_fans.csv`, `w01_...`, `b17_...`). Later notebooks read from here. |
| `results/figures/main/`, `results/figures/si/` | The composed main-text figures (Fig 1–5) and Supplementary Figures (SF01–SF26). |
| `results/tables/` | Table 1, Table 2 and the Supplementary Tables as CSV, plus `text_numbers.csv`, the numbers quoted in the text with their sources. |

## Two ways to run it

**From the committed extracts (no download).** Create the environment, open the notebooks in order,
and run them. Notebook 05 sees that `NL_REEDS_OUTPUTS` is not set, checks the committed extracts
against the archive manifest, and finishes at once. Everything downstream runs from the extracts.

**From the ReEDS outputs (full reproduction).** Download the output archive (588 `outputs.h5` files,
38.8 GB; the DOI is in the repository README), unpack it, and point `NL_REEDS_OUTPUTS` at the folder
that holds the eight batch subfolders. Notebook 05 then regenerates the extracts (about 40 minutes,
limited by disk reads). To produce the output files yourself, run the casefiles with the ReEDS fork
at the repository root, as the top-level README describes, and place each run's `outputs/outputs.h5`
in the archive layout `<batch>/<prefix>_<case>_outputs.h5`.

### Environment

```
conda env create -f analysis/environment.yml
conda activate nuclear-learning-analysis
cd analysis/notebooks
jupyter lab            # or: python -m nbconvert --to notebook --execute --inplace 00_run_all.ipynb
```

`environment.yml` pins the versions the results were produced with (Python 3.12, numpy 1.26,
pandas 2.2, matplotlib 3.8, h5py 3.16, pyarrow 24). `requirements.txt` carries the same pins for pip.
The notebooks set four BLAS threads through `nlpaper.setup()`; the requirement-map fit in notebook 10
is the one step whose last digits depend on the thread count, and its verification tolerance covers
that. Panel letters on composed figures are set in Arial Bold; if Arial is absent the composer falls
back to Liberation Sans or DejaVu Sans and prints one warning, and the letters will differ from the
published figures in shape only.

Windows note: activate the conda environment rather than calling its `python.exe` by path, so the
compiled libraries on `PATH` are the environment's own.

## Run order and what each notebook produces

The numbers are the dependency order, except that 13a must run before 14 and 14 before 10
(`00_run_all.ipynb` encodes this). Runtimes are for the reference machine with four threads.

| Notebook | Produces | Reads from | Runtime |
|---|---|---|---|
| 01 Monte Carlo cost engine | the 10,000-draw ensemble per target trajectory (`mc_perdraw.npz`, also shipped in the archive), percentile tables, Fig 2b source, SF3, the ST1 table | ReEDS inputs | 0.5 min |
| 02 ATB basis and literature | Fig 1 source, SF1, SF2, the ATB feasibility tables (SN1) | 01 | 2.5 min |
| 03a NPV winner and mixed build | SF5, NPV win probabilities | 01, `data/reeds_inputs` | 17 min |
| 03b Technology comparison and observation | SF4, SF6, SF7, the claims ledger (ST7, SN2), the optimism-bias sweep | 01, 03a | 80 min |
| 04 Case selection | SF18, SF19, ST9, SN4; checks the registration records against the casefiles | 01, 03a | 1.5 min |
| 05 Extract ReEDS outputs | `results/extracts/` | the archive (optional) | 40 min or 0.5 min |
| 06a Run tables, core batches | shadow prices by year, overbuild, trajectory gaps, delivery outcomes, calibration tables for smr100/step4/itcfb/itcfbm; run sanity checks | 05 | 1 min |
| 06b Run tables, rate-design batches | the same for ratedesign/ratedesign2/batch2/batch3 | 05 | 2 min |
| 07 Required support | Table 1, Fig 2a source, SF8–SF10, ST2, ST11, ST12, ST15, the `t`-tables every later notebook reads, the SN6 check | 05, 06a, 06b | 1 min |
| 08 Market conditions | SF13, SF23, ST14 | 06a, 07 | 0.5 min |
| 09 Credit feedback | SF11, SF12, ST3, SN7 | 05, 06a, 07 | 0.5 min |
| 13a Bridge calibration | stages 1–2 of the detection analysis (base condition; ST16a) | 06a, 06b, 07, 01 | 2 min |
| 13b Bridge market conditions | stage 3 and the six market conditions, SF24, ST16, SN9 | 13a, 06a, 06b, 07 | 3 h |
| 14 Value of information | SF16, SF17, SF25, ST5, the verdict table (SN3), the common-window table Fig 4 reads | 07, 13a, 13b, 01 | 40 min |
| 10 Requirement map | Fig 3, Fig 4, Table 2, SF20–SF22, ST6, ST10, ST13, SN5 | 06b, 07, 14, 01 | 6 min |
| 11 Market transfer | Fig 5, SF14, ST4, SN8 | 05, 06b, 07, 10 | 1 min |
| 12 Flat credit | SF15 | 06b, 11 | 1 min |
| 15 New plant value | SF26, ST17 | 05, 10, 11 | 1 min |
| 16 Paper figures and tables | `results/figures/main`, `results/figures/si` composites, `results/tables` | all of the above | 1 min |

## Conventions

- Money is stored in the dollar year each step works in (2022 dollars for the Monte Carlo engine,
  2024 dollars on the ReEDS side) and converted at the point of display with
  `plotstyle.to2025(from_year)`, which reads the model's own deflator table. The paper reports 2025
  dollars.
- A **cost sample** is one joint Monte Carlo draw of the uncertain cost inputs. A **target
  trajectory** is the year-by-year capacity path of one deployment target. The **shadow price** is
  the marginal value of the capacity-mandate constraint in ReEDS, that is the support the marginal
  mandated plant needs. The **Equivalent ITC** is the uniform investment tax credit rate that makes
  the mandated builds of an online year competitive without other support. Each notebook glosses
  the terms it uses at first use.
- Seeds are fixed and printed (Monte Carlo 20260715; detection stages 20260820 and 20260821; value
  of information 20260901 and 20260909). Re-running a notebook reproduces its exports exactly on
  the same platform; across platforms the values agree to the precision the paper prints.
- Every export keeps the internal name the analysis used (`t09`, `m104`, `w01`, `b17`, …), and the
  cell that writes it carries that name as a tag, so a table or figure in the paper can be traced
  to the cell that made it. `results/tables/figure_map.csv` lists every paper item with its
  notebook, cells and files.
