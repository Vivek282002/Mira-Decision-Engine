# Team submission · Will Mira catch her bus?
Team: Vivek (solo; AI-assisted development)

Python 3.9+, standard library, offline. Run `python engine.py PATH_TO_SHUTTLE --output answers.jsonl` on fresh data. No checker fingerprints are used by the engine. Both V2 outputs passed official checkers (20/20 each).

## Decision and evidence
Rollout Mira at 08:53 IST: go to Gate 7, R017. Staff U00803; login alias xf85cdf044208; pass x2ca6055f4c19; sheet xc415aa839e9f; marshal x0fe2de0de277. At 08:52 the sheet alone cannot authorize movement; ask the transport desk. At 08:54 the personal note is suppressed. Robin at 09:00 stays at Gate 4. The email's old gate is not authoritative.

## Performance
V1 measurements supplied by participant, Windows 11, full process wall time including loading and writing; update plus answer excludes loading. Both approaches passed both checkers. Peak memory was unavailable in V1.

| People | Approach | Seconds | Peak MiB | Update + answer ms |
|---:|---|---:|---:|---:|
|1000|Baseline|9.805909|Not measured|7.598|
|1000|Indexed|0.224659|Not measured|5.502|
|10000|Baseline|1100.413895|Not measured|107.104|
|10000|Indexed|1.911036|Not measured|87.705|

V2 uses record-position maps and updates only affected buckets. No answer cache. V2 development measurements (Linux container; not directly comparable to Windows):

| People | Approach | Seconds | Peak MiB | Update + answer ms |
|---:|---|---:|---:|---:|
|1000|Indexed|1.486410|115.14|0.1023|
|10000|Indexed|3.809883|309.39|0.1640|

Run `python benchmark.py` on presentation machine to obtain comparable V2 time, native peak resident memory and update cost for all four runs; append actual results before submission. Baseline rollout may take 18+ minutes. Peak memory uses Windows PeakWorkingSetSize or Unix ru_maxrss. Indexes trade memory for faster retrieval. No paid API cost.

## Safety and reproduction
Run `python -m unittest -v test_engine`, `python demo.py data/10000/shuttle`, or `python dashboard.py`. Dashboard simulates revocation, forgetting and duplicate replay; reset restores data. No private note text is exposed by dashboard. CLI output follows required historical note schema. Trusted login is supplied, not authenticated; single-process offline prototype, no real actions. Date is fixed by challenge specification. Missing confirmation requires human judgement. Updates are synchronous; no concurrent writers supported.

## Final V2 Windows measurements (participant laptop)
| People | Approach | Seconds | Peak MiB | Update + answer ms |
|---:|---|---:|---:|---:|
|1000|Baseline|12.019131|31.609375|13.3994|
|1000|Indexed|0.262217|35.140625|0.1118|
|10000|Baseline|1247.085172|191.898438|99.4995|
|10000|Indexed|1.906295|227.21875|0.0788|

All four runs passed the official checkers. Eight safety tests passed locally. Dashboard now accepts any local dataset folder conforming to the challenge schema and exposes every recorded request, with a configurable current gate. It is a trusted local evaluation sandbox, not an authenticated production application.

## Four additional tracks (required per participant clarification)
Both sizes pass all four practice checkers. People: 100/100 and 1000/1000. Memory: 1080/1080 and 10800/10800. Context: 20/20 and 200/200, 16 and 135 guide topics. Rush: 980 and 9800 unique deliveries, zero missed deadlines; full share 100% and 48.6%; rollout last finish 299550 ms, p95 278250 ms. With 20 workers: 9800 deliveries, 35.8% full, zero missed deadlines. Greedy scheduling is feasible, not proven globally optimal. Additional track five-pass warm p95 and peak-memory comparison are not yet measured. Dashboard uses supplied practice datasets; CLI accepts alternate directories. All actions are simulations. 
