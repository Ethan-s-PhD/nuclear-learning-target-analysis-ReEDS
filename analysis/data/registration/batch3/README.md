# batch3 registration

These two files are the fixed design record of `batch3` (casefile
`cases_nuclearlearning_batch3.csv`, 151 runs set in advance, 149 returned). The batch-3 case-export
script of the original working analysis wrote them before the casefile of the batch was written (method
version 2.6). The files are copied here unchanged.

- `b3_run_spec.csv`: one row per run. Each row gives these fields:
  - the block (A1, A2: paired mandate anchor runs; B1, B2, B3: runs with a flat 50% credit; R: the
    re-run);
  - the market condition (column `world`: the base market or one of the alternative grid futures
    of the sensitivity runs);
  - the schedule, the percentile and the draw index;
  - the source casefile and the column that the run copies.
- `b3_predictions.csv`: the prediction of each block-B run, recorded before the runs (deliver,
  shortfall, or "from block A"), with its inputs.

The runs `smr100_eo_p75_demhi` and `smr100_iaea_p75_demhi` are in this record but never returned.
Notebook `06b_run_tables_rate_design` checks that exactly these two runs are missing.
