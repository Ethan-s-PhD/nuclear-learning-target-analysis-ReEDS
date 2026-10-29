# mapanchor2 registration

These four files are the frozen design and prediction record of the `mapanchor2` batch (casefile
`cases_nuclearlearning_mapanchor2.csv`, 12 runs `mb_{schedule}_d{draw}`). The batch is the
fresh-draw test of the requirement map (gate GM3): twelve map anchors in cost samples that the map
was never fitted on, solved after the map was fixed. The working analysis's rate_design2 notebooks
wrote these files before the runs launched, and they are copied here unchanged.

- `m8a_fresh_anchor_spec.csv`: the 12 runs: schedule, pick (1 or 2), draw index, the selection
  quantile (0.25 or 0.75 of the predicted post-2035 maximum rate among the unused draws), and the
  full drawn parameter row of each cost sample.
- `m8b_fresh_anchor_predictions.csv`: the predicted required credit rate of each run in each build
  year on the v2.7 map, with its band (rate ± E7, the schedule's error band in rate points). This is
  the prediction that was registered before the casefile was emitted.
- `m9a_fresh_anchor_predictions_v28.csv`: the same 110 world-years re-predicted on the v2.8 map,
  with the v2.7 values beside.
- `m10a_fresh_anchor_predictions_v29.csv`: the same 110 world-years re-predicted on the v2.9 map
  (the map the paper uses), with the map inputs per world-year (overnight cost, construction years,
  fixed O&M, construction-financing multiplier) and the v2.8 and v2.7 values beside. Gate GM3 is
  scored on this table.

Notebook `06b_run_tables_rate_design` reads `m8a` to check the batch design. Notebook
`10_requirement_map` regenerates the v2.9 predictions from its own map, asserts that they equal
`m10a`, and scores GM3 against the solved rates. It scores the v2.8 and v2.7 predictions beside it;
it regenerates them from its v2.8 and v2.7 map forms where it can, and otherwise reads them from
these records.
