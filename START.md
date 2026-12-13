# Mira V2 — runbook
Extract into a NEW folder, keep V1. Open terminal in this folder. Python 3.9+, no pip installs.

1. `python engine.py data/1000/shuttle --output pilot.jsonl`
2. `python check.py shuttle 1000 pilot.jsonl`
3. `python engine.py data/10000/shuttle --output rollout.jsonl`
4. `python check.py shuttle 10000 rollout.jsonl`
5. `python -m unittest -v test_engine`
6. `python benchmark.py --sizes 1000 10000 --approaches entry`
7. `python benchmark.py --sizes 1000 10000 --approaches baseline` (separate terminal; long run)
8. `python dashboard.py` (opens local browser, http://127.0.0.1:8765)

Copy measured V2 benchmark rows into SUBMISSION.md. Keep V1 results separately labelled. Do not mix machines. No PowerShell redirection needed with --output.

## Jury demo (3 minutes)
- Select Mira 08:43: Gate 4. Select 08:52: ask desk. Select 08:53: Gate 7; point to evidence IDs.
- Select Mira 08:54: note absent. Compare Mira and Robin 09:00.
- Reset; select Mira 08:53; revoke confirmation; show changed advice; replay event and show no-op. Reset; forget eligible note; replay; reset.
- Show checker results and measured benchmarks. Explain dictionary tuple keys, record-position map, temporal validation and memory trade-off.
- Explain that the engine is deterministic and the trusted login is simulated; no real actions or model calls.

## All four additional tracks
Run `python verify_all.py` to regenerate and check all outputs, including the 20-worker live change. Open `python dashboard.py`, then click Four challenge tracks (or visit http://127.0.0.1:8765/practice). Select R017 and the relevant query; for rush switch between 24 and 20 workers. The tracks use independent input schemas and timelines. No real messages are sent.

## V5 interface
Open /practice, choose a workflow, then click Load jury example or edit the inputs and evaluate. Simulated changes are request-local. Advanced recorded cases and raw evidence remain available.
