# Version 1.0.0

*When Is a Delegated Agent Workflow Finished? Detecting Completion from Delayed Task Reports*

The release includes a discrete-event simulator, two hand-checkable schedules, a small-tree enumeration and a controlled Python task-group experiment. Eight stopping rules share the same 18,432 traces.

Run the commands in the [README](README.md) with Python 3.12. The full check compares nine generated files with the archived measurements. With reliable delivery and up to 48 ticks of delay, the arrival-order counter stopped early in 41 of 1,536 runs. The parent-first counter and recursive join avoided early stops in that condition.

Figure regeneration is optional and uses Matplotlib 3.10.8. The simulated tasks test execution completion. They do not test the quality of answers returned by a language model.
