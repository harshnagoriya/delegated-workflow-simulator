# Delegated workflow simulator

[**Read the revised author manuscript**](paper/delegated-public.pdf) · [Study guide](paper/README.md) · [BibTeX](paper/citation.bib) · [DOI](https://doi.org/10.5281/zenodo.25222864)

A supervisor can receive two reports from subtasks before it hears that their parent created them. A simple counter can then reach zero while another worker is still running.

Replication materials for *When Is a Delegated Agent Workflow Finished? Detecting Completion from Delayed Task Reports* by Harsh Sanjaykumar Nagoriya.

## Try the failure case

Use Python 3.12. The numerical checks use the standard library and run offline.

```sh
python reproduce.py --quick
```

In the [five-task trace](study/balance_witness.csv), the root reports two children at tick 2. The grandchildren finish at ticks 6 and 8. Counting their reports immediately makes the balance zero at tick 8. The remaining worker finishes at tick 20. The delayed parent report arrives at tick 21, when the parent-first rule and recursive join both certify completion. The quick check also runs 80 controlled local task groups and a counterexample to a fixed quiet period.

## Run the full study

```sh
python reproduce.py --out results
```

Choose a new folder or omit `--out results` for a temporary run. The runner checks the frozen archive, copies only the Python scripts to the working directory, regenerates nine data files and compares them to the originals, allowing platform line-ending differences. A mismatch stops the run. The [study notes](study/README.md) describe the individual scripts. Run those directly only on a copy since some overwrite their outputs.

Four tree shapes, three sizes, two worker counts and 64 seed labels produce 1,536 schedules. Replaying each schedule under 12 reporting conditions gives 18,432 traces. Each trace is evaluated with eight stopping rules, giving 147,456 evaluations. The rules share the same events in each trace.

| Rule | Early stops among 1,536 schedules with reliable delivery and up to 48 ticks of delay, one send |
|---|---:|
| Visible set empty | 531 |
| Arrival-order balance | 41 |
| Parent-first balance | 0 |
| Recursive join | 0 |

See [summary.json](study/summary.json) for all eight rules. In [dependence.csv](study/dependence.csv), 394 of 512 workflows with 255 tasks were certified after one independent retry at 3% loss. That number fell to 64 when each retry had a 25% chance of sharing its first transmission's loss outcome.

The [small-tree enumeration](study/check_small.py) tests all arrival orders on increasing-label trees through six nodes. The [task-group experiment](study/runtime_check.py) uses completion callbacks and controlled event order. These checks address when execution ends. They cannot establish whether a worker returned a correct answer. Assumptions include a finite rooted tree, truthful child counts and no new children after a task closes.

## Optional figure regeneration

In a separate Python 3.12 environment, run the following commands.

```sh
python -m pip install -r requirements-figures.txt
python reproduce.py --figures --out figure-run
```

The numerical checks run first. Both plots are then written as PNGs. Fonts and rendering libraries can change the image bytes. The original run and the bundled checks are designed for Python 3.12. The GitHub workflow runs the numerical checks without installing plotting packages.

![Early declarations by task-tree shape](study/topology.png)

![Certification frequency by task count and number of transmissions](study/coverage.png)

## Citation and verification

See the [version 1.0.0 notes](RELEASE_NOTES.md) for the scope of this dataset and its replay code. Use [CITATION.cff](CITATION.cff) for attribution and include the Git commit in any report of a reproduction attempt. The [checksum manifest](SHA256SUMS.txt) covers all tracked files except itself.
