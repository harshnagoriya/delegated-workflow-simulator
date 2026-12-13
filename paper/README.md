# When Is a Delegated Agent Workflow Finished? Detecting Completion from Delayed Task Reports

Harsh Sanjaykumar Nagoriya and Sushma Chowdary Mallampati

[Author manuscript](delegated-public.pdf), 7 pages. The public copy omits the contact footnote. The arXiv submission stamp is a temporary tracking number. This copy does not establish an arXiv announcement or journal publication.

## From an early stop to the full simulation

A child can finish before the supervisor learns that the parent created it. Counting a completion too early can make the outstanding balance reach zero while a worker is still running.

| Manuscript | Files to inspect |
| --- | --- |
| Table I. Eight stopping rules | [Simulator](../study/simulate.py) |
| Table II. The five-task execution | [Event trace](../study/balance_witness.csv) and [witness generator](../study/witnesses.py) |
| Table III. Reliable delivery with a maximum delay of 48 ticks | [Individual traces](../study/traces.csv), [analysis](../study/analyze.py) and [summary](../study/summary.json) |
| Table IV. Dependence between transmissions | [Generator](../study/dependence.py) and [observations](../study/dependence.csv) |

The 147,456 policy evaluations reuse the same 18,432 traces. Eight rules observe each trace. A correct termination decision concerns outstanding work, not the quality of an agent’s answer.

[Return to the code and run instructions](../README.md) · [BibTeX](citation.bib) · [Repository citation](../CITATION.cff)
