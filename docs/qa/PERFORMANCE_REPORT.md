# Performance Report

*Baseline, 2026-12-21. Only figures with a source are listed; everything else in benchmark C14 is not measured yet.*

| Measure | Value | Where | Source |
|---|---|---|---|
| Full test suite | 27 min 8 s for 23,611 tests | Windows CI runner | run 50746984834 |
| Web front end: browser start | 282 ms | Windows CI | tools.web_check, same run |
| Web front end: page load | 250 ms | Windows CI | same |
| Web front end: memory added | 286 MB | Windows CI | same |
| Web front end: animation | 52 fps | Windows CI | same |
| Local model speed | llama3.2 216.8 tokens/s; qwen2.5:14b 71.4 tokens/s, both on the GPU | Zac's PC, RX 7900 XTX | WAITING_ON 0zz9, 2026-12-09 (reported, not re-run) |
| Server, 1,000 signed-in requests | median 21 ms, 95th percentile 32 ms, 0 errors, no memory growth | cloud session, Linux | tools.qa_acceptance, 2026-12-22 |
| A lock-free request during an upload that waits on the store lock | 4.7 s (0.02 s normally) | cloud session | same (D-001) |
| Model load time | 4.7 s and 16.9 s | Zac's PC | same |

## Not measured yet

Cold and warm start of the app (C14-T01), 24-hour memory growth (C14-T03),
72-hour run (C14-T04), forced restarts (C14-T05), concurrent requests (C11-T03), large uploads (D-001). Limits will be
set per machine (PC, phone, Pi) once measured, not assumed.
