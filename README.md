# Laundry Chain

An exact saved-schedule desk based on GreenThrift by Phuthipong (Nikko) Bovornkeeratiroj, Walid A. Hanafy, David Irwin and Prashant Shenoy. Compare an independent-load relaxation, a washer-before-dryer chain and an earliest feasible control. Change signals, capacity, transfer gap, completion horizon and objective; inspect real saved timelines and export all optimal ties.

Across 1,296 authored cases, 720 are feasible. In 354 feasible cases, no relaxed optimum respects the chain and precedence raises the weighted objective. Another 118 have a chosen relaxed optimum that breaks the chain while another tied optimum respects it. Empty feasible sets remain empty. See FINDINGS.md for denominators, raw quantities and limits.

## Reproduce

Python 3.12 or later, standard library only. No model, GPU or external data service.

```sh
python3 check.py
python3 run.py
python3 check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

PROTOCOL.md and inputs.json were sealed before evaluation. The runner enumerates start tuples; the separate checker uses an hour-by-hour state search. It verifies 43,056 feasible schedule records, optimal tie sets, capacity, precedence and exact rational objective totals, and rejects three corruptions. Original same-environment replay matches the saved bytes. No fresh-environment or external-review claim.

This is a bounded offline formulation with authored signals and known jobs, not the paper’s online heuristic or empirical trace experiment. The source already identifies appliance dependencies. Alpha/beta units are retained: carbon grams and electricity dollars are not silently normalized. Source assets, private correspondence and execution history are excluded. See SOURCES.md, QUALITY.md and PUBLICATION_MANIFEST.json.
