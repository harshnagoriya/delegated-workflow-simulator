# When Is a Delegated Agent Workflow Finished?
Replication materials for the synthetic study of termination from delayed task reports. No API key, model, network access or private conversation data is required.

## Reproduce
Unzip this archive into a working directory and run the following from the directory containing this README. Use Python 3.11 or later for all experiments, including the task-group check. The bundled measurements were prepared with Python 3.12. Run these in a separate directory if you want to preserve the shipped CSV files.

    python simulate.py --out traces-regenerated.csv
    python -c "from pathlib import Path; assert Path('traces.csv').read_bytes()==Path('traces-regenerated.csv').read_bytes()"
    python analyze.py
    python check_small.py > exhaustive-regenerated.csv
    python witnesses.py
    python stress.py
    python dependence.py
    python runtime_check.py
    python diagnostics.py

To rebuild the two figures install matplotlib, then run python plot_results.py and python extra_figures.py. The numerical analysis uses only the Python standard library. Checksums in SHA256SUMS cover the supplied files except the checksum list itself; run sha256sum -c SHA256SUMS before regenerating anything. CSV files use the standard Python csv writer with CRLF record endings, while the exhaustive table was captured from print with LF endings.

## Experiments
- simulate.py builds rooted trees and a FIFO worker pool. observe creates delayed or lost OPEN/CLOSE records. decide consumes only those records, starts with one root, and scores eight first-declaration ticks. For a targeted replay, import workload(shape, size, seed, workers), channel_draws(shape, size, seed), observe(work, draws, jitter, loss, repeat), and decide(events). OPENs are reliable; only CLOSE transmissions can be lost. Duplicate deliveries have stable IDs.
- traces.csv contains 18,432 main rows, one per execution/channel configuration. shape, size, seed, workers, jitter, loss and repeat specify the complete replay; seed labels range from 0 through 63. truth is the latest local finish; deliveries counts delivered notices (including redundant copies); last_close is the first tick at which all unique CLOSEs have been observed. All policy columns are first-declaration ticks. Empty entries indicate that the required evidence never arrived or the policy never declared. Ticks are logical time.
- analyze.py reconstructs the main comparisons and writes summary.json. Rates use traces as denominators. The two paired percentile intervals resample whole seed labels (64 blocks, 10,000 draws, fixed bootstrap seed). Delay excludes both early and absent declarations. Report arrival times and task schedules are shared intentionally across comparison groups.
- check_small.py enumerates every increasing-label rooted tree through six nodes and all orders of distinct CLOSE records. exhaustive.csv counts cases where unordered balance declares before all evidence arrives (not necessarily before physical task completion). A separate independent oracle checks both structural monitors on every main trace against the full task-ID set.
- stress.py raises the delay bound to 192 while keeping the 1,536 execution schedules. This post hoc random sensitivity is separate from the main factorial design. stress.csv records truth and decision ticks. witnesses.py exports the two deterministic schedules in balance_witness.csv and quiet_witness.csv and checks their reported outcomes.
- coverage.png is the loss experiment figure. The curves use the independent-transmission model and the points use the measured frequency among 512 schedules per size.

- dependence.py writes dependence.csv. For each task a uniform random switch decides whether the repeat shares its first loss draw. Each transmission has marginal loss probability 0.03. The four dependence levels reuse the same workload and channel draws across levels. The 1,536 zero-dependence runs match the corresponding main runs. Columns give the number of missing unique terminal reports, the certificate indicator, the delay after true completion when a certificate exists, and the count of delivered events.
- runtime_check.py runs five Python tasks per workflow in one local asyncio.TaskGroup. It repeats four deterministic schedules 20 times each and writes delivered events and unfinished task IDs to runtime_events.csv. An empty last field means every registered task has finished. The mode named redeliver_parent releases the stored report after task B finishes. It delivers that report only once. These schedules check reproducibility of a specific event order and do not estimate a failure rate.
- diagnostics.py writes diagnostics.csv, stratifying reliable delayed delivery by topology, task count and other recorded dimensions. topology.png plots the physically early visible-set and unordered-counter declarations by topology.
- To look up Table 3 use the clean comparison in summary.json. For Table 4 sum certified in dependence.csv by size and rho. Figure 1 uses diagnostics.csv. Figure 2 compares the main size-specific counts with the independent-loss model.
