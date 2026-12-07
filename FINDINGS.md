# Findings

All 1,296 prospectively fixed authored cases were evaluated. Both the relaxed independent-load model and chain-constrained model are feasible in 720 cases and infeasible in 576. Adding precedence introduces no additional infeasibility in this cohort.

The selected relaxed optimum breaks the washer-before-dryer chain in 472 of 720 feasible cases. In 118 of those, another equally good relaxed optimum is chain-valid. In the remaining 354, no relaxed optimum respects the chain, and enforcing precedence strictly raises the weighted objective. The objective ties in 366 feasible cases. These are exact finite-cohort counts, not estimated population rates.

Default case 18: six-hour horizon, clear background, 2 kW capacity, one-hour transfer lag and balance weights (0.001,1). Relaxed starts (4,1,4) give 1,850 gCO2e and $4/5, objective 53/20, but dryer precedes washer completion. Chain starts (0,4,1) give 1,900 gCO2e and $4/5, objective 27/10. Exact objective penalty is 1/20. Earliest feasible control (0,3,0) has lower carbon, 1,800 g, but higher cost, $23/20, and objective 59/20. A better weighted score need not improve each physical quantity.

A separate slot-by-slot checker validates 43,056 feasible schedule records across 18 cached capacity/horizon/background state spaces, all optimal tie sets, exact totals and three planted corruptions. Same-environment replay is byte-identical. No empirical annual simulation, forecast experiment, OR-Tools run, new dependency discovery, fresh-environment reproduction or external review is claimed.

The paper already identifies appliance dependencies as a limitation. This study implements an explicit fixed transfer lag in a bounded offline formulation. It does not reproduce the original online heuristic or establish measured household savings. No first scientific run/check failure occurred; first outputs are preserved privately. Initial source-access failures (ACM403, unsupported GitHub JSON field) are acquisition failures, not scientific results. Manual QA gaps are listed in QUALITY.md.
