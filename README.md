# Nuclear-learning target analysis fork of ReEDS

This repository is a fork of ReEDS 2.0, the Regional Energy Deployment System model of the National Laboratory of the Rockies (NLR, formerly NREL).
The fork adds two things to ReEDS.
First, it adds an endogenous nuclear cost-learning engine: nuclear capital costs fall as the model itself builds reactors.
Second, it adds a nuclear capacity-mandate constraint: the model must keep national nuclear capacity at or above a chosen deployment trajectory.
The author used the fork for the paper *Current statutory support cannot deliver US nuclear policy targets* (working title).
The `analysis/` folder reproduces the paper's figures and tables from the ReEDS outputs.

The upstream ReEDS README is kept unchanged in [`README_ReEDS.md`](README_ReEDS.md).
Read it for the model description, the installation steps and the upstream contact details.

**Upstream base.** The fork starts from upstream commit `1515f8a`.
That commit is ReEDS release 2026.04.15 plus upstream `main` through pull request #148 (2026-07-28).
The Git history of this repository keeps the upstream history below the fork commits.

## Contents

1. [The learning engine and the capacity mandate](#the-learning-engine-and-the-capacity-mandate)
2. [Switches the fork adds](#switches-the-fork-adds)
3. [Input files the fork adds](#input-files-the-fork-adds)
4. [How to run the paper's cases](#how-to-run-the-papers-cases)
5. [ReEDS outputs used in the paper](#reeds-outputs-used-in-the-paper)
6. [Analysis](#analysis)
7. [License, citation and author](#license-citation-and-author)

## The learning engine and the capacity mandate

### Where the engine runs

ReEDS solves one model year at a time when `timetype=seq` (sequential mode).
The fork inserts a Python step, `reeds/core/solve/nuclear_learning.py`, between those yearly solves.
`runreeds.py` schedules the step for every solve year, after `1_tc_phaseout.py` and before the GAMS solve.
The step reads the nuclear investment that ReEDS chose in earlier years.
The step then computes a learned overnight capital cost (OCC, the cost of a plant as if it were built overnight, without financing) and a learned construction duration.
The step writes both values to `outputs/nuclear_learning_data/nuclear_learning_<year>.gdx`.
`reeds/core/solve/3_solve_oneyear.gms` loads that file before `2_financials.gms` runs.
GAMS then replaces `plant_char0` and `cost_cap` (the OCC channel) and `ccmult` (the construction-financing multiplier, the duration channel) for `nuclear` and `nuclear-smr`.
After each solve, `reeds/core/solve/6_data_dump.gms` writes `cumulative_inv_<year>.gdx`.
That file holds the cumulative post-anchor nuclear investment and the cost values that GAMS actually applied.
The engine step of the next solve year reads that file.
The learning is therefore endogenous: the cost in year *t* depends on the builds that the model chose before year *t*.
The engine applies no learning before the anchor year (`GSw_NuclearLearning_AnchorYear`, default 2030).

The engine covers two technologies: large light-water reactors (`nuclear`) and small modular reactors (`nuclear-smr`, SMRs).
`runreeds.py` stops with an error if learning is on and `timetype` is not `seq`.
The engine also stops with an error if `GSw_WaterMain=1`.

### The cost-learning model

The engine implements the market-split learning model of Abou-Jaoude et al. (INL, their eq. 12) with a constant-elasticity-of-substitution (CES) generalization.
Each technology has *m* vendors with equal market shares (`GSw_NuclearLearning_Vendors`).
A vendor learns from its own units at the firm learning rate LR, the fractional cost reduction per doubling of experience (`GSw_NuclearLearning_LR_large`, `GSw_NuclearLearning_LR_smr`).
A vendor also learns from other firms' units at the reduced rate Ω·LR, where Ω is the cross-firm learning fraction (`GSw_NuclearLearning_Omega`).
The engine converts built megawatts to units with a representative unit size (`GSw_NuclearLearning_UnitSize_large`, `GSw_NuclearLearning_UnitSize_smr`).
With *N* post-anchor domestic units of a technology, the engine computes the OCC relative to the anchor cost as

```
OCC(t) / OCC_anchor = (o / o0)^b1 · (a / a0)^b2,    b1 = log2(1 − LR),  b2 = log2(1 − Ω·LR)
o = o0 + N/m                                    own-vendor experience index
a = a0 + (m − 1)/m · N + s · S_KV + x · N_other   cross-firm experience stock
```

The anchor cost is the ATB cost at the anchor year, or a user override (`GSw_NuclearLearning_BOAK_large`, `GSw_NuclearLearning_BOAK_smr`).
"BOAK" in the switch names denotes the anchor unit.
The anchor convention counts one completed first-of-a-kind unit plus the anchor unit itself (`N_BOAK_UNITS = 2` in the engine).
`S_KV` is a precomputed foreign experience stock.
Each foreign unit carries a cross-border friction weight θ derived from Kim & Verdolini, and `GSw_NuclearLearning_Spillover` (*s*) scales the whole stock.
The foreign stock enters the cross-firm channel only.
The engine lags the foreign stock by one year, so a unit teaches only after it exists.
`N_other` is the other technology's domestic unit count.
`N_other` enters only when `GSw_NuclearLearning_CrossTech=1`, and the fraction *x* scales it.
`GSw_NuclearLearning_Convention` chooses the experience base: a small base at the anchor (0) or the full historical stock (1).
The historical US stock counts toward large reactors only.
`GSw_NuclearLearning_CES_rho` sets how the own and cross-firm channels combine: 0 gives the Cobb-Douglas product above, 1 pools the channels additively, and negative values treat the channels as complements.

### The construction-duration model

The engine also shortens construction as vendors gain experience.
The engine uses the INL series-reduction curves (INL Fig. 18, stored in `inputs/nuclear_learning/inl_duration_curves.csv`).
A series is one two-unit plant.
The next build at zero post-anchor experience is series 2.
The series advances by one for every two own units per vendor, up to series 10.
`GSw_NuclearLearning_Dur_Lambda` interpolates between the optimistic curve (0) and the moderate curve (1).
The SMR duration is the large-reactor duration times `GSw_NuclearLearning_Dur_SMR_Ratio`, with a floor of `GSw_NuclearLearning_Dur_SMR_Floor` months.
`GSw_NuclearLearning_DurAnchorMode=ratio` instead keeps each technology's ReEDS default duration at zero experience and applies only the INL reduction ratio.
The engine converts the learned duration into `ccmult`, the interest-during-construction multiplier.
The conversion follows the ReEDS convention: the engine stretches the canonical spending schedule to the learned number of years and compounds it at the nominal construction interest rate.

### Verification built into the engine

The engine runs a self-test on every call.
The self-test checks the learning formula against analytic cases and worked examples.
`python reeds/core/solve/nuclear_learning.py check <run folder>` verifies a finished run.
The check confirms four things: the recorded experience matches the GAMS investment dump, GAMS applied the learned values, the cost multiplier never rises while experience grows, and prescribed demonstration builds appear as experience.
`runreeds.py` calls the check at the end of every learning-enabled run.

### The nuclear capacity mandate

`GSw_NuclearCapMandate` adds the constraint `eq_nuclear_cap_mandate(t)` in `reeds/core/setup/c_model.gms`.
The constraint requires the summed capacity of a chosen technology set to be at least a national trajectory in every model year.
`GSw_NuclearCapMandateScen` selects the trajectory file `inputs/nuclear_learning/nuclear_cap_trajectory_<scen>.csv`.
`GSw_NuclearCapMandateTechScen` selects the technology set: the whole nuclear group, SMRs only, or large reactors only.
The trajectory basis must match the technology set.
An SMR-only set pairs with the `_smr` trajectories, which count cumulative post-2030 additions.
A large-only set pairs with the `_large` trajectories, which include the existing fleet, because the constraint counts all vintages.
`GSw_NuclearCapMandate=2` also adds an upper bound, `eq_nuclear_cap_mandate_ub(t)`, so capacity follows the trajectory exactly.
ReEDS does not apply the constraint before the first year in which new nuclear can be built.
ReEDS also skips the constraint in production-cost mode.

The six trajectories are US deployment schedules from projections and policy targets: EIA AEO high, Abou-Jaoude, IAEA high, McKinsey, the COP28 tripling pledge, and the 2025 Executive Order (400 GW by 2050).
`inputs/nuclear_learning/US_SCHEDULES.csv` holds the schedules.
`inputs/nuclear_learning/_generate_cap_trajectories.py` converts the schedules to trajectory files in MW.

ReEDS reports the shadow price of the constraint in `outputs.h5`.
A shadow price is the change in the model objective when a constraint is tightened by one unit.
Here the shadow price is the extra annual payment per MW that the mandated nuclear capacity needs beyond its market revenue.
`reeds/core/terminus/report.gms` writes four parameters:

| Output key | Unit | Meaning |
|---|---|---|
| `nuclear_cap_price` | $/MW-yr | converted shadow price of the mandate floor |
| `nuclear_cap_price_raw` | objective $/MW | raw marginal of the floor, for audit |
| `nuclear_cap_price_ub` | $/MW-yr | converted shadow price of the equality-mode ceiling |
| `nuclear_cap_price_ub_raw` | objective $/MW | raw marginal of the ceiling, for audit |

The converted prices use the rental basis: `(1/cost_scale) · (1/pvf_onm(t)) · marginal`.
The paper's runs use `incentives_suffix=obbba_nonuclearitc`.
That incentive file is the OBBBA (One Big Beautiful Bill Act) policy set with the nuclear investment tax credit (ITC) set to zero.
Under that baseline, the shadow price of the mandate reads directly as the total support that new nuclear requires.

### Other model changes

- `reeds/core/solve/1_tc_phaseout.py`: `GSw_TCPhaseout_NuclearExempt=1` exempts nuclear technologies from the tax-credit phaseout.
- `reeds/input_processing/calc_financial_inputs.py`: for nuclear technologies with a uniform ITC, the script writes explicit energy-community rows. GAMS then applies the Section 50(c)(3) half-basis reduction, under which the depreciation basis falls by half the credit.
- `reeds/input_processing/recf.py`: the script returns an empty offshore-wind table when `GSw_OfsWind=0` (a general bug fix).
- `reeds/input_processing/runfiles.csv`: five rows copy the fork's input files into each run's `inputs_case/` folder.
- `reeds/inputs.py`: passes four learning switches to GAMS as compile-time macros.
- `runreeds.py`: schedules the engine, creates `outputs/nuclear_learning_data/`, runs the final `check`, and enforces `timetype=seq`.
- `reeds/core/setup/b_inputs.gms`: reads the trajectory, the mandate technology set and the learning override parameters.
- `reeds/core/terminus/report_params.csv`: registers the four shadow-price outputs.
- `cases.csv`: adds the switches below and accepts the fork's file suffixes (`mc_*` for plant characteristics, construction schedules, construction times and technology financials; `obbba_nonuclearitc` and its prefix variants for incentives).
- `inputs/plant_characteristics/years_until_endogenous.csv`: the values for `Nuclear` and `Nuclear-SMR` change from 8 to 6.
- `inputs/userinput/futurefiles.csv`: nine rows let the `hz_*_ext` cases run to 2055.

## Switches the fork adds

The table lists all 29 switches that the fork adds to `cases.csv`, with the descriptions copied verbatim.
ReEDS validates choices with an unanchored regular-expression match, so longer suffixes such as `obbba_rd_*` or `<scen>_smr_ext` pass as prefix matches.

| Switch | Description (from `cases.csv`) | Choices | Default |
|---|---|---|---|
| `GSw_TCPhaseout_NuclearExempt` | Exempt nuclear technologies (Nuclear, Nuclear-SMR) from the tax-credit phaseout (0=no; 1=yes). When 1, 1_tc_phaseout.py forces tc_phaseout_mult=1.0 for nuclear rows only, after the covered-year averaging; every other technology phases out exactly as before. Added for the ITC feed-back runs (cases_nuclearlearning_itcfb.csv): with safe_harbor=0 incentives rows, the stock phaseout scales a nuclear credit x0.75 at online 2034 and x0 from 2036, erasing the fed-back schedules where the mandate duals are largest. | 0; 1 | 0 |
| `GSw_NuclearLearning` | Turn on/off endogenous nuclear learning. When on, a between-years python script (reeds/core/solve/nuclear_learning.py) applies learned overnight capital cost and construction duration to nuclear/nuclear-smr. Sequential (seq) timetype only. | 0; 1 | 0 |
| `GSw_NuclearLearning_OCC` | Turn on/off the overnight capital cost (OCC) channel of nuclear learning (only has an effect when GSw_NuclearLearning=1) | 0; 1 | 1 |
| `GSw_NuclearLearning_Duration` | Turn on/off the construction-duration (interest-during-construction) channel of nuclear learning (only has an effect when GSw_NuclearLearning=1) | 0; 1 | 1 |
| `GSw_NuclearLearning_LR_large` | Firm-level learning rate for large nuclear (fractional OCC reduction per doubling of own-vendor experience) | float | 0.08 |
| `GSw_NuclearLearning_LR_smr` | Firm-level learning rate for nuclear-smr | float | 0.095 |
| `GSw_NuclearLearning_Omega` | Cross-firm learning fraction; other firms' units deliver learning at Omega*LR (Irwin & Klenow) | float | 0.3333 |
| `GSw_NuclearLearning_Vendors` | Number of equal-share vendors per nuclear technology (market split m; counted per technology) | int | 5 |
| `GSw_NuclearLearning_CrossTech` | If 1, each nuclear technology's builds enter the OTHER technology's cross-firm experience channel at the Omega rate (large<->smr domestic spillover): the other tech's own unit count scaled by CrossTech_x (2026-08-06 MC convention). If 0 the two technologies' domestic builds do not cross-teach. | 0; 1 | 0 |
| `GSw_NuclearLearning_CrossTech_x` | Cross-technology spillover fraction x: scales the other technology's domestic post-anchor builds (CrossTech=1) entering the cross-firm channel. Foreign units of both technologies are already inside the unsplit theta-weighted foreign stock, so x scales no foreign term. The MC notebooks draw x~U(0,0.30); 0.15 is the mean. | float | 0.15 |
| `GSw_NuclearLearning_CrossTech_x_ls` | Directional cross-technology spillover fraction x_ls: scales LARGE domestic post-anchor builds entering the SMR cross-firm channel (CrossTech=1). The MC draws are asymmetric (mc notebooks: X_IN_COL smr=x_ls, large=x_sl). Negative (the default) = inherit the symmetric GSw_NuclearLearning_CrossTech_x, so existing cases are unchanged. | float | -1 |
| `GSw_NuclearLearning_CrossTech_x_sl` | Directional cross-technology spillover fraction x_sl: scales SMR domestic post-anchor builds entering the LARGE cross-firm channel (CrossTech=1). Negative (the default) = inherit the symmetric GSw_NuclearLearning_CrossTech_x, so existing cases are unchanged. | float | -1 |
| `GSw_NuclearLearning_Spillover` | International knowledge-friction scale s applied to the precomputed theta-weighted foreign experience stock in the cross-firm channel (0=autarky; 1=the Kim & Verdolini ceilings). Theta*s is a structured prior on cross-border friction, not a spillover estimate: K&V normalize citation flows to the domestic inter-firm baseline, so theta prices only the extra national border on top of the firm wall (Omega). | float | 0 |
| `GSw_NuclearLearning_Convention` | Experience-base convention (0=tiny base per Abou-Jaoude 2OAK anchor; 1=full historical stock) | 0; 1 | 0 |
| `GSw_NuclearLearning_CES_rho` | CES channel-substitution order for the outer own/cross aggregation (0=Cobb-Douglas status quo; 1=additive pooled; negative=complements). The MC sweep set is the symmetric {-1; 0; 1} since 2026-08-06. Has no effect at Spillover=0 with CrossTech=0 (autarky-flat). | float | 0 |
| `GSw_NuclearLearning_AnchorYear` | Anchor year at which learned OCC equals the BOAK cost and after which post-anchor experience accumulates. No OCC learning is applied before this year. | N/A | 2030 |
| `GSw_NuclearLearning_BOAK_large` | BOAK anchor OCC override for large nuclear in 2022$/kW (0=use the ATB cost_cap at the anchor year) | float | 0 |
| `GSw_NuclearLearning_BOAK_smr` | BOAK anchor OCC override for nuclear-smr in 2022$/kW (0=use the ATB cost_cap at the anchor year) | float | 0 |
| `GSw_NuclearLearning_UnitSize_large` | Representative unit size for large nuclear in MW (used to convert built MW to units of experience) | float | 1000 |
| `GSw_NuclearLearning_UnitSize_smr` | Representative unit size for nuclear-smr in MW | float | 300 |
| `GSw_NuclearLearning_Dur_SMR_Ratio` | SMR construction duration as a fraction of the large-reactor duration at the same series position (Abou-Jaoude moderate 55/82 months). Applied in DurAnchorMode=absolute only. | float | 0.6707 |
| `GSw_NuclearLearning_Dur_SMR_Floor` | Minimum (NOAK) SMR construction duration in months (Abou-Jaoude advanced SMR). Applied in DurAnchorMode=absolute only; the large-reactor NOAK comes from the INL curves (36-50 months depending on Dur_Lambda). | float | 43 |
| `GSw_NuclearLearning_Dur_Lambda` | Duration scenario position in [0-1] interpolating the INL Fig. 18 optimistic (0: NOAK 36 months) and moderate (1: NOAK 50 months) LEVEL curves; affects both the transient and the long-run duration. | float | 0.5 |
| `GSw_NuclearLearning_DurAnchorMode` | How learned duration maps to financing. 'absolute'=INL Fig. 18 month levels (series 2 = next build = 70-88 months; NOTE this raises nuclear IDC above the ReEDS default until the series advances); 'ratio'=anchor the zero-experience duration at each tech's ReEDS default (no level shift) and apply the INL series-reduction ratio. | absolute; ratio | absolute |
| `GSw_NuclearLearning_ForeignScen` | Precomputed theta-weighted foreign experience trajectory (selects inputs/nuclear_learning/foreign_experience_{scen}.csv). The fb_* entries are the per-draw exact-u files for the ITC feed-back runs (generated by _generate_foreign_experience.py --u) | low; mid; high; fb_eia_p50; fb_aj_p50; fb_iaea_p50; fb_mck_p50; fb_cop28_p50; fb_eo_p50; rd_(eia\|aj\|iaea\|mck\|cop28\|eo)_d\d+ | mid |
| `GSw_NuclearCapMandate` | Nuclear CAPACITY mandate: force total nuclear capacity (standalone nuclear gen-side) to follow a national deployment trajectory. 0=off; 1=floor (capacity >= trajectory); 2=equality (also capped at the trajectory — can be infeasible if prescribed/existing capacity exceeds the scaled trajectory). Distinct from GSw_GenMandate, which constrains generation share. Not applied before new nuclear can be built (firstyear). | 0; 1; 2 | 0 |
| `GSw_NuclearCapMandateScen` | US nuclear deployment trajectory (selects inputs/nuclear_learning/nuclear_cap_trajectory_{scen}.csv; regenerated from inputs/nuclear_learning/US_SCHEDULES.csv - the single source of truth exported by analysis/notebooks/01_monte_carlo_cost_engine.ipynb - read as literal GW targets, minus a flat 3 GW to undo the base-year rounding of the 97 GW 2024 fleet to 100). 2050 national totals: eia_aeo_high 114.3 GW; abou_jaoude 131; iaea_high 169.3; mckinsey 197; cop28 297 (the tripling pledge launched at COP28, Dubai 2023; named cop29 in older runs); eo2025 397. ut_* are Utah shakedown diagnostics. {scen}_smr variants are the same schedules on an SMR-only ADDITIONS basis (cumulative post-2030 builds incl. license-based retirement backfill; existing fleet excluded) - pair them with GSw_NuclearCapMandateTechScen=smr. {scen}_large variants are large-only and FLEET-INCLUSIVE (the existing fleet's 80-yr-license path plus the same cumulative additions; the mandate counts all vintages, so an additions basis would be absorbed by the existing large fleet) - pair them with GSw_NuclearCapMandateTechScen=large. | abou_jaoude; iaea_high; cop28; eo2025; eia_aeo_high; mckinsey; ut_shakedown; ut_slack; ut_learn; abou_jaoude_smr; iaea_high_smr; cop28_smr; eo2025_smr; eia_aeo_high_smr; mckinsey_smr; abou_jaoude_large; iaea_high_large; cop28_large; eo2025_large; eia_aeo_high_large; mckinsey_large | abou_jaoude |
| `GSw_NuclearCapMandate_Scale` | Fraction of the national trajectory applied to the modeled region (the trajectories are national; set <1 for sub-national runs, e.g. ~0.01-0.05 for a single state). | float | 1 |
| `GSw_NuclearCapMandateTechScen` | Which technologies' capacity counts toward the nuclear capacity mandate (selects inputs/nuclear_learning/nuclear_cap_mandate_techs_{scen}.csv). nuclear = the whole nuclear group (large + SMR; pair with the total-capacity trajectories - the original behavior); smr = nuclear-smr only (pair with the {scen}_smr additions-basis trajectories; pairing the smr set with a total-capacity trajectory would demand the existing large fleet's capacity from SMRs); large = large nuclear only (pair with the {scen}_large fleet-inclusive trajectories - existing 80-yr fleet path + post-2030 additions; the mandate counts all vintages, so an additions-basis trajectory would be absorbed by the existing fleet). | nuclear; smr; large | nuclear |

## Input files the fork adds

The fork adds 1,052 input files (about 24 MB).
The per-world input files use the suffix `mc_<family>_<schedule>_<draw>`.
`<schedule>` is one of `eia` (EIA AEO high), `aj` (Abou-Jaoude), `iaea` (IAEA high), `mck` (McKinsey), `cop28` (COP28 tripling) or `eo` (2025 Executive Order).
`<draw>` is either a percentile (`p05` to `p95`) or a Monte Carlo draw index (`d<N>`).
Each world has four files with the same suffix:

- `inputs/plant_characteristics/nuclear_mc_<...>.csv` and `nuclear-smr_mc_<...>.csv` hold the OCC, FOM and VOM trajectories in 2022 dollars; `dollaryear.csv` registers each file.
- `inputs/financials/financials_tech_mc_<...>.csv` holds the technology financial parameters.
- `inputs/financials/construction_times_mc_<...>.csv` holds the construction durations; all worlds share `inputs/financials/construction_schedules_mc.csv`.

| Suffix family | Worlds | Meaning | Used by casefiles |
|---|---|---|---|
| `mc_smr100_<sched>_p{05,25,50,75,95}` | 30 | all-SMR program: joint Monte Carlo draws at five percentiles of program cost | smr100, step4, itcfb, itcfbm, ratedesign, ratedesign2, batch3 |
| `mc_large100_<sched>_p{05,50,95}` | 18 | all-large-reactor comparators | smr100 (p50), step4 (p05, p95) |
| `mc_rd_<sched>_d<N>` | 91 | rate-design worlds, run with learning on | ratedesign, ratedesign2, batch2, batch3 (5 worlds unused) |
| `mc_ma_<sched>_d<N>` | 36 | requirement-map anchor worlds, run with learning off | ratedesign2 |

Other added inputs:

| File or family | Count | Purpose |
|---|---|---|
| `inputs/nuclear_learning/US_SCHEDULES.csv` | 1 | the six deployment schedules (the single source of the trajectories) |
| `inputs/nuclear_learning/nuclear_cap_trajectory_<scen>[_smr, _large, _smr_ext].csv` | 27 | mandate trajectories on the total, SMR-additions and large fleet-inclusive bases, SMR trajectories extended to 2055, and the Utah test trajectories `ut_*` |
| `inputs/nuclear_learning/nuclear_cap_mandate_techs_{nuclear,smr,large}.csv` | 3 | mandate technology sets |
| `inputs/nuclear_learning/foreign_experience_{low,mid,high}.csv` | 3 | θ-weighted foreign experience stocks |
| `inputs/nuclear_learning/foreign_experience_fb_<sched>_p50.csv`, `foreign_experience_rd_<sched>_d<N>.csv` | 6 + 91 | per-world foreign stocks for the credit-feedback and rate-design worlds |
| `inputs/nuclear_learning/historical_stock.csv`, `inl_duration_curves.csv` | 2 | historical US and foreign stocks; INL duration curves |
| `inputs/nuclear_learning/_generate_cap_trajectories.py`, `_generate_foreign_experience.py` | 2 | generators of the trajectory and foreign-stock files |
| `inputs/financials/incentives_obbba_nonuclearitc.csv` | 1 | OBBBA with the nuclear ITC set to zero (the baseline of every paper run) |
| `inputs/financials/incentives_obbba_{itcfb_*, itcflat*, itcfbm*}.csv` | 20 | tax-credit schedules fed back into the model (credit-feedback runs) |
| `inputs/financials/incentives_obbba_rd_{fb,bd,hy,ax,bx,bm}_*.csv` | 194 | credit designs tested in the rate-design runs |
| `inputs/temporal/stressperiods_user_utshake.csv` | 1 | stress periods for the Utah smoke test |

The author ran the two generators, and the Monte Carlo notebooks that wrote the per-world files, in a development tree.
This repository ships their outputs as fixed inputs.
`analysis/` records how each world was selected.

## How to run the paper's cases

**Environment.** Install ReEDS as [`README_ReEDS.md`](README_ReEDS.md) describes: GAMS with a CPLEX license, Julia 1.12.1, Git LFS, and the `reeds` conda environment from `environment.yml`.
On Windows, activate the environment (`conda activate reeds`) before running.
Calling the environment's `python.exe` by path fails to load some libraries.

**Smoke test.** `cases_utshakedown.csv` holds five Utah-only cases.
Run them first to confirm that the installation and the fork's code work:

```
python runreeds.py -b utshake -c utshakedown
```

**Paper cases.** Launch a casefile with

```
python runreeds.py -b <batch> -c nuclearlearning_<suffix>
```

For example, `-c nuclearlearning_smr100` reads `cases_nuclearlearning_smr100.csv`.
`python runreeds.py -h` lists the other options, for example `-s` for a single case and `-r` for the number of simultaneous runs.
Every learning-enabled case needs `timetype=seq`; the casefiles already set it.
ReEDS writes each run to `runs/<batch>_<case>/`.
The model outputs are in `runs/<batch>_<case>/outputs/outputs.h5`.
The engine's per-year files are in `runs/<batch>_<case>/outputs/nuclear_learning_data/`.

NLR staff executed the production runs from these casefiles.
They returned the outputs as archives, and the author renamed each output file to `<prefix>_<case>_outputs.h5`.

| Casefile | Cases | What it tests | Output prefix in the archive | Files returned |
|---|---|---|---|---|
| `cases_nuclearlearning_smr100.csv` | 25 | required support for an all-SMR program under six schedules × three cost percentiles; six all-large comparators; one equality-mode case | `test1_` | 28 (25 + 3 pilot runs `smr100_eia_{lo,mid,hi}`) |
| `cases_nuclearlearning_step4.csv` | 120 | market sensitivities (gas price, load, renewable cost, transmission) and large-reactor p05/p95 comparators | `step4_` | 120 |
| `cases_nuclearlearning_itcfb.csv` | 19 | tax-credit schedules fed back into the model, with learning on and off | `itcfb_` | 19 |
| `cases_nuclearlearning_itcfbm.csv` | 24 | the smallest delivering credit (credits just below the fed-back schedules) | `itcfbm_` | 24 |
| `cases_nuclearlearning_ratedesign.csv` | 66 | credit designs over rate-design worlds with learning on; p25/p75 anchors; 2055-horizon cases | `rate_design_` | 66 |
| `cases_nuclearlearning_ratedesign2.csv` | 93 | requirement-map anchor worlds (learning off) and credit designs | `ratedesign2_` | 93 |
| `cases_nuclearlearning_batch2.csv` | 89 | flat and staged credit designs across worlds | `batch2_` | 89 |
| `cases_nuclearlearning_batch3.csv` | 151 | paired p25/p75 anchors across market worlds, a CO2-cap world, and flat 50% credits | `batch3_` | 149 |
| `cases_nuclearlearning_mapanchor2.csv` | 12 | fresh-draw test of the requirement map (gate GM3): two new cost samples per schedule, learning off, set aside from the map fit | `mapanchor2_` | 12 |
| `cases_utshakedown.csv` | 5 | installation smoke test (Utah only) | — | — |

Notes on the table:

- The batch3 casefile was launched as batch `sensitivity_analysis2` and delivered with the prefix `batch3_`.
- Two batch3 cases never returned: `smr100_eo_p75_demhi` and `smr100_iaea_p75_demhi`.
- One `batch2_` file (`bm_cop28_d9396_e2`) is a byte-identical copy of the batch3 re-run of that case.
- NLR delivered the mapanchor2 runs under the batch label `map1`; the author renamed each file to the registered prefix `mapanchor2_` without changing its bytes (the manifest's `note` column records each rename).

## ReEDS outputs used in the paper

The paper uses 600 ReEDS output files (39.6 GB) from nine casefiles.
The files are too large for Git, so they are archived on Zenodo: [doi:10.5281/zenodo.22968051](https://doi.org/10.5281/zenodo.22968051) (the record is uploaded and will be published with the paper; the DOI resolves once it is published).
The archive layout is `<batch>/<prefix>_<case>_outputs.h5`, with one folder per casefile; on Zenodo the batch folders are packaged as 79 zip files of about 530 MB (`<batch>_partNNofMM.zip`, eight run files each, stored uncompressed) that unzip into that layout, and `zip_contents.csv` says which run is in which zip.
A manifest (`manifest.csv`) lists every file with its batch, casefile, case, size and SHA-256 hash; the same manifest is committed as `analysis/data/reeds_outputs_manifest.csv`.
The archive also carries `mc_perdraw.npz`, the Monte Carlo cost ensemble that notebook 01 regenerates, so a reader can skip that step.
The analysis does not need the archive, because `analysis/` also ships reduced extracts of the outputs it reads.

## Analysis

[`analysis/README.md`](analysis/README.md) describes how to reproduce the paper's figures and tables.
It covers the environment, the run order and the two data modes (full archive or committed extracts).

## License, citation and author

This fork keeps the upstream BSD 3-Clause license in [`LICENSE`](LICENSE), including the copyright notice of the Alliance for Sustainable Energy, LLC.
The fork's own changes are released under the same license.
Neither NLR (formerly NREL) nor the Alliance for Sustainable Energy endorses this fork or its results.

[`CITATION.cff`](CITATION.cff) keeps the upstream ReEDS citation and adds an entry for this fork.
Please cite both ReEDS and the paper; the paper citation will be added on publication.

**Author:** Ethan Gallup, [affiliation], ORCID [0000-0001-8734-7856](https://orcid.org/0000-0001-8734-7856).
