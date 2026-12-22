# nlpaper

`nlpaper` is the only code of the analysis outside the notebooks. The notebooks in
`analysis/notebooks` import it for these tasks:

- paths;
- the plot style;
- figure composition;
- extracts of the ReEDS outputs;
- the fit of the requirement map (the fitted model that predicts the required credit rate of a cost
  sample, that is, of one joint Monte Carlo draw of the uncertain cost inputs);
- the PRIS loader (PRIS is the Power Reactor Information System of the IAEA, the International
  Atomic Energy Agency);
- the check of the numbers that the text quotes.

The submodules load lazily, so `import nlpaper` alone imports no heavy dependency. Create the
environment from `analysis/environment.yml` (or `analysis/requirements.txt`) first.

**`paths`.** This module defines every location relative to the repository root `REPO`. The module
finds `REPO` by walking up from its own file to the folder that contains `analysis/nlpaper`. It names
`ANALYSIS`, `DATA`, `NOTEBOOKS`, `RESULTS`, `EXTRACTS`, `FIGS_MAIN`, `FIGS_SI` and `TABLES`.
`exports(nb)` creates and returns `results/exports/<nb>`. `casefile(batch)`, `reeds_inputs()` and
`deflator_path()` point into the ReEDS fork. `reeds_outputs()` returns the unpacked ReEDS output
archive. It reads the environment variable `NL_REEDS_OUTPUTS`, and its default is the sibling folder
`../nuclear-learning-reeds-outputs`. If the archive is absent, it returns None with a one-line
notice. `require(path, produced_by)` raises an error that names the notebook that produces a missing
file.

**`setup`.** Put `nlpaper.setup(threads=4)` in the first code cell of every notebook. The function
does four things:

1. It sets the BLAS, OpenMP, numexpr and numba thread variables (only where they are unset).
2. It limits the live thread pools with `threadpoolctl`.
3. It applies the plot style.
4. It prints one line with the Python, numpy, pandas and matplotlib versions and the thread count.

The results of the paper were produced with 4 threads. A different count can change the last digits
of least-squares results. The module is callable, so `nlpaper.setup.notebook_header(name, produces)`
reaches the optional header helper.

**`plotstyle`.** This module is the plot style of the analysis. It holds:

- palettes (`SCHED_C`, `COL`, `SENS_C`, `ACCENT`);
- the names that the figures show (`SCHED_SHORT`, `SCHED_LABEL`, `PCT_LABEL`, `PROGRAM_LABEL`);
- the type specification (`PAPER_FONT`, `fonts()`, `font_rc()`);
- `apply()`, `savefig()` and the panel letters;
- the unit-label rules `usd()`;
- the dollar-year multiplier `to2025(year)`, which reads the ReEDS deflator table.

The module is a port of the module of the original working analysis. The port changes no colour,
label or size. Only `plotly_layout` was dropped. `resolve_font(family, weight)` finds a font through
the font manager of matplotlib.

**Font note.** Figures render in the default matplotlib font, DejaVu Sans, on every machine. Only
the panel letters that `compose` stamps use Arial Bold. Where Arial is not installed (most Linux
machines), `resolve_font` uses Liberation Sans Bold instead, which has the metrics of Arial, or
DejaVu Sans Bold. It then prints one warning. The composed figures are then not pixel-identical to
the figures of the paper. For pixel identity, install Arial (for example the
`ttf-mscorefonts-installer` package).

**`compose`.** `compose(rows, out, letters=..., center=..., letter_pt=...)` pastes source PNGs at
their native pixel size into one multi-panel figure and stamps panel letters. The lettering rule of
the analysis holds:

- The letters are unique and continuous across the composed page.
- A source that has its own letters carries its final letters. Pass a blank entry in `letters` for
  it.

The module also holds the small helpers for paper figures: `show_panel`, `source_ref`, `caption`,
`write_captions`, `table`, `savefig` and `to2024`.

**`h5io`.** Only notebook 05 opens ReEDS `outputs.h5` files. `read_key(h5path, key)` turns one
report group into a DataFrame exactly as the original analysis did:

- byte-string columns decode to `str`;
- `Value` stays float;
- `t` / `allt` become `int`.

`run_file(batch, case)` locates a run in the archive (`<batch>/<prefix><case>_outputs.h5`). The
prefix is `test1_` for smr100, `step4_` for step4, `rate_design_` for ratedesign, and `<batch>_` for
the other batches. The smr100 pilot runs are in `smr100/pilots/`. `cases(batch)` reads the casefile
columns. `extract(spec)` applies `data/extract_spec.csv` and writes
`results/extracts/<batch>/<key>.parquet` (pyarrow, zstd) plus `manifest.csv`. Every later notebook
calls `load(batch, key)`, and `available(batch)` lists the extracted keys. Some runs lack a key (the
batch-3 CO2-cap runs have no `nuclear_cap_price`), and some runs never returned. `extract` records
both cases as missing, and neither case stops the extraction. The extracts manifest also records
`pilot_cases`, the smr100 pilot runs that an extract includes.

`data/extract_spec.csv` has one row per extracted key. Its columns are:

- `batches`: a semicolon list or `all`.
- `tech_filter`: blank, or a regex matched in full against the tech column `i` (`col=regex` targets
  another column).
- `aggregate_to`: one of these values:
  - blank;
  - `national` (sum over region `r`);
  - `sum:<col>;<col>`;
  - `mean:<col>;<col>` (mean of the rows present);
  - `national_except:<regex>` (rows whose `i` matches keep every dimension; all other rows are summed
    over `r` and carry `r = "national"`).
- `dims_kept`: blank, or a semicolon list of dimensions to keep (Value is summed over the others).

Three example rows:

```
cap_new_ann,all,nuclear|nuclear-smr,national,,national nuclear build by year
nuclear_cap_price,all,,,,shadow price of the nuclear mandate (absent in runs without an active mandate)
systemcost,smr100;step4,,,,full system cost table
```

**`mapfit`.** This module holds the model families of the requirement map (M00, M0, M1, M2 and the
later map versions v2.7 to v2.9) and their leave-one-out machinery. Notebook 10 uses the module. A
leave-one-out test fits the map without one anchor run (a ReEDS run at one cost sample that the map
is fitted to) and then predicts that run. The code is a verbatim
copy of the module that the original analysis fixed before the runs. It holds no data.

**`pris_loader`.** This module holds helpers that turn IAEA PRIS / RDS-2 unit data into three inputs
of the cost engine (notebooks 01 and 02):

- the retirement schedule;
- the committed pipeline;
- the panel of construction durations.

The module is a shim. It loads `inputs/nuclear_learning/pris_loader.py`, the loader that the ReEDS
input generators also use, so the notebooks and the generators share one copy of the code.

**`numbers`.** This module is the resolver of the numbers in the text. The draft marks each quoted
number with a token such as `{m10c:eo:monetized:3pt:p05|p50|p95:2025$}`. `resolve(token, file_map)`
returns the raw export values and the rendered string. `render_all(tokens, file_map)` returns a
table with token, source file, filter, raw and rendered. The module docstring gives the token
grammar and the rounding rules. `python -m nlpaper.numbers --m10c ... --m102c ... --b17 ... --json ...`
runs a self-test against a token file.
