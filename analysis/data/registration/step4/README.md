# step4 case-selection registration

`selected_draws_large.csv` is the fixed record of which Monte Carlo draws became the large-reactor
comparator runs `large100_{target}_{p05|p50|p95}`. The step4 case-export notebook of the original
working analysis wrote the file on 2026-08-13. The notebook wrote it when it built the 12
`large100_*_p05/p95` columns of `cases_nuclearlearning_step4.csv`. The file is copied here
unchanged.

Each row is the draw at the 5th, 50th or 95th percentile rank of the discounted large-reactor
program cost over the 10,000 draws of `mc_perdraw.npz`. The row gives the index, the score and the
full parameter row of the draw. The `p50` rows repeat `../smr100/selected_draws_large.csv`, because
those runs are in the smr100 casefile.

Reader: notebook 13a (the detection calibration) reads the file in stage 1. Stage 1 uses it to check
the cost-based failure label on the large-reactor side.
