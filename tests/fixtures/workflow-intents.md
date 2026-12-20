# Smart Workflow Generator 3.1 evaluation

Run `node scripts/benchmark_workflows.cjs` from the repository root. For development use `--dev --verbose` to print misses on the development split only. The benchmark uses the checked-in compact catalog, packs and 10 original recipes. No accounts, external requests or model calls are needed.

## What the scores mean

The labels were committed in `46c41b0e` before the ranking changes. The set contains 30 Vietnamese requests, 20 without accents, 30 English requests and 20 ambiguous or unsupported requests. Every fifth item is reserved for the final evaluation. These are authored examples, not production traffic or an independent user study.

A request passes when each required step has at least one acceptable canonical ID in its first three candidates, using a distinct step for each requirement. An unknown or explicitly excluded ID fails the request. The first-choice score checks the same rule using only the first candidate. For ambiguous requests the system should return no automatic steps. These metrics do not measure execution quality, the correctness of arbitrary extra steps or whether an agent finished the task.

## Local evaluation, 20 December 2026

| Selector | Development matches | Development abstentions | Held-out matches | Held-out abstentions | All matches | All abstentions |
|---|---:|---:|---:|---:|---:|---:|
| 3.0 templates | 24/64 | 16/16 | 6/16 | 4/4 | 30/80 | 20/20 |
| 3.1 catalog | 64/64 | 16/16 | 15/16 | 3/4 | 79/80 | 19/20 |
| Experimental BM25 fallback | 64/64 | 11/16 | 16/16 | 4/4 | 80/80 | 15/20 |

First-choice and top-three counts were identical in this run. The catalog selector cleared the planned gates of 68/80 matches and 18/20 abstentions. BM25 scored one extra match but suggested skills in five ambiguous cases. Its index stays in the benchmark script. The two catalog misses were “Set up Redis caching” and “Help me”. The latter selected a skill named `help`. Keep the original scores when investigating these cases, and reserve fresh examples before claiming further generalization.

On an Apple M6 with Node v22.23.3 and 5,856 catalog entries, p95 for the 100-query pass was 3.12 ms for catalog ranking and 0.30 ms for BM25. Initialization was 1.7 ms and 37.5 ms respectively. Timings vary with the machine and background load. The combined pass follows the two split runs and measures warm recommendation time only. It excludes network, rendering, manifest validation and agent execution.
