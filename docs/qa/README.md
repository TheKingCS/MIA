# MIA Quality Assurance

The certification work from Zac's brief of 2026-12-21: establish, measure and verify MIA's completion. Start here.

| File | What it holds |
|---|---|
| MASTER_BENCHMARK.md | The 15 categories, 1,000 points, the scoring rules and the baseline score |
| benchmark.json | Every benchmark test with its points, where it runs and its status (the source of truth) |
| TEST_INVENTORY.md | The same tests as tables, generated from benchmark.json |
| TEST_RESULTS.md | What has been run, with evidence |
| DEFECT_REGISTER.md | Every defect found, with how to reproduce and verify it |
| PERFORMANCE_REPORT.md | Measured figures and what isn't measured yet |
| SECURITY_AUDIT.md | What was checked; findings by id only (the repo is public) |
| ARCHITECTURE_AUDIT.md | Repositories, dependencies, how the parts talk, the feature inventory |
| acceptance_results.json | The raw results of the last `python -m tools.qa_acceptance` run |
| COMPLETION_REPORT.md | The verdict, the gap analysis, the roadmap and the certification checklist |

`python -m tools.qa_benchmark` prints the current score from benchmark.json. A test earns points only when it has
passed with evidence; update its status and evidence there, then regenerate TEST_INVENTORY.md.

`python -m tools.qa_acceptance` runs the hardware-free acceptance tests against the real server on a throwaway MIA
folder (needs MIA's packages). Its results go to acceptance_results.json; a person moves them into benchmark.json.
