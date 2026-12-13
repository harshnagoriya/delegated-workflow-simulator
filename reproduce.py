"""Regenerate the workflow study from source and compare to frozen outputs."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
STUDY = ROOT / "study"
OUTPUTS = ("traces.csv", "summary.json", "exhaustive.csv", "balance_witness.csv",
           "quiet_witness.csv", "stress.csv", "dependence.csv",
           "runtime_events.csv", "diagnostics.csv")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_originals():
    for line in (STUDY / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        if digest(STUDY / name) != expected:
            raise SystemExit(f"Archive checksum mismatch: {name}")


def execute(work, name, *options):
    print("Running", name, flush=True)
    return subprocess.run([sys.executable, "-E", "-B", name, *options],
                          cwd=work, check=True, stdout=subprocess.PIPE,
                          text=True).stdout


def compare(work, names):
    for name in names:
        # Text mode tolerates platform-specific line endings on Windows.
        if (work / name).read_text() != (STUDY / name).read_text():
            raise SystemExit(f"Regenerated output differs: {name}")
        print("PASS", name)


def reproduce(work, quick, figures):
    # No reference CSV or JSON is available to the experiment scripts.
    for src in STUDY.glob("*.py"):
        shutil.copyfile(src, work / src.name)
    execute(work, "witnesses.py")
    execute(work, "runtime_check.py")
    if quick:
        compare(work, ("balance_witness.csv", "quiet_witness.csv", "runtime_events.csv"))
        print("Quick check passed. The full experiment was skipped.")
        return
    execute(work, "simulate.py")
    execute(work, "analyze.py")
    (work / "exhaustive.csv").write_text(execute(work, "check_small.py"))
    for name in ("stress.py", "dependence.py", "diagnostics.py"):
        execute(work, name)
    compare(work, OUTPUTS)
    stats = json.loads((work / "summary.json").read_text())
    print(f"{stats['rows']:,} traces, {stats['decisions']:,} stopping-rule evaluations")
    print("Early stops, maximum delay 48 ticks, no loss or repeat:")
    for rule, row in stats["clean"].items():
        print(f"  {rule:10} {row['early']:4} / {row['n']}")
    with (work / "dependence.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["size"] == "255"]
    for rho in ("0", "0.25", "0.5", "1"):
        group = [int(r["certified"]) for r in rows if r["rho"] == rho]
        print(f"255 tasks, retry dependence {rho}: {sum(group)} / {len(group)} certified")
    if figures:
        for script, output in (("extra_figures.py", "topology.png"),
                               ("plot_results.py", "coverage.png")):
            execute(work, script)
            if not (work / output).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
                raise SystemExit(f"Invalid PNG: {output}")
            msg = "identical bytes" if digest(work / output) == digest(STUDY / output) else "rendering differs"
            print(f"Rendered {output} ({msg})")
    print("All nine numerical and event files match the archive.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="run witnesses and local task groups only")
    parser.add_argument("--figures", action="store_true", help="also render figures with Matplotlib")
    parser.add_argument("--out", type=Path, help="keep outputs in a new directory")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("Use Python 3.11 or later. Reference runs used 3.12.")
    if args.quick and args.figures:
        parser.error("Figures require a full run.")
    verify_originals()
    if args.out:
        if args.out.exists():
            parser.error("--out must name a new directory")
        args.out.mkdir(parents=True)
        reproduce(args.out.resolve(), args.quick, args.figures)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            reproduce(Path(tmp), args.quick, args.figures)


if __name__ == "__main__":
    main()
