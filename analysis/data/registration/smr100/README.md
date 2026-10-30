# smr100 case-selection registration

These three files are the fixed record of which Monte Carlo draws became ReEDS cases. A case-export notebook of the original working analysis wrote them when it built the input files and the casefile `cases_nuclearlearning_smr100.csv`. The files are copied here unchanged.

- `selected_draws.csv`: the 18 priced cases `smr100_{target}_{p05|p50|p95}`. For each target trajectory (the year-by-year capacity path of one deployment target), the file holds the draws at the 5th, 50th and 95th percentile ranks of the discounted SMR program cost. The rank is `ceil(q * (N - 1))` of a stable sort over the 10,000 draws. Each row gives the index, the score and the full parameter row of the draw.
- `selected_draws_large.csv`: the six large-reactor comparator cases `large100_{target}_p50`. Each row is the draw at the 50th percentile rank of the discounted large-reactor program cost over the same 10,000 draws.
- `selected_draws_p25p75.csv`: the 12 anchor draws at the 25th and 75th percentile ranks of the SMR program cost. The author added them on 2026-09-04 by the same rule. The later batches (ratedesign, ratedesign2, batch2, batch3) reuse them.

Notebook `04_case_selection` regenerates all three files from `mc_perdraw.npz` and checks that the regenerated selection equals these records. The notebook never writes these files and never writes under `inputs/`.
