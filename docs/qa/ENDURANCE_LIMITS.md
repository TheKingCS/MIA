# Endurance limits: C14-T03 and C14-T04

Set on 2026-12-31, **before the run started**, and committed with the script that judges them
(`tools/qa_endurance.py`). The numbers live in `docs/qa/endurance_limits.json`; every summary the run writes records
that file's sha256 and says whether it is unchanged. Neither test had a written pass limit before this. These limits
are not changed after the run has begun; if a person decides later that one was wrong, that is recorded as a rule
changed after the results were seen, as was done for C14-T05.

## What the run does

The real MIA server (`server/app.py`, built by `build_core_context` as `tools/qa_acceptance.py` does) runs in its own
process on 127.0.0.1 with a throwaway MIA folder and two test people. One client sends a steady, light mix:

- one read of a screen every 2 seconds, taking turns between the two people and 18 screens (Shell, State, Today,
  Journal, Money, Kitchen, Calendar, Notifications, Memories, Projects, Missions, Health and others), about 1,800 an
  hour;
- once a minute, a save cycle: an expense or a savings goal is proposed and approved through `/api/actions`, read back
  on the Money screen, removed (by undo, or every other expense by a delete action) and read back as gone. About 1,440
  records saved and removed a day, so the data stays about the same size and memory has no honest reason to grow.

The server never reaches the live model or the graphics card (a local stand-in answers "no model", and every call to
it is counted). Every 5 minutes a sample records the server process's private memory (Windows' private bytes), working
set, handles, threads and CPU time, the window's requests, failures and response times, the data folder's size, and
new error lines in its logs.

Terms used below: the **warm-up** is the first 60 minutes (caches fill, the first screens are built), and is never
judged. The **baseline** is the samples from minute 60 to minute 120. Memory is **private bytes**, the memory the
process has committed for itself; the working set is recorded too but Windows trims it, so it hides leaks.

## C14-T03: 24 hours with no memory growth

Judged on the first 24 hours. **Passes when all of these hold:**

| Check | Limit | Why |
|---|---|---|
| Memory growth | median private memory in hour 23-24 is at most the baseline median **+ 25 MiB or + 5 %**, whichever is larger | Python's allocator and MIA's caches move by a few MiB with no leak; 25 MiB is above that noise. A leak of 1 KB per request (about 50,000 requests a day) would add about 50 MiB and fail. A leak of 1 KB per save cycle (1,440 a day) adds about 1.4 MiB and would pass: this test can't see a leak that small in 24 hours, and C14-T04's 72 hours sees it only a little better. |
| Memory trend | the least-squares slope of private memory from hour 1 to hour 24 is at most **+1.0 MiB per hour** | The end-window check alone can be fooled by a lucky last hour; a steady climb shows in the slope. 1 MiB an hour is 24 MiB a day, in line with the first check. |
| Handles | the most handles in hour 23-24 is at most the baseline median **+ 100** | A handle left open per save cycle would add about 1,400 a day; per request, about 50,000. 100 leaves room for the event loop's and logging's ordinary churn. |
| Threads | the most threads in hour 23-24 is at most the most in the baseline **+ 5** | MIA starts a few background threads on demand; a thread leaked per hour would add 22. |

The test is **incomplete**, not passed or failed, when the samples don't reach 24 hours, two samples are more than
15 minutes apart, or the PC slept or the process froze in that time.

## C14-T04: 72 hours of continuous operation

**Passes when all of these hold:**

| Check | Limit | Why |
|---|---|---|
| One server process | the same server process answers from start to 72 hours; it never exits or is restarted, and the run doesn't stop early | Continuous means continuous. The run never restarts the server. |
| Failed requests | at most **0.1 %** of all requests fail (no answer within 30 s, a dropped connection, a 5xx, a 401 for a session that should still be live, or any other status a working screen wouldn't give) | About 150,000 requests are sent; 0.1 % allows about 150 one-off hiccups on a busy PC (an antivirus scan, an update installing) but not a route that fails every time, which alone would be about 5.5 %. |
| No outage | no stretch longer than **5 minutes** in which every request failed | Users notice an outage, not a ratio. The run itself stops, as a failure, after 30 minutes with no success. |
| Saves read back | **0** mismatches: every save the server reported done is on the Money screen, and every removed record is gone | A save that says done and isn't there is data loss; none is allowed. |
| No slowdown | the 95th percentile response time in hours 66-72 is at most **2 x** that of hours 1-7, or **+100 ms** over it, whichever is larger | MIA's screens are read from stores in memory; if they slow down as the days go by, something is piling up. The 100 ms floor keeps a fast baseline (a few ms) from failing on noise. |
| Memory at 72 h | median private memory in hour 71-72 is at most the baseline median **+ 50 MiB or + 10 %**, whichever is larger; handles **+ 100**, threads **+ 5** | The same reasoning as C14-T03 over three times as long, with twice the room for memory. |

The test is **incomplete** when the run ends early for a reason that isn't the server's (the PC restarted or slept,
the run was stopped by a person, the runner itself broke) and nothing measured so far had failed; it is **failed**
when the server exited or stopped answering, or a check had already failed.

## What these limits don't cover

- The live model, voice and the graphics card: left out on purpose, so the run doesn't get in the way of Night School
  or the live tests. A leak in a model turn would not show here.
- The desktop window (Qt) and the web pages in a browser: only the server process is measured.
- A leak smaller than about 1 KB per save cycle (see C14-T03's first row).
- The run is one client, two people, light load; it is not a load test.
