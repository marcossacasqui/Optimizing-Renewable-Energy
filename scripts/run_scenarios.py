"""Build and solve the six scenario-by-case runs of the paper with GLPK.

Usage (from any folder; needs Python 3.8+ and glpsol in PATH):

    python scripts/run_scenarios.py                     # all six runs
    python scripts/run_scenarios.py --case forzado --scenario 3
    python scripts/run_scenarios.py --build-only        # only write data files

Each run is written to run/<case>_<scenario>/ and compared with the published
file in results/. The files in data/ and results/ are never modified.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_PRICE = 14.75  # $/GJ, IMPOIL variable cost in mode 1
# scenario: (fuel-price factor, discount rate)
SCENARIOS = {1: (0.60, 0.05), 2: (0.80, 0.08), 3: (1.00, 0.08)}
CASES = ("forzado", "conveniente")
YEARS = 26


def build(case, scenario):
    """Return the solver data text for one case and scenario."""
    factor, rate = SCENARIOS[scenario]
    text = (ROOT / f"data/caso_{case}/data__caso_{case}.txt").read_text(encoding="utf-8")
    text, n = re.subn(
        r"^(PETROPERU IMPOIL 1 20\d\d) 14\.75$",
        lambda m: f"{m.group(1)} {BASE_PRICE * factor:.2f}",
        text, flags=re.M)
    if n != YEARS:
        sys.exit(f"Expected {YEARS} IMPOIL price rows in case {case}, found {n}")
    header = "param default 0.05 : DiscountRate :=\n"
    if text.count(header) != 1:
        sys.exit(f"DiscountRate block not found in case {case}")
    return text.replace(header, f"{header}PETROPERU {rate}\n")


def lines(path):
    return path.read_text(encoding="utf-8-sig").splitlines()


def cost(rows):
    return next(r.split(",")[1] for r in rows if r.startswith("Cost,"))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", choices=CASES)
    ap.add_argument("--scenario", type=int, choices=sorted(SCENARIOS))
    ap.add_argument("--build-only", action="store_true")
    args = ap.parse_args()
    if not args.build_only and not shutil.which("glpsol"):
        sys.exit("glpsol not found in PATH: install GLPK first")

    failed = False
    for case in [args.case] if args.case else CASES:
        for sc in [args.scenario] if args.scenario else sorted(SCENARIOS):
            out = ROOT / "run" / f"{case}_{sc}"
            (out / "results").mkdir(parents=True, exist_ok=True)
            (out / "data.txt").write_text(build(case, sc), encoding="utf-8")
            if args.build_only:
                print(f"{case} {sc}: wrote {out / 'data.txt'}")
                continue
            new = out / "results" / "SelectedResults.csv"
            new.unlink(missing_ok=True)
            print(f"{case} {sc}: solving (about 2 minutes)...", flush=True)
            with open(out / "glpsol.log", "w") as log:
                code = subprocess.run(
                    ["glpsol", "-m", str(ROOT / "model/model.txt"),
                     "-d", "data.txt", "-o", "solution.txt"],
                    cwd=out, stdout=log, stderr=subprocess.STDOUT).returncode
            if code or not new.exists():
                print(f"  FAILED, see {out / 'glpsol.log'}")
                failed = True
                continue
            a = lines(new)
            b = lines(ROOT / f"results/caso_{case}/SelectedResults__escenario_{sc}__caso_{case}.csv")
            diff = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
            same = cost(a) == cost(b)
            failed |= not same
            print(f"  cost {cost(a)} | published {cost(b)} | "
                  f"{'OK' if same else 'DIFFERENT'} | {diff} of {len(b)} lines differ", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
