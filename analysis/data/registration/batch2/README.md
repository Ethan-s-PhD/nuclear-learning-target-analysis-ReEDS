# batch2 registration

These three files are the fixed design record of `batch2` (casefile
`cases_nuclearlearning_batch2.csv`, 89 runs). A notebook of the original working analysis wrote them
before the casefile of the batch was written (method version 2.5 and its amendment of 2026-09-11).
The files are copied here unchanged.

- `m50_b2_run_spec.csv`: one row per run. Each row gives these fields:
  - the block (S statute, K learning-on control, R1 map margin);
  - the form (flat50, grants50, exact, map_plus_1e6, map_plus_2e6);
  - the cost sample (one joint Monte Carlo draw of the uncertain cost inputs);
  - the window and the excess after the window;
  - the prediction recorded before the runs;
  - the control run of each statute run.
- `m51_b2_offers.csv`: the offered credit path of each run by year (`offer_rate`, `status`), with
  the overnight capital cost of the sample (`occ_world_kW`, 2024 $/kW).
- `m41b_b21_offers.csv`: the offers of the map-plus form for the ten new R1 cost samples. This file
  is the source of the R1 rows of m51, including the two 2031 cells clipped at 0.95.

Notebook `06b_run_tables_rate_design` reads them. Batch 3 reuses m50/m51 for its copies of the
flat-credit runs.
