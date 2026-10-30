# ratedesign2 batch registration

These three files are the fixed design record of the `ratedesign2` batch (casefile
`cases_nuclearlearning_ratedesign2.csv`, 93 runs). A notebook of the original working analysis wrote
them before the casefile of the batch was written. The files are copied here unchanged.

- `m01_map_anchor_spec.csv`: the 36 anchor runs of the requirement map, `ma_{schedule}_d{draw}`. An
  anchor run is a ReEDS run at one cost sample (one joint Monte Carlo draw of the uncertain cost
  inputs) that the requirement map is fitted to. Each row gives the draw index and the full drawn
  parameter row of the cost sample.
- `m02_credit_run_spec.csv`: the 57 credit runs `ax_*`. Each row gives these fields:
  - the arm and the convention (fbB or fbC);
  - the cost sample;
  - the form (exact, capped_post2035, flat60) and the cap;
  - the test (column `gate`);
  - the prediction recorded before the runs;
  - the eligibility.
- `m04_offers.csv`: the offered credit path of each credit run by year (`offer_rate`), with the
  overnight capital cost of the sample (`occ_world_kW`, 2024 $/kW).

Notebook `06b_run_tables_rate_design` reads them. Batch 2 reuses the m04 offers of its three
learning-on control runs from ratedesign2.
