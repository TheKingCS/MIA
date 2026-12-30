"""
tools.qa_engine
===============

The engine acceptance checks of MIA's certification benchmark (docs/qa/MASTER_BENCHMARK.md), kept as code so they
can be run again the same way: memory (C02-T01..T03), a failed write reported honestly under a hostile model
(C03-T04), an interrupted project (C04-T02), offline library search
(C06-T01), out-of-date information (C06-T04), the server killed mid-request (C11-T05), instructions planted in documents under a hostile model (C13-T03), 20 forced
restarts
(C14-T05) and the health reports (C15-T01, C15-T02).

What it holds: one module per check (c02_t01 ... c15_t02), each with its PASS RULE in its docstring, written before
it was first run and not changed after; the shared helpers common, qa_lib and hostile; stub_ollama, a stand-in model server (scripted and hostile with a
script file);
and the runner (__main__).

How to run: from the repository root, ``python -m tools.qa_engine`` runs every check, ``python -m tools.qa_engine
C02-T01 C15-T02`` runs those, each in its own process; ``python -m tools.qa_engine.c02_t01`` runs one directly.
QA_MIA_ROOT names another MIA checkout to test (default: this repository), QA_OUT another results folder (default:
docs/qa/engine, one <TEST-ID>.json per check), QA_PYTHON another Python (default: the one running). Throwaway MIA
homes go under a fresh temporary folder, never inside the repository. Nothing here edits MIA's code.
"""
