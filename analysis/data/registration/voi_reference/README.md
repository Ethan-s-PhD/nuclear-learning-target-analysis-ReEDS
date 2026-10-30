# Reference outputs for the value-of-information tests G0 and G1

These four files are the outputs of an earlier, independent implementation of two parts of the
analysis: the five-anchor requirement map and the stage-3 cost observer. The requirement map is the
fitted model that predicts the required credit rate of a cost sample (one joint Monte Carlo draw of
the uncertain cost inputs). The implementation was the `rate_design` notebook of the original
working analysis, in its five-anchor variant, executed on 2026-09-23. The files are copied here
unchanged. No notebook in this repository regenerates them, and no result of the paper is read from
them.

The files exist for one reason. Notebook `14_value_of_information` derives the requirement map and
the observer again from scratch. Its tests G0 and G1, fixed in advance, check that new derivation
against an implementation that was written separately. The rows G0 and G1 of the table of test
results (`results/exports/14/p90_verdict.csv`, Supplementary Note 3) therefore stay reproducible only
if these references ship with the code. This is a deliberate exception to the rule that the analysis
regenerates every computed quantity.

- `u01_per_world_requirements_5a.csv`: the required credit scale f* per cost sample and target
  trajectory (rounded to 4 decimals), with its binding online year and the upper-clamp flag (60,000
  rows). Test G0 requires that the new derivation gives f* within 1.5e-4, and identical binding years
  and clamp flags.
- `u51_feasibility_mask_5a.csv`: per online year, the share of samples above the statutory ceiling.
  The file also gives the share of samples that are not credit-feasible after the 2035 and 2033
  windows, per band end and ceiling. Test G0 requires exact agreement (1e-9).
- `u52_demonstration_gap_5a.csv`: the percentiles and the mean of the dollar gap above the ceiling
  within the 2035 and 2033 windows. Test G0 requires exact agreement (1e-9).
- `u10_ci_curves_5a.csv`: the median posterior widths of the observer (f* and the SMR learning rate,
  5 to 95%) and the median effective sample size, per observation and noise level. The file includes
  the true sample and uses seed 20260901. Test G1 requires agreement to the stored rounding.
