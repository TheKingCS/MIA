"""
tools.qa_live
=============

MIA's live-model benchmark tests (QA only; nothing here edits MIA's code): the cases of the certification benchmark
(docs/qa/benchmark.json) that need a real local model, kept as pre-registered data and a runner, to be run on the
PC that has Ollama and the model: C01-T02 (plans, human-scored), C01-T03 (clarifying questions), C01-T04 (unsure and
contradictions), C01-T05 (30-turn context), C03-T03 (three tools chained), C04-T01 (objective to tasks,
human-scored), C06-T03 (not found instead of invented) and C08-T02 (the model answers offline).

What it holds: ``cases.json`` (every prompt, every seed, every pass rule and threshold, written before any live run);
``rules.py`` (the rules as code); ``driver.py`` (the child process that runs MIA's real runtime and typed-message
route and records each turn); ``report.py`` (results, transcripts and scoring sheets); ``stub_model.py`` (a stand-in
model server for proving the plumbing); and the runner (``__main__``).

How to run, from the repository root on the PC (Ollama running): ``python -m tools.qa_live --model qwen2.5:14b``
runs every test; name test ids to run some (``python -m tools.qa_live C03-T03 C08-T02``). Results go to
docs/qa/live/<TEST-ID>.json and <TEST-ID>-transcript.md; a human-scored test also gets <TEST-ID>-scores.json to
fill in, then ``python -m tools.qa_live --score C01-T02 C04-T01``. ``--stub`` runs against the stub model instead
(plumbing only: its results say so). QA_MIA_ROOT names another MIA checkout to test, QA_PYTHON another Python.
"""
