# ratedesign batch registration

These three files are the fixed design record of the `ratedesign` batch (casefile
`cases_nuclearlearning_ratedesign.csv`, 66 runs). The rate-design notebook of the original working
analysis wrote them before the casefile of the batch was written. The files are copied here
unchanged.

- `u80_batch_spec.csv`: one row per credit run (48) and per horizon run (6). Each row gives these
  fields:
  - the block (envelope, boundary, hybrid, horizon);
  - the schedule and the draw index of the cost sample (one joint Monte Carlo draw of the uncertain
    cost inputs);
  - the expected outcome;
  - the test (column `gate`), and the margin and the target in rate points;
  - the cap;
  - the deficit years of the specification.
- `u81_run_schedules.csv`: the credit path of each of the 48 credit runs by build year
  (`rate_on_world`, the rate written to the incentives file of the run), with the overnight capital
  cost of the sample (`occ_world_kW`, 2024 $/kW).
- `u82_anchor_spec.csv`: the 12 p25/p75 mandate anchor runs with their draw indices.

Notebook `06b_run_tables_rate_design` reads these files for two purposes:

- to join the specification to the delivery outcomes;
- to check that the casefile, the incentives files and the plant-characteristics files encode the
  design.
