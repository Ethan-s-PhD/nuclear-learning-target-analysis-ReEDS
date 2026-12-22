# Analysis

This folder reproduces every figure and table of the paper and its Supplementary Information (SI).
The notebooks compute them from the ReEDS model outputs and from a Monte Carlo cost engine (a
random-sampling model of the uncertain nuclear costs). The folder holds Jupyter notebooks, one small
helper package, a few fixed data records, and the results that the notebooks write. There are no
build scripts. Each notebook is the authoritative code for the items that it lists in its header.

## What is where

| Path | Contents |
|---|---|
| `notebooks/` | The analysis, as numbered notebooks (run order below). `00_run_all.ipynb` runs them all. |
| `nlpaper/` | The only code outside the notebooks. It holds repo-relative paths, the thread and plot setup, the plot style of the paper, figure composition, the `outputs.h5` reader and parquet extractor, the fitter of the requirement map, and a resolver for the numbers that the text quotes. `nlpaper/README.md` describes each module. |
| `data/` | Fixed records that are inputs, not results: literature tables, the registration files, two small tables taken from a local ReEDS run, the extract specification, and the manifest (SHA-256) of the archived ReEDS outputs. The registration files are records, made before the runs, of which Monte Carlo draws became ReEDS cases. Each subfolder has a README with one line per file. |
| `results/extracts/` | Reduced, tidy parquet extracts of the 600 ReEDS output files (about 58 MB), and the value panels of notebook 05b (`value_panels/`). Notebook 05 writes them, and every later notebook reads them. |
| `results/exports/<nb>/` | Intermediate tables and panel images that each notebook writes. The files keep the names that the analysis has always used (`t09_required_itc.csv`, `m104_requirement_fans.csv`, `w01_...`, `b17_...`). Later notebooks read from here. |
| `results/figures/main/`, `results/figures/si/` | The main-text figures (Fig. 1–5) and the Supplementary Figures. Notebook 16 writes them. Each Supplementary Figure is `SI_Fig<nn>_<slug>.png`, where `<nn>` is its number in the final SI. `results/tables/figure_map.csv` lists the file of every figure and the name that the file had before 2026-12-22. |
| `results/tables/` | Table 1, Table 2 and the Supplementary Tables as CSV, named `SI_Table<nn><part>_<slug>.csv`, where `<nn>` is the number of the table in the final SI and `<part>` is the letter of the table part. The folder also holds `text_numbers.csv`, the numbers that the text quotes with their sources, and `figure_map.csv`, the map from every paper item to its notebook, cells and files. |

## Two ways to run it

**From the committed extracts (no download).** Create the environment, open the notebooks in order,
and run them. Notebook 05 finds no archive. It then checks the committed extracts against their
manifest (`results/extracts/manifest.csv`) and the extract specification (`data/extract_spec.csv`),
and finishes at once. Every later notebook runs from the extracts.

**From the ReEDS outputs (full reproduction).** Follow these steps:

1. Download the output archive (600 `outputs.h5` files, 39.6 GB). The DOI is in the repository README.
2. Unpack the archive.
3. Point `NL_REEDS_OUTPUTS` at the folder that holds the nine batch subfolders.
   PowerShell: `$env:NL_REEDS_OUTPUTS = "D:\path\to\nuclear-learning-reeds-outputs"`.
   bash: `export NL_REEDS_OUTPUTS=/path/to/nuclear-learning-reeds-outputs`.

If the variable is not set, notebook 05 also looks for the archive in a folder named
`nuclear-learning-reeds-outputs` next to the repository folder. In archive mode, notebook 05 first
checks that every archive file is present with the byte size of the manifest. The notebook then
rewrites each extract whose file or manifest row is missing or out of date. The notebook skips an
extract that already matches the specification. Notebook 05b works the same way for the value panels
of notebook 19 (about 10 minutes in archive mode).

To regenerate all extracts from the archive, delete `results/extracts/` first. The full extraction
takes 20 to 40 minutes, and disk reads limit its speed. The regenerated parquet files are
byte-identical to the committed ones. The archive also holds `mc_perdraw.npz`, the output of
notebook 01. Copy it to `results/exports/01/` to skip that notebook (the notebook takes under a
minute to regenerate it).

To produce the output files yourself, run the casefiles with the ReEDS fork at the repository root,
as the top-level README describes. Then put the `outputs/outputs.h5` file of each run in the archive
layout `<batch>/<prefix>_<case>_outputs.h5`.

### Environment

