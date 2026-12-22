# mapanchor2 registration

These four files are the fixed record of the design and the predictions of the `mapanchor2` batch
(casefile `cases_nuclearlearning_mapanchor2.csv`, 12 runs `mb_{schedule}_d{draw}`). The batch is
the new-draw test of the requirement map. The requirement map is the fitted model that predicts the
required credit rate of a cost sample (one joint Monte Carlo draw of the uncertain cost inputs). The
new-draw test is a test on cost samples that the map was not fitted to (the SI calls it the
out-of-sample test, GM3). The batch holds twelve anchor runs in such cost samples. An anchor run is a
ReEDS run at one cost sample. ReEDS solved these runs after the map was fixed. Notebooks of the
original working analysis wrote these files before the runs started. The files are copied here
with their contents unchanged. On 2026-12-22 the files got new names: `new_draw` replaced
`fresh_anchor` in each name (for example, `m8a_new_draw_spec.csv` was `m8a_fresh_anchor_spec.csv`).

- `m8a_new_draw_spec.csv`: the 12 runs. Each row gives these fields:
  - the schedule and the pick (1 or 2);
  - the draw index;
  - the selection quantile (0.25 or 0.75 of the predicted post-2035 maximum rate among the unused
    draws);
  - the full drawn parameter row of the cost sample.
- `m8b_new_draw_predictions.csv`: the predicted required credit rate of each run in each build
  year on the v2.7 map, with its band. The band is the rate ± E7, where E7 is the error band of the
  schedule in rate points. This prediction was recorded before the casefile was written.
- `m9a_new_draw_predictions_v28.csv`: the same 110 sample-years, predicted again on the v2.8
  map, with the v2.7 values beside them.
- `m10a_new_draw_predictions_v29.csv`: the same 110 sample-years, predicted again on the v2.9
  map (the map that the paper uses). The file gives the map inputs per sample-year (overnight cost,
  construction years, fixed operation and maintenance cost (fixed O&M), construction-financing
  multiplier) and the v2.8 and v2.7 values
  beside them. Test GM3 is scored on this table.

Notebook `06b_run_tables_rate_design` reads `m8a` to check the batch design. Notebook
`10_requirement_map` does three things with these records:

1. It regenerates the v2.9 predictions from its own map and checks that they equal `m10a`.
2. It scores GM3 against the solved rates.
3. It scores the v2.8 and v2.7 predictions beside GM3. Where it can, it regenerates them from its
   v2.8 and v2.7 map forms. Otherwise it reads them from these records.
