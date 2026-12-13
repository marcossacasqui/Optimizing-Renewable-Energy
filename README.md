# Optimizing Renewable Energy: Oil Block 192 (OSeMOSYS)

Input parameters, model and results supporting the paper *"Optimizing Renewable Energy Integration in an Isolated Amazonian Oil Block Using OSeMOSYS: A Techno-Economic and Environmental Analysis"* (M. Sacasqui, J. Estrada).

## Structure

| Folder | Contents |
|---|---|
| `model/` | `model.txt`: OSeMOSYS model (GNU MathProg, version 2017_11_08) |
| `data/caso_forzado/` | Forced case (import-dependent): parameter workbook (`NOSTROMO__*.xlsx`) and solver data file (`data__*.txt`) |
| `data/caso_conveniente/` | Convenient case (partly self-supplied): same files |
| `results/caso_forzado/` | Scenario summary (`Resumen_Escenarios__*.csv`) and full results per scenario (`SelectedResults__escenario_N__*.csv`) |
| `results/caso_conveniente/` | Same files for the convenient case |
| `figures/` | `Figures_3-10.xlsx`: data and native charts for Figs. 3-10 of the paper |
| `scripts/` | `run_scenarios.py`: builds, solves and checks the six runs |

The two cases differ only in the domestic light-crude availability (`MINOIL2`).

## Scenarios and main results

Horizon 2026-2051. Total discounted cost in MM USD.

| Scenario | Fuel price | Discount rate | Forced | Convenient | PWRSOL (MW) | PWRSOL2 (MW) | CO2 (kt/yr) |
|---|---|---|---|---|---|---|---|
| 1 | -40% | 5% | 3124.18 | 2093.54 | 39.73 | 0 | 396.8 |
| 2 | -20% | 8% | 3047.38 | 1842.41 | 39.73 | 0 | 396.8 |
| 3 (base) | 0% | 8% | 3694.64 | 2168.86 | 44.83 | 0 | 394.5 |

Capacity factors: PWRSOL (solar PV, no storage) 24-h average 0.160; PWRSOL2 (solar PV + battery) flat 0.173.

## Reproducing the runs

Requirements: Python 3.8+ and [GLPK](https://www.gnu.org/software/glpk/) with `glpsol` in the PATH. The runs were verified with **GLPK 4.65**; each takes about 2 minutes.

```
python scripts/run_scenarios.py                            # all six runs
python scripts/run_scenarios.py --case forzado --scenario 3  # one run
```

The script writes each run to `run/<case>_<scenario>/` and compares it with the published file in `results/`. Other GLPK versions should give the same total cost, but annual PWRSOL generation may differ slightly because the dispatch of surplus solar output is cost-neutral (Section 3.3 of the paper).

### Running by hand

**The files in `data/` hold the 0% fuel price with a 5% discount rate, which is not one of the three published scenarios.** Edit a copy first:

| Scenario | `DiscountRate` | `IMPOIL` mode 1 price, all years ($/GJ) |
|---|---|---|
| 1 | 0.05 (unchanged) | 8.85 |
| 2 | 0.08 | 11.80 |
| 3 | 0.08 | 14.75 (unchanged) |

To set the 8% rate, add the line `PETROPERU 0.08` directly below `param default 0.05 : DiscountRate :=`. The model writes its CSV files to a `results` folder that must already exist in the working directory:

```
mkdir -p run/results
cd run
glpsol -m ../model/model.txt -d my_scenario_data.txt -o solution.txt
```

The total cost is on the `Cost` line of `run/results/SelectedResults.csv`.

### Parameter workbooks and data files

The `data__*.txt` files were written with [otoole](https://github.com/OSeMOSYS/otoole). The parameters can be read in the `PARAMETROS` sheet of the `NOSTROMO__*.xlsx` workbooks, but the runs use only the `data__*.txt` files: editing a workbook does not change a run.

## License

| Content | License |
|---|---|
| `data/`, `results/`, `figures/` and this README | [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE), © 2026 Marcos Sacasqui and Javier Estrada |
| `scripts/` | [Apache License 2.0](LICENSE-CODE), © 2026 Marcos Sacasqui and Javier Estrada |
| `model/model.txt` | [Apache License 2.0](LICENSE-CODE), © OSeMOSYS Forum steering committee; see the notice at the top of the file |

When using the data, please cite:

> Sacasqui, M. (2026). *Optimizing-Renewable-Energy: OSeMOSYS input parameters, scenario definitions, and results for Oil Block 192* [Data set]. GitHub. https://github.com/marcossacasqui/Optimizing-Renewable-Energy