```
git clone https://github.com/Ethan-s-PhD/nuclear-learning-target-analysis-ReEDS.git
cd nuclear-learning-target-analysis-ReEDS
conda env create -f analysis/environment.yml
conda activate nuclear-learning-analysis
python -m pip install --force-reinstall --no-deps numpy==1.26.4
cd analysis/notebooks
jupyter lab            # or: python -m nbconvert --to notebook --execute --inplace 00_run_all.ipynb
```

The clone is about 0.6 GB. On Windows, clone into a short path (for example `C:\code\`), or run
`git config --global core.longpaths true` first. Some ReEDS input paths are about 110 characters
long, and Git fails with "Filename too long" when the full path passes 260 characters. Git LFS
fetches about 62 MB of ReEDS model inputs (shapefiles and supply-curve tables) that the analysis
does not read. If you only run the analysis, set `GIT_LFS_SKIP_SMUDGE=1` before cloning to skip
them. Creating the environment takes about 8 minutes. In PowerShell, `conda activate` works only
after you run `conda init powershell` once and open a new window. The Anaconda Prompt works without
it.

`00_run_all.ipynb` runs the whole chain in one cell, so `nbconvert` prints nothing until the chain
ends. The driver saves each notebook in place as soon as the notebook finishes. The driver also
records the runtime of each notebook in the notebook metadata under `nlpaper_run_all`. Use this
metadata to follow progress. If one notebook fails, fix the cause, set `SKIP_IF_EXECUTED = True` in
the driver, and run the driver again. The driver then skips the notebooks that already finished.

After a run, `git status` lists every executed notebook and the JSON metadata files that record the
run time and Git commit. On Windows, it can also list CSV files whose only change is the line ending.
The reason is that pandas writes CRLF there, and Git stores LF. `git diff` shows no change for those
files.

`environment.yml` pins the versions that produced the results (Python 3.12, numpy 1.26,
pandas 2.2, matplotlib 3.8, h5py 3.16, pyarrow 24). `requirements.txt` carries the same pins for pip.
The `pip install --force-reinstall` line replaces the numpy build of conda-forge with the PyPI wheel
of the same version, which is the build that produced the results. With the PyPI wheel, a clean run
reproduces every committed CSV, PNG and parquet file byte for byte. Only the run-metadata JSON files
(Git commit, run time) and the input fingerprints of notebook 13b change. With the build of
conda-forge, some elementary functions differ in the last bit. The clean run then still matches
every table that the paper prints. But a few exports differ at the last printed digit (for example
one 3-decimal share in a per-condition file of notebook 13b), and two figures differ in a few
anti-aliased pixels.

The notebooks set four BLAS (Basic Linear Algebra Subprograms) threads through `nlpaper.setup()`.
The fit of the requirement map in notebook 10 is the one step whose last digits depend on the thread
count, and its verification tolerance covers that. The composer sets the panel letters on composed
figures in Arial Bold. If Arial is absent, the composer uses Liberation Sans or DejaVu Sans instead
and prints one warning. The letters then differ from the published figures in shape only.

Windows note: activate the conda environment. Do not call its `python.exe` by path. Activation puts
the compiled libraries of the environment on `PATH`.

## Run order and what each notebook produces

The numbers give the dependency order, with four exceptions that `00_run_all.ipynb` encodes:

- 13a runs before 14, because 14 reads its five-anchor bills;
- 13a–14 run before 10, as in every earlier run;
- 17–19 run after 15;
- 16 runs last.

The runtimes are for the reference machine with four threads. A clean run on the same laptop, with
other work running, took up to three times longer for the long notebooks (03a 52 min, 03b 59 min,
13b 4.5–6.7 h, 14 32–57 min; about 9 h in total).

Paper items use the numbering of the final main text and Supplementary Information ("Supp." below).
Notebook 16 draws every Supplementary Figure and writes every table file. The "Produces" column names
the items whose data each notebook exports. In the notebook titles, ATB is the Annual Technology
Baseline of NLR, and NPV is the net present value.

| Notebook | Produces | Reads from | Runtime |
|---|---|---|---|
| 01 Monte Carlo cost engine | the 10,000-draw ensemble per target trajectory (`mc_perdraw.npz`, also shipped in the archive), percentile tables; data of Fig. 2b and Supp. Figs. 4 and 18; Supp. Tables 1 and 12 | ReEDS inputs | 0.5 min |
| 02 ATB basis and literature | the Fig. 1 panel; data of Supp. Figs. 1–3; Supp. Note 1 and Supp. Table 2 | 01 | 2.5 min |
| 03a NPV and mixed build | the probability that the SMR program costs less (by NPV); data of Supp. Figs. 7 and 8 (Supp. Note 2) | 01, `data/reeds_inputs` | 17 min |
| 03b Technology comparison and observation | data of Supp. Figs. 5, 6, 9 and 10; the claims table (Supp. Table 13, Supp. Note 2); the optimism-bias sweep | 01, 03a | 80 min |
| 04 Case selection | Supp. Table 15; checks the registration records against the casefiles | 01, 03a | 1.5 min |
| 05 Extract ReEDS outputs | `results/extracts/` | the archive (optional) | 10–40 min or 0.5 min |
| 05b Extract value panels | `results/extracts/value_panels/` (hourly prices, outputs and price setters for notebook 19) | the archive (optional), 05 | about 10 min or seconds |
| 06a Run tables, core batches | shadow prices by year, overbuild, trajectory gaps, delivery outcomes, calibration tables for smr100/step4/itcfb/itcfbm; consistency checks of the runs | 05 | 1 min |
| 06b Run tables, rate-design batches | the same for ratedesign/ratedesign2/batch2/batch3/mapanchor2; data of Supp. Figs. 11 and 12 | 05 | 2 min |
| 07 Required support | Table 1, the Fig. 2a panel; data of Supp. Fig. 11; Supp. Tables 3, 5, 17 and 18; the `t`-tables that every later notebook reads | 05, 06a, 06b | 1 min |
| 08 Market conditions | Supp. Table 19 and the data of the shape-survival figure that it cites | 06a, 07 | 0.5 min |
| 09 Credit feedback | data of Supp. Figs. 13 and 14; Supp. Table 6 | 05, 06a, 07 | 0.5 min |
| 13a Detection calibration | stages 1–2 of the detection analysis of an earlier SI draft; the final text cites no item from it | 06a, 06b, 07, 01 | 2 min |
| 13b Detection market conditions | stage 3 of the detection analysis and the six market conditions; the final text cites no item from it | 13a, 06a, 06b, 07 | 3 h |
| 14 Value of information | the value-of-information analysis of an earlier SI draft; the final text cites no item from it | 07, 13a, 13b, 01 | 40 min |
| 10 Requirement map | the Fig. 3 panel, the data of Fig. 4, Table 2; data of Supp. Figs. 20 and 21; Supp. Table 16; the test results (PASS or FAIL) of Supp. Note 3; Supp. Note 4 | 06b, 07, 01 | 5–11 min |
| 11 Market transfer | the data of Fig. 5; Supp. Table 10 | 05, 06b, 07, 10 | 1 min |
| 12 Flat credit | data of Supp. Fig. 12 | 06b, 11 | 1 min |
| 15 New plant value | data of Supp. Fig. 15; Supp. Table 7 | 05, 10, 11 | 0.25 min |
| 17 Referee value tests | valuation with foresight, the strike price, the capacity-weighted rate, market value by condition; data of Supp. Figs. 16, 17 and 19; Supp. Tables 9 and 11 | 05, 06a, 06b, 07, 10, 11, 15 | 1 min |
| 18 Map tests | the variance decomposition of the support requirement (Supp. Table 4) | 01, 06a, 07, 10 | 0.5 min |
| 19 Value mechanisms | the reasons why the market value of new SMRs falls; Supp. Table 8 | 05b, 06a, 07, 17 | 0.5 min |
| 16 Paper figures and tables | `results/figures/main`, every Supplementary Figure in `results/figures/si`, `results/tables` | all of the above | 0.5 min |

## Conventions

- Each step stores money in the dollar year that the step works in: 2022 dollars for the Monte Carlo
  engine, and 2024 dollars on the ReEDS side. The notebooks convert money at the point of display
  with `plotstyle.to2025(from_year)`, which reads the deflator table of the model. The paper reports
  2025 dollars.
- The notebooks use these terms:
  - A **cost sample** is one joint Monte Carlo draw of the uncertain cost inputs.
  - A **target trajectory** is the year-by-year capacity path of one deployment target.
  - The **shadow price** is the marginal value of the capacity-mandate constraint in ReEDS. It is the
    marginal system cost of one more MW of mandated nuclear capacity, that is, the support that the
    marginal mandated plant needs.
  - The **required ITC rate** is the uniform investment tax credit (ITC) rate that makes the
    mandated builds of one online year competitive without other support.

  Each notebook glosses the terms that it uses at their first use.
- The seeds are fixed and printed (Monte Carlo 20260715; detection stages 20260820 and 20260821;
  value of information 20260901 and 20260909). A rerun of a notebook on the same platform reproduces
  its exports exactly. Across platforms, the values agree to the precision that the paper prints.
- Every export keeps the internal name that the analysis used (`t09`, `m104`, `w01`, `b17`, …). The
  cell that writes an export carries that name as a tag. A reader can therefore trace a table or
  figure in the paper to the cell that made it. `results/tables/figure_map.csv` lists every paper
  item with its notebook, cells and files.
