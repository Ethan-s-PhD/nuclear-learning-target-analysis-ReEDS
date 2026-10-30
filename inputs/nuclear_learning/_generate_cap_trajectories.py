"""
Generate the national nuclear capacity mandate trajectories used by
GSw_NuclearCapMandate (eq_nuclear_cap_mandate in reeds/core/setup/c_model.gms).

ONE SOURCE FOR THE VALUES: this script reads US_SCHEDULES.csv (in this folder).
The Monte Carlo notebook (analysis/notebooks/01_monte_carlo_cost_engine.ipynb) exports
that file. Do not edit schedule values here or in the trajectory CSVs. Edit the
notebook's US_SCHEDULES definition, then run both again.

The script reads the schedule values as literal GW targets (e.g. the 2025 Executive Order (EO) is
literally 400 GW by 2050; the COP28 (UN climate conference) tripling pledge ~300 GW). The base-year
"100" is the actual 97 GW 2024 fleet rounded up. So a flat -3 GW offset removes
that rounding, and the script does not rescale the stated targets multiplicatively.
Output files are in MW of total national nuclear capacity (existing + new,
net-path basis) with a GAMS-comment header, because b_inputs.gms $includes them
directly into nuclear_cap_trajectory(allt).

The script writes each schedule on three bases:
- nuclear_cap_trajectory_{scen}.csv      -- total national nuclear capacity
  (existing + new); pair with GSw_NuclearCapMandateTechScen=nuclear.
- nuclear_cap_trajectory_{scen}_smr.csv  -- SMR-ONLY ADDITIONS (small modular reactors): cumulative
  post-2030 gross builds. These are the schedule's net increments plus the
  license-based (80-yr) replacement of retiring units of the existing large fleet.
  They use the same PRIS (IAEA reactor database) unit data and the same arithmetic as GW_ADD in the
  Monte Carlo notebook (which checks these files against its own values);
  pair with GSw_NuclearCapMandateTechScen=smr.
- nuclear_cap_trajectory_{scen}_large.csv -- LARGE-ONLY, FLEET-INCLUSIVE:
  the existing fleet's 80-yr-license path PLUS the same cumulative post-2030
  gross additions as the _smr basis; pair with
  GSw_NuclearCapMandateTechScen=large. This basis cannot use the additions file
  because eq_nuclear_cap_mandate counts ALL vintages of the mandate techs.
  The existing ~97 GW large fleet would then meet an additions-only floor by
  itself, and the mandate would force no builds for roughly the first decade.

Rerun with:  python inputs/nuclear_learning/_generate_cap_trajectories.py
(the _smr variants need pandas; pris_loader.py and rds2_2025_units.csv sit in this folder)
"""
import csv
import os
import sys

OFFSET_GW = 3.0   # schedule base year lists 100 for the actual 97 GW 2024 fleet
US_GW_2024 = 100.0 - OFFSET_GW   # existing large fleet in the base year (PRIS basis)
US_LICENSE_LIFE = 80.0   # license-based retirement of the existing fleet (as in the notebooks)
ANCHOR = 2030            # no mandated additions at or before the anchor year


def read_schedules(path):
    """Read US_SCHEDULES.csv: '#'-comment header, then year,scen1,scen2,... rows."""
    with open(path, newline="") as f:
        rows = [r for r in csv.reader(f) if r and not r[0].startswith("#")]
    header, data = rows[0], rows[1:]
    scens = header[1:]
    years = [int(r[0]) for r in data]
    return years, {scen: [float(r[j + 1]) for r in data] for j, scen in enumerate(scens)}


def us_retirement_flow_gw(here, years):
    """GW of the existing US fleet retiring per model year (PRIS units, 80-yr license life),
    identical to the Monte Carlo notebook's US_RET."""
    import pandas as pd
    mc_dir = os.path.abspath(here)
    sys.path.insert(0, mc_dir)
    import pris_loader as pl
    units = pl.load_units(os.path.join(mc_dir, "rds2_2025_units.csv"))
    fleet = units[units["status"] == "operational"]
    return pl.retirement_schedule(fleet, pd.Index(years), lifetime_years=US_LICENSE_LIFE,
                                  region="US").to_numpy()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    years, schedules = read_schedules(os.path.join(here, "US_SCHEDULES.csv"))
    us_ret = us_retirement_flow_gw(here, years)
    for scen, idx in schedules.items():
        assert len(idx) == len(years), (scen, len(idx))
        lines = ["*t,MW"]
        for y, v in zip(years, idx):
            lines.append(f"{y},{round((v - OFFSET_GW) * 1000.0, 1)}")
        path = os.path.join(here, f"nuclear_cap_trajectory_{scen}.csv")
        with open(path, "w", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        print(f"wrote nuclear_cap_trajectory_{scen}.csv "
              f"(2050 = {idx[-1] - OFFSET_GW:.1f} GW national)")

        # Cumulative additions series (== cumsum(GW_ADD) in the notebooks):
        # schedule net increments + retirement replacement, zero through the anchor year
        cap = [v - OFFSET_GW for v in idx]
        cum, cum_add, cum_ret = 0.0, [], []
        for j, y in enumerate(years):
            dnet = cap[j] - cap[j - 1] if j else 0.0
            flow = max(0.0, dnet + us_ret[j]) if y > ANCHOR else 0.0
            cum += flow
            cum_add.append(cum)
            cum_ret.append(us_ret[j] + (cum_ret[-1] if j else 0.0))

        # SMR-only additions basis
        lines_smr = ["*t,MW"] + [f"{y},{round(c * 1000.0, 1)}"
                                 for y, c in zip(years, cum_add)]
        path = os.path.join(here, f"nuclear_cap_trajectory_{scen}_smr.csv")
        with open(path, "w", newline="\n") as f:
            f.write("\n".join(lines_smr) + "\n")
        print(f"wrote nuclear_cap_trajectory_{scen}_smr.csv "
              f"(2050 = {cum:.1f} GW of cumulative SMR additions)")

        # Large-only, FLEET-INCLUSIVE basis: existing 80-yr-license fleet path
        # + the same additions (the mandate counts all vintages of the tech set)
        lines_large = ["*t,MW"] + [
            f"{y},{round((US_GW_2024 - r + c) * 1000.0, 1)}"
            for y, r, c in zip(years, cum_ret, cum_add)]
        path = os.path.join(here, f"nuclear_cap_trajectory_{scen}_large.csv")
        with open(path, "w", newline="\n") as f:
            f.write("\n".join(lines_large) + "\n")
        print(f"wrote nuclear_cap_trajectory_{scen}_large.csv "
              f"(2050 = {US_GW_2024 - cum_ret[-1] + cum:.1f} GW large fleet+additions)")


if __name__ == "__main__":
    main()
