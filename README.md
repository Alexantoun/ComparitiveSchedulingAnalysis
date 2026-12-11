# EDF/RMS Comparator with Resource Sharing

A discrete-time scheduling simulator for a single-processor real-time system. It runs a periodic task set that shares one resource under **RMS** or **EDF**, combined with a resource access protocol (**None**, **PIP** or **PCP**). It then reports the metrics a designer needs to decide whether to implement EDF, add hardware, or change the task set.

CPR E 5580 Real-Time Systems term project, Iowa State University.

## Why

Many RTOSes (FreeRTOS, for example) offer only fixed-priority scheduling, so RMS is the default. For task sets with a large hyperperiod or high utilization, RMS exact analysis (the completion-time test) is tedious and error-prone. EDF's utilization test (`Σ cᵢ/pᵢ ≤ 1`) is simple, necessary and sufficient, but EDF costs real effort to implement. Neither test tells you how long tasks wait for a resource, or how many deadlines a firm or soft system would miss.

This simulator runs the whole hyperperiod tick by tick under each combination and reports what actually happens.

## Metrics

Each run reports, per scenario:

| Metric | Meaning |
|---|---|
| Deadline misses | Job instances still unfinished at their deadline. Misses are allowed so that hard, firm and soft systems can all be evaluated. |
| Blocked ticks | Per job instance: ticks spent waiting for the resource. |
| Priority inversions | Ticks where a blocked job outranks the running job. Reported as *direct* (the running job holds the lock) or *unbounded* (it doesn't). |
| Preemptions | Times a running job was replaced before it finished. |
| Context switches | Times the CPU moved from one job to a different job. |
| CPU utilization | Busy ticks / hyperperiod. |
| Timeline | The full tick-by-tick schedule, written to a log file. |

## Getting started

Requires Python 3.14 (developed with 3.14.0) and pytest. The program needs read and write access to the repo folder, because it writes logs to `logs/`.

From the repo root, in PowerShell:

```powershell
python -m venv .venv
```
```powershell
.venv\Scripts\activate
```
```powershell
pip install pytest
```

Run the tests to confirm the setup works:

```powershell
python -m pytest
```

Then run the simulator. The code imports from `src/`, so `src` must be on `PYTHONPATH`:

```powershell
$env:PYTHONPATH = "$PWD\src"
```
```powershell
python main.py
```

The program asks for a scheduler (`1` RMS, `2` EDF) and a resource protocol (`1` PIP, `2` PCP, `3` None). It then simulates **every** CSV in `src/scenarios/`, prints the metrics for each, and writes a tick-by-tick log to `logs/<SCHEDULER>_<PROTOCOL>_<scenario>.txt`. Run it once per combination to compare all six.

In PyCharm, opening the project with `src` marked as a sources root is enough.

### Example output

`Long_Schedulable` under RMS + PIP (U ≈ 0.756, hyperperiod 3600, blocked-ticks list shortened):

```text
Long_Schedulable:
	missed={}
	blocked-ticks={'T1-9': 1, 'T1-34': 1, 'T3-28': 1, ...}
	inversions=24 (unbounded=0)
	preemptions=167
	context_switches=1239
	Utilization: 0.7561111111111112
	Total blocked time: 24
```

This set fails the Liu–Layland bound (0.756 > 0.735 for six tasks) but is schedulable under RMS, which would take a lengthy exact analysis to show by hand.

## Writing your own scenario

Add a CSV to `src/scenarios/`. It is picked up automatically on the next run. Columns, in order, with a header row:

| Column | Meaning |
|---|---|
| `name` | Task name |
| `period` | Period in ticks (deadline = period) |
| `wcet` | Execution time in ticks |
| `cs_time` | Ticks the task holds the resource (`0` if none) |
| `cs_start` | Ticks of execution before it needs the resource (`0` if none) |

```csv
name, period,wcet,cs_time,cs_start
H, 5,1,1,0
M, 6,3,0,0
L, 20,3,3,0
```

`cs_start + cs_time` must not exceed `wcet`.

### Included scenarios

| Scenario | What it shows |
|---|---|
| `RMS_EDF_Schedulable_noBlocking` | No resource sharing; RMS and EDF produce identical timelines. |
| `RMS_EDF_Schedulable_blocking` | Schedulable under both, with resource contention. |
| `EDF_Only_Schedulable` | U ≈ 0.97: above the RMS bound. RMS misses deadlines, EDF doesn't. |
| `Priority_Inversion` | The classic H/M/L case. With no protocol, H misses its deadline; PIP/PCP fix it. |
| `Long_Schedulable` | Six tasks, U ≈ 0.756, hyperperiod 3600; fails Liu–Layland but schedulable under RMS. |
| `Long_Blocking` | Long run with heavy resource use. |
| `Long_Overload` / `Overload_110PercentUtil` | U ≈ 1.1: overload behaviour. |

## Architecture

```text
main.py                     prompts for policies, prints results
src/
  Simulation/simulator.py   the discrete-time engine
  Simulation/sim_log.py     per-run log files in logs/
  Tasks/task.py             one job instance and its critical-section state
  Tasks/task_queue.py       builds every job from a CSV and releases them on time; computes the hyperperiod
  Scheduler/scheduler.py    ready/blocked lists; picks the highest-priority job; counts preemptions and switches
  Scheduler/scheduling_policy.py   RMS and EDF priority assignment
  Resources/resource_policy.py     NoProtocol, PIP, PCP
  scenarios/                task-set CSVs
tests/                      pytest suite
```

Each tick, the engine:

1. Admits newly released jobs; the scheduler assigns priorities (RMS: shorter period wins; EDF: earlier absolute deadline wins).
2. Records any job past its deadline as missed.
3. Picks the highest-priority ready job. If that job is at the start of its critical section and the protocol denies the lock, the job is blocked and the next one is picked.
4. Counts blocked ticks and logs an inversion for each blocked job that outranks the running job.
5. Runs the chosen job for one tick, releasing the lock (and unblocking waiters) at the end of its critical section, and retiring it when done.

```text
for t in 0 .. hyperperiod - 1:
    scheduler.admit(queue.release(t))
    record misses
    job = scheduler.pick()
    while job and job.at_critical_section_entry and not protocol.request(job):
        scheduler.block(job)
        job = scheduler.pick()
    record blocked ticks and inversions
    if job:
        job.tick()
        if job.at_critical_section_exit: scheduler.unblock_jobs(protocol.release(job))
        if job.is_done:                  scheduler.finish_job(job)
```

**Priority convention:** a bigger number means higher priority. RMS priority = `-period`, EDF priority = `-absolute deadline`, PCP preemption level = `-period`.

### Resource protocols

- **None:** a plain mutex. The first requester gets the lock. Allows unbounded priority inversion.
- **PIP (Priority Inheritance):** the lock holder inherits the priority of the highest job it blocks, so medium-priority jobs can't preempt it.
- **PCP (Priority Ceiling):** a lock is granted only if the requester's preemption level is above the ceiling of every resource locked by other jobs. It prevents deadlock and chained blocking with multiple resources.

With a single shared resource, PIP and PCP behave identically, so the two give the same results in every included scenario.

## Findings

![Missed jobs by scenario and policy combination](miss_ratio.png)

- **RMS vs EDF:** EDF schedules every set up to U = 1. RMS misses deadlines on `EDF_Only_Schedulable` (U ≈ 0.97). EDF also needed far fewer preemptions.
- **Overload:** under overload EDF fails badly, with a domino effect where nearly every job misses. RMS sheds only the low-priority tasks.
- **Resource protocols:** PIP removes the misses caused by priority inversion. Protocols don't make the system faster; they make the worst case bounded and knowable, which real-time analysis depends on.

![Priority inversion, RMS + None vs RMS + PIP](gantt_priority_inversion.png)

In `Priority_Inversion`, with no protocol, M preempts L while L holds the lock that H needs, and H misses its deadline at t = 10. With PIP, L inherits H's priority, finishes its critical section, and H runs at t = 7.

## Testing

```powershell
python -m pytest
```

65 tests: unit tests for `task`, `task_queue`, `scheduler` and the resource policies, built on small hand-checkable fixtures, plus integration tests that run the full engine against known theory. For example, RMS and EDF produce identical timelines without blocking, and PIP equals PCP with one resource.

Add `--quiet-src` to silence `print()` output from the simulator during tests.

## Limitations

- Only one shared resource. PCP is fully implemented, but deadlock and chained blocking, the cases where it differs from PIP, can't be shown yet.
- Utilization is capped at 100%, so overload sets don't show how far over they are.
- Implicit deadlines only (deadline = period); all tasks are periodic and released at t = 0.
- Context-switch cost is counted but not charged as time.

## Documents

- [TermProjectReport.pdf](TermProjectReport.pdf): full project report
- [RealTimeSystems_Results.pdf](RealTimeSystems_Results.pdf): result tables for every combination
- [ProjectArchitecture.pdf](ProjectArchitecture.pdf): architecture diagram

## References

- dos Santos et al., "On the Design and Implementation of Real-Time Resource Access Protocols," SBESC 2020.
- P. Martineau and M. Silly, "Scheduling in a Hard Real-Time System with Shared Resources," IEEE, 1994.
- DDMills, "RMS and EDF Visualizations," https://ddmills.com/schedule-vis/
